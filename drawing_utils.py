import math
import json
import os
import time
from datetime import datetime
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# Import physical parameters for letter scaling if needed, though usually constant
LETTER_WIDTH = 1.0
LETTER_HEIGHT = 1.5

@dataclass
class PathPoint:
    x: float
    y: float
    pen_down: bool

# --- Geometry Helpers ---
def _stroke(*points: Tuple[float, float]) -> List[Tuple[float, float]]:
    return [(float(x), float(y)) for x, y in points]

def _segment_points(p0: Tuple[float, float], p1: Tuple[float, float], segments: int) -> List[Tuple[float, float]]:
    segments = max(1, segments)
    return [
        (p0[0] + (p1[0] - p0[0]) * (i / segments), p0[1] + (p1[1] - p0[1]) * (i / segments))
        for i in range(segments + 1)
    ]

def _polyline(points: Sequence[Tuple[float, float]], segments: int = 1) -> List[Tuple[float, float]]:
    stroke: List[Tuple[float, float]] = []
    for idx in range(len(points) - 1):
        seg_pts = _segment_points(points[idx], points[idx + 1], segments)
        if stroke:
            stroke.extend(seg_pts[1:])
        else:
            stroke.extend(seg_pts)
    return stroke

def _ellipse_arc(center: Tuple[float, float], radius_x: float, radius_y: float, start_deg: float, end_deg: float, steps: int) -> List[Tuple[float, float]]:
    theta = np.linspace(math.radians(start_deg), math.radians(end_deg), max(2, steps))
    cx, cy = center
    return [(cx + radius_x * math.cos(t), cy + radius_y * math.sin(t)) for t in theta]

