"""
Extended letter catalog for lowercase and punctuation support
This file extends the existing drawing_utils.py without modifying it
"""

import math
import numpy as np
from typing import Dict, List, Tuple
from drawing_utils import LETTER_STROKES, LETTER_WIDTH, LETTER_HEIGHT, _polyline, _ellipse_arc

def _build_extended_catalog() -> Dict[str, List[List[Tuple[float, float]]]]:
    """
    Extended catalog with lowercase letters and punctuation
    Uses the same coordinate system as the original uppercase letters
    """
    W, H = LETTER_WIDTH, LETTER_HEIGHT
    left, right, top, base = 0.0, W, H, 0.0
    center_x, inset = W * 0.5, W * 0.12
    inset_y = H * 0.1
    
    # Define radius variables
    radius_x = (W / 2) - inset * 0.3
    radius_y = (H / 2) - inset_y * 0.5
    
    # Lowercase letters - clearer proportions
    lc_height = H * 0.7
    lc_base = base + (H - lc_height) * 0.2
    lc_top = lc_base + lc_height
    lc_mid = lc_base + lc_height * 0.5
    lc_ascender = lc_base + lc_height * 0.8  # Higher ascenders for clarity
    lc_descender = base - lc_height * 0.2   # Proper descenders
    
    extended_catalog = {}
    
    # --- IMPROVED LOWERCASE LETTERS - CLEARER SHAPES ---
    
    # a - clearer oval shape
    extended_catalog["a"] = [
        _ellipse_arc((center_x, lc_mid), radius_x * 0.45, radius_y * 0.3, 0, 360, 16),
        _polyline([(center_x + radius_x * 0.3, lc_mid), (center_x + radius_x * 0.3, lc_base)], 6)
    ]
    
    # b - distinct vertical line with round bottom
    extended_catalog["b"] = [
        _polyline([(left + inset * 0.4, lc_descender), (left + inset * 0.4, top)], 16),
        _ellipse_arc((left + inset * 0.4 + radius_x * 0.35, lc_mid), radius_x * 0.35, radius_y * 0.3, -90, 270, 14)
    ]
    
    # c - wider opening for clarity
    extended_catalog["c"] = [
        _ellipse_arc((center_x, lc_mid), radius_x * 0.45, radius_y * 0.3, 60, 300, 14)
    ]
    
    # d - mirror of 'b' but on right side
    extended_catalog["d"] = [
        _ellipse_arc((center_x, lc_mid), radius_x * 0.45, radius_y * 0.3, -90, 90, 14),
        _polyline([(right - inset * 0.4, lc_descender), (right - inset * 0.4, top)], 16)
    ]
    
    # e - distinct horizontal bar
    extended_catalog["e"] = [
        _ellipse_arc((center_x, lc_mid), radius_x * 0.45, radius_y * 0.3, 0, 360, 16),
        _polyline([(left + inset * 0.5, lc_mid), (right - inset * 0.3, lc_mid)], 8)
    ]
    
    # f - clear crossbar
    extended_catalog["f"] = [
        _polyline([(center_x - inset * 0.1, lc_descender), (center_x - inset * 0.1, top)], 16),
        _polyline([(left + inset * 0.3, lc_ascender), (center_x + inset * 0.3, lc_ascender)], 8)
    ]
    
    # g - clear descender loop
    extended_catalog["g"] = [
        _ellipse_arc((center_x, lc_mid), radius_x * 0.45, radius_y * 0.3, -90, 90, 14),
        _polyline([(right - inset * 0.4, lc_base), (right - inset * 0.4, lc_descender)], 8),
        _ellipse_arc((center_x, lc_descender + radius_y * 0.2), radius_x * 0.3, radius_y * 0.2, 0, 180, 10)
    ]
    
    # h - clear hump
    extended_catalog["h"] = [
        _polyline([(left + inset * 0.4, lc_descender), (left + inset * 0.4, top)], 16),
        _polyline([(left + inset * 0.4, lc_ascender), (right - inset * 0.4, lc_ascender), (right - inset * 0.4, lc_descender)], 12)
    ]
    
    # i - clear dot and stem
    extended_catalog["i"] = [
        _polyline([(center_x, lc_descender), (center_x, lc_ascender)], 10),
        _ellipse_arc((center_x, top - inset_y * 0.15), radius_x * 0.08, radius_y * 0.08, 0, 360, 6)
    ]
    
    # j - clear descender
    extended_catalog["j"] = [
        _polyline([(center_x + inset * 0.1, lc_descender), (center_x + inset * 0.1, lc_ascender)], 12),
        _ellipse_arc((center_x + inset * 0.1, lc_descender + radius_y * 0.15), radius_x * 0.15, radius_y * 0.15, 0, 180, 8),
        _ellipse_arc((center_x + inset * 0.1, top - inset_y * 0.15), radius_x * 0.08, radius_y * 0.08, 0, 360, 6)
    ]
    
    # k - distinct angled strokes
    extended_catalog["k"] = [
        _polyline([(left + inset * 0.4, lc_descender), (left + inset * 0.4, top)], 16),
        _polyline([(left + inset * 0.4, lc_mid), (right - inset * 0.3, top - inset_y * 0.3)], 8),
        _polyline([(left + inset * 0.4, lc_mid), (right - inset * 0.2, lc_descender + inset_y * 0.2)], 8)
    ]
    
    # l - simple straight line
    extended_catalog["l"] = [
        _polyline([(center_x, lc_descender), (center_x, top)], 16)
    ]
    
    # m - clear double hump
    extended_catalog["m"] = [
        _polyline([(left + inset * 0.3, lc_descender), (left + inset * 0.3, lc_ascender)], 8),
        _polyline([(left + inset * 0.3, lc_ascender), (center_x - inset * 0.05, lc_descender), (center_x - inset * 0.05, lc_ascender)], 10),
        _polyline([(center_x - inset * 0.05, lc_ascender), (right - inset * 0.3, lc_descender)], 8)
    ]
    
    # n - clear single hump
    extended_catalog["n"] = [
        _polyline([(left + inset * 0.3, lc_descender), (left + inset * 0.3, lc_ascender)], 8),
        _polyline([(left + inset * 0.3, lc_ascender), (right - inset * 0.3, lc_ascender), (right - inset * 0.3, lc_descender)], 10)
    ]
    
    # o - clean circle
    extended_catalog["o"] = [
        _ellipse_arc((center_x, lc_mid), radius_x * 0.45, radius_y * 0.3, 0, 360, 16)
    ]
    
    # p - clear descender
    extended_catalog["p"] = [
        _polyline([(left + inset * 0.4, lc_descender), (left + inset * 0.4, top)], 16),
        _ellipse_arc((left + inset * 0.4 + radius_x * 0.35, lc_mid), radius_x * 0.35, radius_y * 0.3, -90, 270, 14)
    ]
    
    # q - mirror of 'p'
    extended_catalog["q"] = [
        _ellipse_arc((center_x, lc_mid), radius_x * 0.45, radius_y * 0.3, -90, 90, 14),
        _polyline([(right - inset * 0.4, lc_base), (right - inset * 0.4, lc_descender)], 8),
        _ellipse_arc((center_x, lc_descender + radius_y * 0.2), radius_x * 0.3, radius_y * 0.2, 0, 180, 10)
    ]
    
    # r - distinct curve
    extended_catalog["r"] = [
        _polyline([(left + inset * 0.3, lc_descender), (left + inset * 0.3, lc_ascender)], 8),
        _polyline([(left + inset * 0.3, lc_ascender), (center_x, lc_ascender), (center_x + inset * 0.15, lc_mid)], 6)
    ]
    
    # s - clearer curves
    extended_catalog["s"] = [
        _ellipse_arc((center_x, lc_ascender - H * 0.05), radius_x * 0.35, radius_y * 0.2, 45, 225, 12),
        _ellipse_arc((center_x, lc_base + H * 0.05), radius_x * 0.35, radius_y * 0.2, 225, 45, 12)
    ]
    
    # t - clear cross
    extended_catalog["t"] = [
        _polyline([(center_x, lc_descender), (center_x, top - inset_y * 0.2)], 14),
        _polyline([(left + inset * 0.3, lc_ascender), (right - inset * 0.1, lc_ascender)], 8)
    ]
    
    # u - clear u-shape
    extended_catalog["u"] = [
        _polyline([(left + inset * 0.3, lc_ascender), (left + inset * 0.3, lc_base + inset_y * 0.2)], 6),
        _polyline([(left + inset * 0.3, lc_base + inset_y * 0.2), (center_x, lc_descender), (right - inset * 0.3, lc_base + inset_y * 0.2), (right - inset * 0.3, lc_ascender)], 12)
    ]
    
    # v - sharp v
    extended_catalog["v"] = [
        _polyline([(left + inset * 0.3, lc_ascender), (center_x, lc_descender), (right - inset * 0.3, lc_ascender)], 10)
    ]
    
    # w - double v
    extended_catalog["w"] = [
        _polyline([(left + inset * 0.3, lc_ascender), (left + inset * 0.5, lc_descender), (center_x, lc_ascender - H * 0.1), (right - inset * 0.5, lc_descender), (right - inset * 0.3, lc_ascender)], 16)
    ]
    
    # x - clear cross
    extended_catalog["x"] = [
        _polyline([(left + inset * 0.3, lc_ascender), (right - inset * 0.3, lc_descender)], 10),
        _polyline([(right - inset * 0.3, lc_ascender), (left + inset * 0.3, lc_descender)], 10)
    ]
    
    # y - clear descender
    extended_catalog["y"] = [
        _polyline([(left + inset * 0.3, lc_ascender), (center_x, lc_mid), (right - inset * 0.3, lc_ascender)], 10),
        _polyline([(center_x, lc_mid), (center_x, lc_descender)], 8),
        _ellipse_arc((center_x, lc_descender + radius_y * 0.15), radius_x * 0.15, radius_y * 0.15, 0, 180, 6)
    ]
    
    # z - clear angles
    extended_catalog["z"] = [
        _polyline([(left + inset * 0.3, lc_ascender), (right - inset * 0.3, lc_ascender)], 6),
        _polyline([(right - inset * 0.3, lc_ascender), (left + inset * 0.3, lc_descender)], 10),
        _polyline([(left + inset * 0.3, lc_descender), (right - inset * 0.3, lc_descender)], 6)
    ]

    # --- CLEARER PUNCTUATION ---
    
    # Period (.) - centered and clear
    extended_catalog["."] = [
        _ellipse_arc((center_x, base + inset_y * 0.2), radius_x * 0.06, radius_y * 0.06, 0, 360, 6)
    ]
    
    # Comma (,) - clear tail
    extended_catalog[","] = [
        _ellipse_arc((center_x, base + inset_y * 0.2), radius_x * 0.06, radius_y * 0.06, 0, 180, 4),
        _polyline([(center_x, base + inset_y * 0.15), (center_x - inset * 0.1, base)], 3)
    ]
    
    # Exclamation mark (!) - clear stem and dot
    extended_catalog["!"] = [
        _polyline([(center_x, base + inset_y * 0.4), (center_x, top - inset_y * 0.2)], 12),
        _ellipse_arc((center_x, base + inset_y * 0.2), radius_x * 0.06, radius_y * 0.06, 0, 360, 6)
    ]
    
    # Question mark (?) - clear curve
    extended_catalog["?"] = [
        _ellipse_arc((center_x, top - inset_y * 0.5), radius_x * 0.3, radius_y * 0.25, -45, 180, 12),
        _polyline([(center_x, lc_mid), (center_x, base + inset_y * 0.4)], 8),
        _ellipse_arc((center_x, base + inset_y * 0.2), radius_x * 0.06, radius_y * 0.06, 0, 360, 6)
    ]
    
    # Apostrophe (') - clear tick
    extended_catalog["'"] = [
        _polyline([(center_x, top - inset_y * 0.1), (center_x, top - inset_y * 0.4)], 4)
    ]
    
    # Quotation mark (") - clear double ticks
    extended_catalog['"'] = [
        _polyline([(center_x - inset * 0.08, top - inset_y * 0.1), (center_x - inset * 0.08, top - inset_y * 0.4)], 4),
        _polyline([(center_x + inset * 0.08, top - inset_y * 0.1), (center_x + inset * 0.08, top - inset_y * 0.4)], 4)
    ]
    
    # Hyphen (-) - clear line
    extended_catalog["-"] = [
        _polyline([(left + inset * 0.4, lc_mid), (right - inset * 0.4, lc_mid)], 6)
    ]
    
    # Space - empty stroke
    extended_catalog[" "] = [[]]

    return extended_catalog

