import argparse
import math
import os
import time
import threading
import numpy as np
import pybullet as p
import pybullet_data
import tkinter as tk
from tkinter import ttk

# Import local modules
import kinematics
import drawing_utils


# --- Shared State for GUI Control ---
class SharedState:
    def __init__(self, initial_config):
        self.config = initial_config.copy()
        self.update_needed = False
        self.lock = threading.Lock()

    def update(self, new_config):
        with self.lock:
            self.config.update(new_config)
            self.update_needed = True

    def get_config(self):
        with self.lock:
            return self.config.copy()

    def check_and_reset_flag(self):
        with self.lock:
            if self.update_needed:
                self.update_needed = False
                return True
            return False


# --- Main Simulation Logic ---
def run_simulation(
        shape_type='hexagon',
        size=0.7,
        center=(0.0, 0.0),
        base_offset=(0.0, 0.0),
        num_points_per_side=50,
        step_sleep=1.0 / 240.0,
        hold_open=True,
        joint_max_velocity=4.0,
        target_tolerance=5e-2,
        max_settle_steps=720,
        min_clearance=0.3,
        draw_activation_delta=5e-3,
        position_gain=0.3,
        max_motor_force=250.0,
        word: str = None,
        letter_spacing_factor: float = 0.35,
        letter_step: float = None,
        pen_up_height: float = 0.08,
        pen_down_height: float = 0.0,
        dry_run: bool = False,
        preview: bool = False,
        output_file: str = None,
        shared_state: SharedState = None,
        pen_width: float = 2.0,
        line_style: str = 'solid',
        auto_fit_mode: bool = False
):
    """
    Run the simulation. Handles physics, IK, and drawing.
    """

    # Initialize dynamic config dictionary
    sim_config = {
        'word': word,
        'shape': shape_type,
        'size': size,
        'center': center,
        'base': base_offset,
        'sleep': step_sleep,
        'letter_spacing': letter_spacing_factor,
        'points_per_side': num_points_per_side,
        'velocity': joint_max_velocity,
        'gain': position_gain,
        'force': max_motor_force,
        'tolerance': target_tolerance,
        'clearance': min_clearance,
        'pen_up': pen_up_height,
        'pen_down': pen_down_height,
        'settle_steps': max_settle_steps,
        'pen_width': pen_width,      # Added to dynamic config
        'line_style': line_style     # Added to dynamic config
    }

    # --- AUTO-FIT LOGIC (Only runs if flag is TRUE) ---
    if sim_config['word'] and auto_fit_mode:
        from drawing_utils import auto_fit_configuration
        optimized = auto_fit_configuration(
            sim_config['word'],
            sim_config['size'],
            sim_config['letter_spacing'],
            sim_config['center']
        )
        sim_config['size'] = optimized['size']
        sim_config['letter_spacing'] = optimized['letter_spacing']
        sim_config['center'] = optimized['center']

    # Helper to generate path
    def generate_path(cfg):
        cx, cy = cfg['center']
        bx, by = cfg['base']

        try:
            if cfg['word']:
                l_height = max(cfg['size'], 0.1)
                sp = max(l_height * cfg['letter_spacing'], 0.05)
                raw_strokes = drawing_utils.build_word_strokes(cfg['word'], l_height, sp, stroke_step=letter_step)
                centered = drawing_utils.center_strokes(raw_strokes, cfg['center'])
                pts = drawing_utils.strokes_to_path(centered)
            else:
                outline = drawing_utils.generate_polygon_waypoints(cfg['shape'], cx, cy, cfg['size'],
                                                                   cfg['points_per_side'])
                if outline and math.hypot(outline[0][0] - outline[-1][0], outline[0][1] - outline[-1][1]) > 1e-5:
                    outline.append(outline[0])
                pts = drawing_utils.strokes_to_path([outline] if outline else [])

            # Clearance shift
            dists = [math.hypot(pt.x - bx, pt.y - by) for pt in pts]
            clr = cfg['clearance']
            if dists and clr and min(dists) < clr:
                direction = np.array([cx - bx, cy - by], dtype=float)
                if np.linalg.norm(direction) < 1e-6: direction = np.array([1.0, 0.0])
                shift = (direction / np.linalg.norm(direction)) * (clr - min(dists) + 1e-3)
                for pt in pts: pt.x += shift[0]; pt.y += shift[1]

            return pts
        except ValueError as e:
            print(f"Path Gen Error: {e}")
            return []

    # Initial Path Generation
    path_points = generate_path(sim_config)

    if not path_points and not shared_state:
        print("Path generation failed. Exiting.")
        return

    # --- Preview ---
    if preview:
        label = sim_config['word'] if sim_config['word'] else sim_config['shape']
        drawing_utils.preview_path(path_points, label=label)

    # --- Sim Setup ---
    robotId = None
    if not dry_run:
        p.connect(p.GUI)
        p.setAdditionalSearchPath(pybullet_data.getDataPath())
        p.setGravity(0, 0, -10)
        p.setRealTimeSimulation(0)
        p.loadURDF("plane.urdf")
        urdf_path = os.path.join(os.path.dirname(__file__), "planar_arm.urdf")
        robotId = p.loadURDF(urdf_path, [sim_config['base'][0], sim_config['base'][1], 0], useFixedBase=True)
    else:
        print("Dry Run Mode: IK Calculation Only.")

    # --- Movement Logic ---
    def move_arm_to(target_angles, pen_target):
        vel = sim_config['velocity']
        gain = sim_config['gain']
        force = sim_config['force']
        tol = sim_config['tolerance']

        if dry_run:
            return kinematics.forward_kinematics(target_angles[0], target_angles[1],
                                                 base_offset=sim_config['base']), target_angles

        p.setJointMotorControl2(robotId, 0, p.POSITION_CONTROL, targetPosition=target_angles[0], maxVelocity=vel,
                                force=force, positionGain=gain)
        p.setJointMotorControl2(robotId, 1, p.POSITION_CONTROL, targetPosition=target_angles[1], maxVelocity=vel,
                                force=force, positionGain=gain)
        p.setJointMotorControl2(robotId, 2, p.POSITION_CONTROL, targetPosition=pen_target, maxVelocity=vel, force=force,
                                positionGain=gain)

        # Wait for reach
        initial = [p.getJointState(robotId, i)[0] for i in range(2)]
        delta = max(abs(target_angles[i] - initial[i]) for i in range(2))
        steps = int(math.ceil((delta / max(vel, 1e-3)) * 240 * 1.5))
        budget = max(sim_config['settle_steps'], steps)

        for _ in range(budget):
            if not p.isConnected(): break
            if shared_state and shared_state.update_needed: return None, None
            p.stepSimulation()
            slp = sim_config['sleep']
            if slp > 0: time.sleep(slp)
            curr = [p.getJointState(robotId, i)[0] for i in range(2)]
            if max(abs(curr[i] - target_angles[i]) for i in range(2)) < tol: break

        curr = [p.getJointState(robotId, i)[0] for i in range(2)]
        return kinematics.forward_kinematics(curr[0], curr[1], base_offset=sim_config['base']), curr

    # --- Main Loop ---
    while True:
        # 1. Soft Reset / Config Update
        if shared_state and shared_state.check_and_reset_flag():
            print("GUI Update Detected: Applying new configuration...")
            sim_config = shared_state.get_config()
            path_points = generate_path(sim_config)
            if not dry_run and p.isConnected():
                p.removeAllUserDebugItems()
                p.resetBasePositionAndOrientation(robotId, [sim_config['base'][0], sim_config['base'][1], 0],
                                                  [0, 0, 0, 1])
                p.setJointMotorControl2(robotId, 2, p.POSITION_CONTROL, targetPosition=sim_config['pen_up'],
                                        force=sim_config['force'])
                for _ in range(20): p.stepSimulation()

        # 2. Validate Path
        bx, by = sim_config['base']
        valid_points = [pt for pt in path_points if kinematics.is_point_reachable(pt.x - bx, pt.y - by)]

        if not valid_points:
            print("Warning: No reachable points. Waiting...")
            if shared_state:
                time.sleep(0.5); continue
            else:
                break

        # 3. Move to Start
        strategy = 'hemisphere'
        start_pt = valid_points[0]
        t1, t2 = kinematics.solve_inverse_kinematics(start_pt.x - bx, start_pt.y - by, ik_strategy=strategy)

        if t1 is not None:
            txt = sim_config['word'] if sim_config['word'] else sim_config['shape']
            print(f"Drawing: '{txt}'")
            current_angles = (t1, t2)
            move_arm_to(current_angles, sim_config['pen_up'])

        recorded_trajectory = []
        last_pos = None
        prev_pen = False

        # 4. Draw Points
        for point in valid_points:
            if not dry_run and not p.isConnected(): break
            if shared_state and shared_state.update_needed: break

            t1, t2 = kinematics.solve_inverse_kinematics(point.x - bx, point.y - by, reference=current_angles,
                                                         ik_strategy=strategy)
            if t1 is None: continue

            t1 = kinematics.unwrap_angle(t1, current_angles[0])
            t2 = kinematics.unwrap_angle(t2, current_angles[1])

            target_h = sim_config['pen_down'] if point.pen_down else sim_config['pen_up']
            pos, ang = move_arm_to((t1, t2), target_h)
            if pos is None: break
            current_angles = ang

            recorded_trajectory.append({'x': pos[0], 'y': pos[1], 'pen_down': point.pen_down})

            # --- DRAWING LOGIC (Floating Ink) ---
            if not dry_run and prev_pen and point.pen_down and last_pos:

                # Get dynamic style/width from config (allows GUI updates)
                cur_style = sim_config.get('line_style', 'solid')
                cur_width = sim_config.get('pen_width', 2.0)

                # Check for Dash
                should_draw = True
                if cur_style == 'dashed' and (time.time() * 5) % 2 > 1:
                    should_draw = False

                if should_draw:
                    # Lift by 0.03 (3cm) to float above floor
                    start_pt = [last_pos[0], last_pos[1], 0.03]
                    end_pt = [pos[0], pos[1], 0.03]

                    # Force visible color (Black) and valid width
                    safe_width = min(cur_width, 10.0)  # Clamp width to avoid driver glitches

                    p.addUserDebugLine(start_pt, end_pt, [0, 0, 0], lineWidth=safe_width, lifeTime=0)
            # ------------------------------------

            last_pos = pos
            prev_pen = point.pen_down

        if shared_state and shared_state.update_needed: continue
        print("Drawing complete.")
        if output_file and recorded_trajectory: drawing_utils.save_recording(recorded_trajectory, output_file)
        if not shared_state:
            break
        else:
            while not shared_state.update_needed:
                time.sleep(0.1)
                if not dry_run and not p.isConnected(): break

    if not dry_run and not shared_state and hold_open and p.isConnected():
        print("Simulation running (Ctrl+C to close)...")
        try:
            while p.isConnected():
                p.stepSimulation()
                time.sleep(sim_config['sleep'])
        except KeyboardInterrupt:
            pass
    if not dry_run and p.isConnected(): p.disconnect()