# --- Letter Catalog Building ---
def _build_letter_catalog() -> Dict[str, List[List[Tuple[float, float]]]]:
    W, H = LETTER_WIDTH, LETTER_HEIGHT
    left, right, top, base = 0.0, W, H, 0.0
    mid, upper, lower = H * 0.5, H * 0.75, H * 0.25
    center_x, inset, inset_y = W * 0.5, W * 0.12, H * 0.1
    
    catalog = {}
    
    def v_line(x): return _polyline([(x, base), (x, top)], segments=24)
    def h_line(y, x0=None, x1=None): return _polyline([(x0 if x0 is not None else left, y), (x1 if x1 is not None else right, y)], segments=16)

    # Concise catalog definitions (same as original logic)
    spine = left + inset * 0.6
    radius_x = (W / 2) - inset * 0.3
    radius_y = (H / 2) - inset_y * 0.5
    
    catalog["A"] = [_polyline([(left+inset, base), (center_x, top), (right-inset, base)], 24), h_line(upper, left+inset*1.2, right-inset*1.2)]
    catalog["B"] = [_polyline([(spine, base), (spine, top)], 24), _polyline([(spine, top), (right-inset, top), (right, upper), (right-inset*0.5, mid+inset_y*0.4), (spine, mid+inset_y*0.4)], 18), _polyline([(spine, mid), (right-inset, mid), (right, lower), (right-inset*0.5, base+inset_y*0.4), (spine, base)], 18)]
    catalog["C"] = [_ellipse_arc((center_x, mid), radius_x, radius_y, 50, 310, 32)]
    catalog["D"] = [_polyline([(spine, base), (spine, top)], 24), _polyline([(spine, top), (right-inset*0.4, top-inset_y*0.3), (right, mid), (right-inset*0.4, base+inset_y*0.3), (spine, base)], 24)]
    catalog["E"] = [_polyline([(left+inset*0.4, base), (left+inset*0.4, top)], 24), h_line(top, left+inset*0.4, right), h_line(mid, left+inset*0.4, right-inset*0.5), h_line(base, left+inset*0.4, right)]
    catalog["F"] = [_polyline([(left+inset*0.4, base), (left+inset*0.4, top)], 24), h_line(top, left+inset*0.4, right), h_line(mid, left+inset*0.4, right-inset*0.5)]
    catalog["G"] = [_ellipse_arc((center_x, mid), radius_x, radius_y, 40, 315, 36), _polyline([(center_x, mid), (right-inset*0.4, mid), (right-inset*0.4, lower)], 12)]
    catalog["H"] = [v_line(left+inset*0.4), v_line(right-inset*0.4), h_line(mid, left+inset*0.4, right-inset*0.4)]
    catalog["I"] = [h_line(top), _polyline([(center_x, base), (center_x, top)], 24), h_line(base)]
    catalog["J"] = [h_line(top, left+inset*0.5, right-inset*0.2), _polyline([(right-inset*0.2, top), (right-inset*0.2, base+inset_y*0.2), (center_x, base-inset_y*0.1), (left+inset, lower)], 24)]
    catalog["K"] = [v_line(left+inset*0.4), _polyline([(right-inset*0.2, top), (left+inset*0.4, mid), (right-inset*0.2, base)], 18)]
    catalog["L"] = [v_line(left+inset*0.4), h_line(base, left+inset*0.4, right-inset*0.2)]
    catalog["M"] = [_polyline([(left+inset*0.4, base), (left+inset*0.4, top), (center_x, base+H*0.65), (right-inset*0.4, top), (right-inset*0.4, base)], 30)]
    catalog["N"] = [_polyline([(left+inset*0.4, base), (left+inset*0.4, top), (right-inset*0.4, base), (right-inset*0.4, top)], 24)]
    catalog["O"] = [_ellipse_arc((center_x, mid), radius_x, radius_y, 0, 360, 48)]
    catalog["P"] = [_polyline([(spine, base), (spine, top)], 24), _polyline([(spine, top), (right-inset, top), (right, upper), (right-inset*0.4, mid+inset_y*0.1), (spine, mid+inset_y*0.1)], 18)]
    catalog["Q"] = [_ellipse_arc((center_x, mid), radius_x, radius_y, 0, 360, 48), _polyline([(center_x+radius_x*0.4, base+inset_y*0.2), (right, base-inset_y*0.2)], 8)]
    catalog["R"] = [_polyline([(spine, base), (spine, top)], 24), _polyline([(spine, top), (right-inset, top), (right, upper), (right-inset*0.4, mid+inset_y*0.1), (spine, mid+inset_y*0.1)], 18), _polyline([(spine, mid), (right-inset*0.1, base)], 18)]
    catalog["S"] = [_ellipse_arc((center_x, upper-H*0.1), radius_x*0.9, radius_y*0.55, 40, 220, 28) + _ellipse_arc((center_x, lower+H*0.1), radius_x*0.9, radius_y*0.55, 220, 20, 28)[1:]]
    catalog["T"] = [h_line(top), _polyline([(center_x, base), (center_x, top)], 24)]
    catalog["U"] = [_polyline([(left+inset*0.4, top), (left+inset*0.4, base+inset_y*0.2)], 18), _polyline([(left+inset*0.4, base+inset_y*0.2), (center_x, base-inset_y*0.1), (right-inset*0.4, base+inset_y*0.2), (right-inset*0.4, top)], 24)]
    catalog["V"] = [_polyline([(left+inset*0.2, top), (center_x, base), (right-inset*0.2, top)], 24)]
    catalog["W"] = [_polyline([(left+inset*0.2, top), (left+inset*0.4, base), (center_x, top*0.55), (right-inset*0.4, base), (right-inset*0.2, top)], 30)]
    catalog["X"] = [_polyline([(left+inset*0.2, top), (right-inset*0.2, base)], 24), _polyline([(right-inset*0.2, top), (left+inset*0.2, base)], 24)]
    catalog["Y"] = [_polyline([(left+inset*0.2, top), (center_x, mid), (right-inset*0.2, top)], 18), _polyline([(center_x, mid), (center_x, base)], 18)]
    catalog["Z"] = [h_line(top, left+inset*0.2, right-inset*0.2), _polyline([(right-inset*0.2, top), (left+inset*0.2, base)], 18), h_line(base, left+inset*0.2, right-inset*0.2)]

    return catalog

LETTER_STROKES = _build_letter_catalog()

# --- Path Processing ---
def dedupe_points(points: Sequence[Tuple[float, float]], eps: float = 1e-5) -> List[Tuple[float, float]]:
    cleaned = []
    prev = None
    for pt in points:
        if prev is None or math.hypot(pt[0] - prev[0], pt[1] - prev[1]) > eps:
            cleaned.append((float(pt[0]), float(pt[1])))
            prev = pt
    return cleaned

def resample_polyline(points: Sequence[Tuple[float, float]], step: float) -> List[Tuple[float, float]]:
    if len(points) <= 1: return list(points)
    step = max(step, 1e-4)
    resampled = [points[0]]
    leftover = 0.0
    prev_x, prev_y = points[0]
    for curr in points[1:]:
        curr_x, curr_y = curr
        dx, dy = curr_x - prev_x, curr_y - prev_y
        seg_len = math.hypot(dx, dy)
        if seg_len < 1e-9: continue
        dir_x, dir_y = dx / seg_len, dy / seg_len
        distance = seg_len
        while leftover + distance >= step:
            advance = step - leftover
            prev_x += dir_x * advance
            prev_y += dir_y * advance
            resampled.append((prev_x, prev_y))
            distance -= advance
            leftover = 0.0
        leftover += distance
        prev_x, prev_y = curr_x, curr_y
    if math.hypot(resampled[-1][0] - points[-1][0], resampled[-1][1] - points[-1][1]) > 1e-6:
        resampled.append(points[-1])
    return resampled