# Create the extended catalog
EXTENDED_STROKES = _build_extended_catalog()

# Combine with original uppercase letters
COMBINED_STROKES = {**LETTER_STROKES, **EXTENDED_STROKES}

def build_extended_word_strokes(word: str, letter_height: float, letter_spacing: float, stroke_step: float = None):
    """
    Extended version of build_word_strokes that supports lowercase and punctuation
    """
    from drawing_utils import resample_polyline, LETTER_HEIGHT
    
    if not word:
        return []
    
    strokes = []
    scale = letter_height / LETTER_HEIGHT if letter_height > 0 else 1.0
    sample_step = stroke_step if stroke_step and stroke_step > 0 else max(letter_height * 0.08, 0.01)
    cursor_x = 0.0
    
    for char in word:
        # Use space character for actual spaces
        if char == ' ':
            cursor_x += LETTER_WIDTH * scale * 0.4  # Reasonable space width
            continue
            
        glyph = COMBINED_STROKES.get(char)
        if glyph is None:
            # Fallback to uppercase if character not found
            glyph = COMBINED_STROKES.get(char.upper())
        
        if glyph is None:
            print(f"Warning: Character '{char}' not supported, skipping")
            cursor_x += LETTER_WIDTH * scale * 0.5
            continue
            
        # Better scaling for different character types
        if char in '.,!?\'":;-':
            char_scale = scale * 0.6  # Punctuation
            char_spacing = letter_spacing * 0.2
        elif char.islower():
            char_scale = scale * 0.85  # Lowercase
            char_spacing = letter_spacing * 0.8
        else:
            char_scale = scale  # Uppercase
            char_spacing = letter_spacing
        
        scaled = [resample_polyline([(cursor_x + x * char_scale, y * char_scale) for (x, y) in stroke], sample_step) 
                 for stroke in glyph if stroke]
        
        strokes.extend(scaled)
        cursor_x += (LETTER_WIDTH * char_scale) + char_spacing
    
    return strokes

# Test if run directly
if __name__ == "__main__":
    print("Improved extended letters catalog loaded successfully!")
    print(f"Total characters supported: {len(COMBINED_STROKES)}")
    print("Lowercase letters:", ''.join(sorted([c for c in COMBINED_STROKES.keys() if c.islower()])))
    print("Punctuation:", ''.join(sorted([c for c in COMBINED_STROKES.keys() if not c.isalnum() and c != ' '])))