# --- CLI / GUI Entry ---
def parse_cli_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--shape", default="hexagon")
    parser.add_argument("--size", type=float, default=0.7)
    parser.add_argument("--word", type=str)
    parser.add_argument("--center", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--base", type=float, nargs=2, default=(0.0, 0.0))
    parser.add_argument("--points-per-side", type=int, default=50)
    parser.add_argument("--sleep", type=float, default=1.0 / 240.0)
    parser.add_argument("--max-velocity", type=float, default=4.0)
    parser.add_argument("--auto-close", action="store_true")
    parser.add_argument("--tolerance", type=float, default=5e-2)
    parser.add_argument("--max-settle-steps", type=int, default=720)
    parser.add_argument("--clearance", type=float, default=0.3)
    parser.add_argument("--draw-activation", type=float, default=5e-3)
    parser.add_argument("--letter-spacing", type=float, default=0.35)
    parser.add_argument("--letter-step", type=float)
    parser.add_argument("--position-gain", type=float, default=0.3)
    parser.add_argument("--max-force", type=float, default=250.0)
    parser.add_argument("--pen-up-height", type=float, default=0.08)
    parser.add_argument("--pen-down-height", type=float, default=0.0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--output-file", type=str)
    parser.add_argument("--gui", action="store_true")
    parser.add_argument("--auto-fit", action="store_true")  # Flag needed for auto-fit
    parser.add_argument("--pen-width", type=float, default=3.0)
    parser.add_argument("--line-style", default='solid')
    return parser.parse_args()


def run_gui(args):
    root = tk.Tk()
    root.title("Robot Control Panel")
    root.geometry("400x750")  # Increased height slightly for new controls

    # Helper: map between GUI `speed` (user-facing, larger=faster) and internal sleep (seconds)
    def speed_to_sleep(speed_val: float) -> float:
        try:
            s = float(speed_val)
        except Exception:
            return args.sleep
        if s <= 0:
            return 0.0
        # Map user speed to sleep: larger speed -> smaller sleep
        return 1.0 / (s * 1000.0)

    def sleep_to_speed(sleep_val: float) -> float:
        try:
            s = float(sleep_val)
        except Exception:
            return 1.0
        if s <= 0:
            return 0.0
        return 1.0 / (s * 1000.0)

    # Initialize Config Dictionary with defaults from CLI
    init_config = {
        'word': args.word if args.word else "",
        'shape': args.shape,
        'size': args.size,
        'center': tuple(args.center),
        'base': tuple(args.base),
        'sleep': args.sleep,
        'letter_spacing': args.letter_spacing,
        'points_per_side': args.points_per_side,
        'velocity': args.max_velocity,
        'gain': args.position_gain,
        'force': args.max_force,
        'tolerance': args.tolerance,
        'clearance': args.clearance,
        'pen_up': args.pen_up_height,
        'pen_down': args.pen_down_height,
        'settle_steps': args.max_settle_steps,
        'pen_width': args.pen_width,
        'line_style': args.line_style
    }

    shared = SharedState(init_config)

    # Scrollable Frame Setup
    main_frame = tk.Frame(root)
    main_frame.pack(fill=tk.BOTH, expand=1)
    canvas = tk.Canvas(main_frame)
    scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=canvas.yview)
    scrollable_frame = ttk.Frame(canvas)

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=1)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    # -- Helper for input rows --
    def add_row(label_text, default_val, row_idx, type_cast=str):
        ttk.Label(scrollable_frame, text=label_text).grid(row=row_idx, column=0, padx=5, pady=5, sticky="w")
        entry = ttk.Entry(scrollable_frame)
        entry.insert(0, str(default_val))
        entry.grid(row=row_idx, column=1, padx=5, pady=5, sticky="ew")
        return entry

    # -- Widgets --
    r = 0
    ttk.Label(scrollable_frame, text="--- General ---", font=('bold')).grid(row=r, column=0, columnspan=2, pady=10);
    r += 1

    e_word = add_row("Word (empty for shape):", init_config['word'], r);
    r += 1

    ttk.Label(scrollable_frame, text="Shape:").grid(row=r, column=0, padx=5, pady=5, sticky="w")
    combo_shape = ttk.Combobox(scrollable_frame,
                               values=["hexagon", "circle", "triangle", "square", "pentagon", "heptagon", "octagon"])
    combo_shape.set(init_config['shape'])
    combo_shape.grid(row=r, column=1, padx=5, pady=5, sticky="ew");
    r += 1

    e_size = add_row("Size / Radius:", init_config['size'], r);
    r += 1

    ttk.Label(scrollable_frame, text="--- Geometry ---", font=('bold')).grid(row=r, column=0, columnspan=2, pady=10);
    r += 1

    # Center X, Y
    ttk.Label(scrollable_frame, text="Center (X, Y):").grid(row=r, column=0, padx=5, pady=5, sticky="w")
    f_center = ttk.Frame(scrollable_frame)
    f_center.grid(row=r, column=1, padx=5, pady=5, sticky="ew")
    e_cx = ttk.Entry(f_center, width=8);
    e_cx.pack(side=tk.LEFT, padx=2)
    e_cy = ttk.Entry(f_center, width=8);
    e_cy.pack(side=tk.LEFT, padx=2)
    e_cx.insert(0, init_config['center'][0]);
    e_cy.insert(0, init_config['center'][1]);
    r += 1

    # Base X, Y
    ttk.Label(scrollable_frame, text="Base Offset (X, Y):").grid(row=r, column=0, padx=5, pady=5, sticky="w")
    f_base = ttk.Frame(scrollable_frame)
    f_base.grid(row=r, column=1, padx=5, pady=5, sticky="ew")
    e_bx = ttk.Entry(f_base, width=8);
    e_bx.pack(side=tk.LEFT, padx=2)
    e_by = ttk.Entry(f_base, width=8);
    e_by.pack(side=tk.LEFT, padx=2)
    e_bx.insert(0, init_config['base'][0]);
    e_by.insert(0, init_config['base'][1]);
    r += 1

    e_clearance = add_row("Min Clearance:", init_config['clearance'], r);
    r += 1

    ttk.Label(scrollable_frame, text="--- Drawing Params ---", font=('bold')).grid(row=r, column=0, columnspan=2,
                                                                                   pady=10);
    r += 1

    e_spacing = add_row("Letter Spacing:", init_config['letter_spacing'], r);
    r += 1
    e_points = add_row("Points per Side:", init_config['points_per_side'], r);
    r += 1
    e_pen_up = add_row("Pen Up Height:", init_config['pen_up'], r);
    r += 1
    e_pen_down = add_row("Pen Down Height:", init_config['pen_down'], r);
    r += 1

    # --- ADDED: Pen Width and Style Inputs ---
    e_width = add_row("Pen Width:", init_config['pen_width'], r);
    r += 1

    ttk.Label(scrollable_frame, text="Line Style:").grid(row=r, column=0, padx=5, pady=5, sticky="w")
    combo_style = ttk.Combobox(scrollable_frame, values=["solid", "dashed"])
    combo_style.set(init_config['line_style'])
    combo_style.grid(row=r, column=1, padx=5, pady=5, sticky="ew")
    r += 1
    # ------------------------------------------

    ttk.Label(scrollable_frame, text="--- Physics / Control ---", font=('bold')).grid(row=r, column=0, columnspan=2,
                                                                                      pady=10);
    r += 1

    # Show GUI users a `Speed` value where larger means faster. Convert from internal sleep.
    display_speed = sleep_to_speed(init_config['sleep'])
    e_sleep = add_row("Speed (larger=faster):", display_speed, r);
    r += 1
    e_vel = add_row("Max Velocity:", init_config['velocity'], r);
    r += 1
    e_gain = add_row("Position Gain:", init_config['gain'], r);
    r += 1
    e_force = add_row("Max Force:", init_config['force'], r);
    r += 1
    e_tol = add_row("Tolerance:", init_config['tolerance'], r);
    r += 1
    e_steps = add_row("Max Settle Steps:", init_config['settle_steps'], r);
    r += 1

    # Update Logic
    def on_update():
        try:
            new_conf = {
                'word': e_word.get().strip().upper(),
                'shape': combo_shape.get(),
                'size': float(e_size.get()),
                'center': (float(e_cx.get()), float(e_cy.get())),
                'base': (float(e_bx.get()), float(e_by.get())),
                # Convert GUI speed back into internal sleep (seconds per step)
                'sleep': speed_to_sleep(float(e_sleep.get())),
                'letter_spacing': float(e_spacing.get()),
                'points_per_side': int(e_points.get()),
                'velocity': float(e_vel.get()),
                'gain': float(e_gain.get()),
                'force': float(e_force.get()),
                'tolerance': float(e_tol.get()),
                'clearance': float(e_clearance.get()),
                'pen_up': float(e_pen_up.get()),
                'pen_down': float(e_pen_down.get()),
                'settle_steps': int(e_steps.get()),
                'pen_width': float(e_width.get()),  # Added
                'line_style': combo_style.get()  # Added
            }
            print("GUI: Sending Configuration Update...")
            shared.update(new_conf)
        except ValueError as e:
            print(f"GUI Error: Invalid input format - {e}")

    btn = ttk.Button(root, text="UPDATE SIMULATION", command=on_update)
    btn.pack(pady=10, fill=tk.X, side=tk.BOTTOM)

    # Start Sim Thread
    sim_thread = threading.Thread(target=run_simulation, kwargs={
        'shape_type': args.shape,
        'size': args.size,
        'center': tuple(args.center),
        'base_offset': tuple(args.base),
        'num_points_per_side': args.points_per_side,
        'step_sleep': args.sleep,
        'hold_open': True,
        'joint_max_velocity': args.max_velocity,
        'target_tolerance': args.tolerance,
        'max_settle_steps': args.max_settle_steps,
        'min_clearance': args.clearance,
        'draw_activation_delta': args.draw_activation,
        'position_gain': args.position_gain,
        'max_motor_force': args.max_force,
        'word': args.word,
        'letter_spacing_factor': args.letter_spacing,
        'letter_step': args.letter_step,
        'pen_up_height': args.pen_up_height,
        'pen_down_height': args.pen_down_height,
        'dry_run': args.dry_run,
        'preview': args.preview,
        'output_file': args.output_file,
        'shared_state': shared,
        'pen_width': args.pen_width,  # Passed to thread
        'line_style': args.line_style,  # Passed to thread
        'auto_fit_mode': args.auto_fit  # Passed to thread
    })
    sim_thread.daemon = True
    sim_thread.start()

    root.mainloop()


if __name__ == "__main__":
    args = parse_cli_args()
    word_arg = args.word.strip() if args.word else None

    if args.gui:
        run_gui(args)
    else:
        # Run CLI mode
        run_simulation(
            shape_type=args.shape, size=args.size, center=tuple(args.center), base_offset=tuple(args.base),
            num_points_per_side=args.points_per_side, step_sleep=args.sleep, hold_open=not args.auto_close,
            joint_max_velocity=args.max_velocity, target_tolerance=args.tolerance,
            max_settle_steps=args.max_settle_steps,
            min_clearance=args.clearance, draw_activation_delta=args.draw_activation,
            position_gain=args.position_gain,
            max_motor_force=args.max_force, word=word_arg, letter_spacing_factor=args.letter_spacing,
            letter_step=args.letter_step, pen_up_height=args.pen_up_height, pen_down_height=args.pen_down_height,
            dry_run=args.dry_run, preview=args.preview, output_file=args.output_file,
            shared_state=None,
            pen_width=args.pen_width, line_style=args.line_style, auto_fit_mode=args.auto_fit
        )