def strokes_to_path(strokes: Sequence[Sequence[Tuple[float, float]]]) -> List[PathPoint]:
    path = []
    first = True
    for stroke in strokes:
        cleaned = dedupe_points(stroke)
        if not cleaned: continue
        start = cleaned[0]
        if first:
            path.append(PathPoint(start[0], start[1], False))
            first = False
        else:
            path.append(PathPoint(start[0], start[1], False))
        path.append(PathPoint(start[0], start[1], True))
        for pt in cleaned[1:]:
            path.append(PathPoint(pt[0], pt[1], True))
        path.append(PathPoint(cleaned[-1][0], cleaned[-1][1], False))
    return path

def center_strokes(strokes: Sequence[Sequence[Tuple[float, float]]], center: Tuple[float, float]) -> List[List[Tuple[float, float]]]:
    all_points = [pt for stroke in strokes for pt in stroke]
    if not all_points: return []
    min_x = min(pt[0] for pt in all_points)
    max_x = max(pt[0] for pt in all_points)
    min_y = min(pt[1] for pt in all_points)
    max_y = max(pt[1] for pt in all_points)
    offset_x = center[0] - (min_x + max_x) / 2.0
    offset_y = center[1] - (min_y + max_y) / 2.0
    return [[(x + offset_x, y + offset_y) for (x, y) in stroke] for stroke in strokes]

def build_word_strokes(word: str, letter_height: float, letter_spacing: float, stroke_step: Optional[float] = None) -> List[List[Tuple[float, float]]]:
    if not word: return []
    strokes = []
    scale = letter_height / LETTER_HEIGHT if letter_height > 0 else 1.0
    sample_step = stroke_step if stroke_step and stroke_step > 0 else max(letter_height * 0.08, 0.01)
    cursor_x = 0.0
    for char in word.upper():
        glyph = LETTER_STROKES.get(char)
        if glyph is None: raise ValueError(f"Unsupported character '{char}'")
        scaled = [resample_polyline([(cursor_x + x * scale, y * scale) for (x, y) in stroke], sample_step) for stroke in glyph]
        strokes.extend(scaled)
        cursor_x += (LETTER_WIDTH * scale) + letter_spacing
    return strokes

def generate_polygon_waypoints(shape_type, center_x, center_y, size, num_points_per_side):
    waypoints = []
    if shape_type == 'triangle':
        h = (np.sqrt(3)/2) * size
        vertices = [(center_x, center_y + (2/3)*h), (center_x - size/2, center_y - h/3), (center_x + size/2, center_y - h/3)]
        num = 3
    elif shape_type in {'square', 'pentagon', 'hexagon', 'heptagon', 'octagon'}:
        counts = {'square': 4, 'pentagon': 5, 'hexagon': 6, 'heptagon': 7, 'octagon': 8}
        num = counts[shape_type]
        vertices = [(center_x + size * np.cos(np.deg2rad(360/num * i)), center_y + size * np.sin(np.deg2rad(360/num * i))) for i in range(num)]
    elif shape_type == 'circle':
        samples = max(num_points_per_side * 6, 12)
        return [(center_x + size * np.cos(a), center_y + size * np.sin(a)) for a in np.linspace(0, 2*np.pi, samples, endpoint=False)]
    else:
        return []
    
    path_vertices = vertices + [vertices[0]]
    samples = max(num_points_per_side, 1)
    for i in range(num):
        p1, p2 = np.array(path_vertices[i]), np.array(path_vertices[i+1])
        for j in range(samples):
            waypoints.append(tuple(p1 + (p2 - p1) * (j / samples)))
    return waypoints

