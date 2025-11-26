# Presentation Outline: Planar Arm Simulation

## 1. Introduction

-   **Project Goal**: To simulate a 2-link planar robotic arm drawing various geometric shapes using PyBullet.
-   **Purpose**: Demonstrate the application of forward and inverse kinematics, path planning, and robotic simulation in a practical and visual way.
-   **Key Technologies**: Python, PyBullet, and NumPy.

## 2. Core Components

### a. Shape Generation (`generate_polygon_waypoints`)

-   **Function**: Creates a list of `(x, y)` waypoints for the arm's end-effector to follow.
-   **Supported Shapes**: Triangle, Square, Pentagon, Hexagon, Circle, and more.
-   **Process**:
    1.  Calculates the vertices of the shape based on its type, size, and center.
    2.  Interpolates points along the edges to create a dense, smooth path for the arm to follow.

### b. Inverse Kinematics Engine (`solve_inverse_kinematics`)

-   **Function**: Calculates the joint angles (`theta1`, `theta2`) required for the end-effector to reach a specific `(x, y)` coordinate.
-   **Challenge**: For any reachable point, there are typically two solutions: "elbow-up" and "elbow-down."
-   **Strategies Implemented**:
    -   `closest`: Chooses the solution that requires the smallest change in joint angles, resulting in smoother motion.
    -   `hemisphere`: A specialized strategy that forces an elbow-up or elbow-down posture based on the target's position, ideal for drawing continuous shapes around the origin.

### c. Simulation Loop (`run_simulation`)

-   **Function**: Orchestrates the entire simulation.
-   **Steps**:
    1.  **Initialization**: Sets up the PyBullet physics environment, loads the plane, and the URDF model of the planar arm.
    2.  **Path Planning**: Calls `generate_polygon_waypoints` to get the path.
    3.  **Execution**:
        -   Iterates through each waypoint.
        -   Calls `solve_inverse_kinematics` to determine the target joint angles.
        -   Commands the robot's motors to move to the calculated angles using `p.setJointMotorControl2`.
        -   Draws the path of the end-effector using debug lines.
    4.  **Interaction**: Keeps the simulation window open for inspection after the drawing is complete.

## 3. Demonstration

-   **Default Run**:
    ```bash
    python main.py
    ```
    -   This will simulate the arm drawing a hexagon at the center.

-   **Drawing a Circle**:
    ```bash
    python main.py --shape circle --size 0.5
    ```
    -   Demonstrates the arm's ability to follow a curved path.

-   **Drawing a Square at a Different Location**:
    ```bash
    python main.py --shape square --center 0.5 0.5
    ```
    -   Shows how the simulation can handle off-center shapes and how the `closest` IK strategy ensures smooth transitions.

## 4. Conclusion

-   **Summary**: This project successfully combines kinematics, path planning, and simulation to create a flexible and interactive demonstration of a planar robotic arm.
-   **Future Work**:
    -   Implement obstacle avoidance.
    -   Add support for more complex shapes or free-form drawing.
    -   Integrate a more advanced controller (e.g., a PID controller) for better accuracy and stability.
    -   Extend the arm to 3D space with more links.
