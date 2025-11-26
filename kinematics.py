import math
from typing import Optional, Tuple

# Robot physical parameters
L1 = 1.5
L2 = 1.5

def unwrap_angle(angle: float, reference: Optional[float]) -> float:
    """Shift angle by +/- 2π to stay close to the reference."""
    if reference is None:
        return angle
    delta = angle - reference
    while delta > math.pi:
        angle -= 2 * math.pi
        delta = angle - reference
    while delta < -math.pi:
        angle += 2 * math.pi
        delta = angle - reference
    return angle

def is_point_reachable(x, y):
    """Returns True if the point lies within the planar arm's workspace."""
    distance_sq = x**2 + y**2
    return (L1 - L2) ** 2 <= distance_sq <= (L1 + L2) ** 2

def forward_kinematics(theta1, theta2, base_offset=(0.0, 0.0)):
    """Computes planar end-effector position for the 2-link arm in world space."""
    x = L1 * math.cos(theta1) + L2 * math.cos(theta1 + theta2)
    y = L1 * math.sin(theta1) + L2 * math.sin(theta1 + theta2)
    return [
        x + base_offset[0],
        y + base_offset[1],
        0.01,
    ]

def solve_inverse_kinematics(x, y, reference=None, ik_strategy='closest'):
    """
    Returns the joint configuration (theta1, theta2).
    Supports 'closest' strategy and 'hemisphere' strategy.
    """
    distance_sq = x**2 + y**2
    if distance_sq > (L1 + L2)**2 or distance_sq < (L1 - L2)**2:
        return None, None # Target is unreachable

    cos_theta2 = (x**2 + y**2 - L1**2 - L2**2) / (2 * L1 * L2)
    cos_theta2 = max(-1.0, min(1.0, cos_theta2))

    # Solution 1: Elbow-up (positive sin_theta2)
    sin_theta2_up = math.sqrt(max(0.0, 1.0 - cos_theta2**2))
    theta2_up = math.atan2(sin_theta2_up, cos_theta2)
    k1_up = L1 + L2 * cos_theta2
    k2_up = L2 * sin_theta2_up
    theta1_up = math.atan2(y, x) - math.atan2(k2_up, k1_up)
    sol_up = (theta1_up, theta2_up)

    # Solution 2: Elbow-down (negative sin_theta2)
    sin_theta2_down = -math.sqrt(max(0.0, 1.0 - cos_theta2**2))
    theta2_down = math.atan2(sin_theta2_down, cos_theta2)
    k1_down = L1 + L2 * cos_theta2
    k2_down = L2 * sin_theta2_down
    theta1_down = math.atan2(y, x) - math.atan2(k2_down, k1_down)
    sol_down = (theta1_down, theta2_down)

    if ik_strategy == 'hemisphere':
        # For drawing around the origin, force elbow-up for top half, elbow-down for bottom
        if y >= -1e-6: 
            return sol_up
        else:
            return sol_down
    
    # Default 'closest' strategy
    else: 
        if reference is None:
            return sol_up # Default to elbow-up if no reference

        def angle_diff(a, b):
            return math.atan2(math.sin(a - b), math.cos(a - b))

        diff_up = angle_diff(sol_up[0], reference[0])**2 + angle_diff(sol_up[1], reference[1])**2
        diff_down = angle_diff(sol_down[0], reference[0])**2 + angle_diff(sol_down[1], reference[1])**2
        
        if diff_up <= diff_down:
            return sol_up
        else:
            return sol_down