# --- IO / Visualization ---
def preview_path(path_points: List[PathPoint], label: str = "path"):
    """Displays an animated preview. Saves to PNG if display fails."""
    if not path_points: return

    x_vals = [p.x for p in path_points]
    y_vals = [p.y for p in path_points]
    min_x, max_x = min(x_vals), max(x_vals)
    min_y, max_y = min(y_vals), max(y_vals)
    pad = 0.2
    
    fig, ax = plt.subplots()
    ax.set_xlim(min_x - pad, max_x + pad)
    ax.set_ylim(min_y - pad, max_y + pad)
    ax.set_aspect('equal')
    ax.set_title(f"Path Preview: {label}")
    line, = ax.plot([], [], 'k-', lw=2)
    
    def init():
        line.set_data([], [])
        return line,
    def update(frame):
        line.set_data(x_vals[:frame], y_vals[:frame])
        return line,

    ani = animation.FuncAnimation(fig, update, frames=len(path_points), init_func=init, blit=True, interval=10)
    
    try:
        # Attempt to show the plot
        plt.show()
    except Exception as e:
        # If we can't show (headless env), save it.
        pass
    
    # Also save a timestamped copy automatically for convenience (per user request)
    # or if the show() failed effectively.
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    clean_label = "".join(x for x in label if x.isalnum()) or "shape"
    filename = f"preview_{timestamp}_{clean_label}.png"
    
    # Reset plot for static save
    ax.clear()
    ax.plot(x_vals, y_vals, 'k-', lw=2)
    ax.set_aspect('equal')
    ax.set_title(f"Path Preview: {label}")
    
    try:
        fig.savefig(filename)
        print(f"Preview saved to {filename} (Display unavailable or auto-save triggered)")
    except Exception as e:
        print(f"Could not save preview image: {e}")
    finally:
        plt.close(fig)

def save_recording(recorded_data: List[Dict], filename: str):
    """Saves path data to JSON, SVG, or PNG."""
    _, ext = os.path.splitext(filename)
    ext = ext.lower()

    if ext == '.json':
        with open(filename, 'w') as f:
            json.dump(recorded_data, f, indent=2)
        print(f"Saved recording to {filename}")
    
    elif ext == '.svg':
        if not recorded_data: return
        xs, ys = [d['x'] for d in recorded_data], [d['y'] for d in recorded_data]
        min_x, max_x, min_y, max_y = min(xs), max(xs), min(ys), max(ys)
        width = (max_x - min_x) * 100 + 50
        height = (max_y - min_y) * 100 + 50
        
        svg = [f'<svg viewBox="{min_x-0.2} {min_y-0.2} {max_x-min_x+0.4} {max_y-min_y+0.4}" xmlns="http://www.w3.org/2000/svg">', '<g transform="scale(1, -1)">']
        path_d, was_down = [], False
        for p in recorded_data:
            if p['pen_down']:
                cmd = "L" if was_down else "M"
                path_d.append(f"{cmd} {p['x']:.4f} {p['y']:.4f}")
            was_down = p['pen_down']
        svg.append(f'<path d="{" ".join(path_d)}" stroke="black" stroke-width="0.02" fill="none" />')
        svg.append('</g></svg>')
        with open(filename, 'w') as f: f.write("\n".join(svg))
        print(f"Saved recording to {filename}")
        
    elif ext == '.png':
        if not recorded_data: return
        xs, ys = [d['x'] for d in recorded_data if d['pen_down']], [d['y'] for d in recorded_data if d['pen_down']]
        if not xs: return
        
        plt.figure()
        plt.plot(xs, ys, 'k-')
        plt.axis('equal')
        plt.title("Recorded Path")
        plt.savefig(filename)
        plt.close()
        print(f"Saved recording to {filename}")
        
    else:
        print(f"Unknown extension {ext}, skipping save.")

# --- Paste this at the absolute bottom of drawing_utils.py ---

def get_word_bbox(word: str, letter_height: float, letter_spacing: float) -> Tuple[float, float]:
    """Calculates the total width and height of a word."""
    if not word: return 0.0, 0.0
    base_char_width = 1.0 
    scale = letter_height / LETTER_HEIGHT if LETTER_HEIGHT > 0 else 1.0
    scaled_char_width = base_char_width * scale
    total_chars = len(word)
    total_width = (total_chars * scaled_char_width) + ((total_chars - 1) * letter_spacing)
    return total_width, letter_height

def auto_fit_configuration(word: str, current_size: float, current_spacing: float, current_center: Tuple[float, float]) -> Dict:
    """Analyzes the word and returns safe size/spacing/center."""
    MAX_WIDTH = 4.0
    MAX_HEIGHT = 2.5
    OPTIMAL_Y = 1.5 
    
    req_w, req_h = get_word_bbox(word, current_size, current_spacing)
    
    scale_x = MAX_WIDTH / req_w if req_w > MAX_WIDTH else 1.0
    scale_y = MAX_HEIGHT / req_h if req_h > MAX_HEIGHT else 1.0
    fit_scale = min(scale_x, scale_y)
    
    new_size = current_size * fit_scale
    new_spacing = current_spacing * fit_scale
    
    new_center = current_center
    if current_center == (0.0, 0.0):
         new_center = (0.0, OPTIMAL_Y)
         
    if fit_scale < 1.0:
        print(f"[Auto-Fit] Resizing: {fit_scale:.2f}x | New Size: {new_size:.3f}")
    
    return {'size': new_size, 'letter_spacing': new_spacing, 'center': new_center}