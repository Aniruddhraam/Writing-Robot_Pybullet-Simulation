# Planar Robot Arm Writer

A **3-DOF (RR-P)** planar robot arm simulation built using **PyBullet**. This project implements analytical **Inverse Kinematics (IK)** to enable the robot to draw geometric shapes and text on a 2D plane.

It includes:
- Physics-based simulation
- Mathematical dry‑run mode
- Trajectory exporting (SVG/JSON/PNG)
- Real‑time GUI for tuning PID gains and drawing parameters

---

## Features

- **Inverse Kinematics**: Analytical IK for a 2‑link planar arm.
- **Text Generation**: Converts text strings (A–Z) into stroke paths.
- **Shape Generation**: Draws polygons (Triangle → Octagon) and circles.
- **Interactive GUI**: Tune PID gains, speed, and geometry live using Tkinter.
- **Multiple Modes**:
  - **Simulation**: Full PyBullet physics rendering.
  - **Dry Run**: Instant IK calculation (no physics).
  - **Preview**: Matplotlib animation of the path.
  - **Export**: Save trajectory as `.svg`, `.png`, or `.json`.

---

## Installation

### 1. Clone the Repository
```bash
git clone https://github.com/Champion2049/RoboticsEndSem.git
cd RoboticsEndSem
```

### 2. Set up Virtual Environment (Recommended)
```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install numpy pybullet matplotlib
```

> **Note:** Tkinter is included with most Python installations. If missing on Linux:
```bash
sudo apt-get install python3-tk
```

---

## Quick Start

### Draw a Default Hexagon
```bash
python main.py
```

### Write a Word
```bash
python main.py --word "HELLO"
```

### Preview Path Before Simulation
```bash
python main.py --word "ROBOT" --preview"
```

### Generate SVG Instantly (No Simulation)
```bash
python main.py --word "FAST" --dry-run --output-file drawing.svg
```
---


---

## 🎨 Drawing Features


### 1. Smart Auto-Fit (The Brain)
If you try to write a long word, it normally crashes or clips.  
Use `--auto-fit` to automatically shrink and center the text to fit the workspace.

```bash
python main.py --word "SUPERLONGWORD" --auto-fit
```

### 2. Thick Marker Mode (The Visuals)
Change the thickness of the line (default is 2.0).

```bash
python main.py --shape circle --pen-width 8.0
```

### 3. Dashed Lines (The Style)
Simulate a dotted/dashed line style using the new strobe logic.

```bash
python main.py --shape square --line-style dashed
```

### 4. Combine Everything
Draw a massive, thick, dashed word that automatically fits the table.

```bash
python main.py --word "ROBOTICS" --auto-fit --pen-width 6.0 --line-style dashed
```

---


## GUI Mode
The Tkinter control panel allows real‑time adjustment of:
- Word/shape
- Letter spacing
- Simulation speed
- PID gains

Run:
```bash
python main.py --gui
```

### GUI Options
- Update the word/shape
- Adjust spacing or drawing size
- Click **UPDATE SIMULATION** to restart the drawing with new settings

---

## Command Line Arguments

### General & Modes
| Flag | Default | Description |
|------|---------|-------------|
| `--word` | None | String to draw (e.g., "HELLO"). Overrides shape. |
| `--shape` | hexagon | Shape to draw (triangle → octagon, circle). |
| `--gui` | False | Launch Tkinter control panel. |
| `--preview` | False | Show Matplotlib animation. |
| `--dry-run` | False | IK-only mode (no physics). |
| `--output-file` | None | Save trajectory (.json/.svg/.png). |

### Geometry & Workspace
| Flag | Default | Description |
|------|---------|-------------|
| `--size` | 0.7 | Shape size / letter height. |
| `--center` | 0.0 0.0 | Drawing center (X Y). |
| `--base` | 0.0 0.0 | Robot base position. |
| `--clearance` | 0.3 | Minimum base clearance. |
| `--pen-up-height` | 0.08 | Height while moving. |
| `--pen-down-height` | 0.0 | Height while drawing. |
| `--auto-fit` | False | **New:** Auto-resizes long words to fit workspace. |

### Drawing Style
| Flag | Default | Description |
|------|---------|-------------|
| `--letter-spacing` | 0.35 | Spacing between letters. |
| `--points-per-side` | 50 | Waypoints per polygon side. |
| `--letter-step` | Auto | Waypoint interval for strokes. |
| `--pen-width`  | 2.0   | **New:** Thickness of the drawing line (1.0 - 10.0). |
| `--line-style` | solid | **New:** Line style (`solid` or `dashed`).          |

### Physics & Control
| Flag | Default | Description |
|------|---------|-------------|
| `--sleep` | 1/240 | Simulation delay. 0 = fastest. |
| `--max-velocity` | 4.0 | Joint angular velocity limit. |
| `--position-gain` | 0.3 | PID proportional gain. |
| `--max-force` | 250.0 | Max motor force/torque. |
| `--tolerance` | 0.05 | Waypoint error tolerance. |
| `--max-settle-steps` | 720 | Max settling steps per point. |
| `--auto-close` | False | Auto-close simulation on finish. |

---

## Project Structure
```
main.py              # Entry point, CLI handling, PyBullet loop, GUI thread
kinematics.py        # IK, FK, reachability checks
drawing_utils.py     # Stroke definitions, polygons, resampling, export
planar_arm.urdf      # Robot arm definition
```

---

## Troubleshooting

### ❗ Unreachable Waypoints
**Cause:** Path extends beyond 3.0 unit reach.  
**Fix:**
1. Use the new `--auto-fit` flag to handle this automatically.  
2. Or manually lower `--size` / move `--center`.

### ❗ Lines are Invisible
**Cause:** "Z-fighting" (graphics glitch) where the line is inside the floor.  
**Fix:** The latest update automatically lifts ink to `z=0.03`. Ensure you have the latest `main.py`.

### ❗ Shaky or Corner-Cutting Drawing
**Cause:** PID cannot settle at high simulation speed.

**Fix:**
- Reduce `--max-velocity` (e.g., 2.0)
- Increase `--max-settle-steps`

### ❗ Strange Movement After GUI Update
**Fix:** Ensure new size/position is reachable. Some edge cases may bypass validation.

