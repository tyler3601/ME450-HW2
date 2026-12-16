

https://github.com/user-attachments/assets/12c2fa8a-1114-488e-97c0-2275c78adedc

# Brickbot – Autonomous Brick-Catching Robot

**Tyler Moran | Northwestern University | ME 450 Embedded Systems in Robotics**

## Overview

Developed a ROS 2 simulation of a mobile robot that autonomously
intercepts a falling brick using position feedback and a tilting
platform.

The system integrates rigid-body kinematics, gravitational
dynamics, closed-loop motion control, and coordinate
transformations within a custom Python simulation visualized
in RViz.

## Demonstration

https://github.com/user-attachments/assets/12c2fa8a-1114-488e-97c0-2275c78adedc

## Technical Features

- Autonomous detection and interception of falling objects
- Proportional position control
- Wheel odometry
- Gravitational and inclined-plane dynamics
- Collision detection
- TF2 coordinate transformations
- URDF and Xacro robot modeling
- Custom ROS 2 messages and services
- Automated demonstration sequence

## System Architecture

| Node | Function |
|------|----------|
| `simulation` | Simulates robot motion, brick dynamics, and collisions |
| `controller` | Computes velocity commands and estimates robot position |
| `catcher` | Detects falling bricks and publishes interception goals |
| `demo` | Automates brick placement, release, and platform tilting |
| `robot_state_publisher` | Publishes robot link transformations |

## Installation

Clone the repository into a ROS 2 workspace.

```bash
mkdir -p ~/brickbot_ws/src
cd ~/brickbot_ws/src
git clone https://github.com/tyler3601/ME450-HW2.git
```

Build and source the workspace.

```bash
cd ~/brickbot_ws
colcon build --symlink-install
source install/setup.bash
```

## Running the Demonstration

Launch the complete automated demonstration:

```bash
ros2 launch brickbot demo.launch.xml
```

The demonstration automatically performs the following sequence:

1. Initialize the robot and simulation environment.
2. Place a brick above the robot.
3. Release the brick under gravity.
4. Detect the falling brick and command the robot toward it.
5. Catch the brick on the platform.
6. Tilt the platform to release the brick.
7. Return the platform to its horizontal position.

## Manual Control

Launch the simulation and autonomous catcher:

```bash
ros2 launch brickbot catcher.launch.xml
```

In a separate sourced terminal, use the following commands.

### Place a Brick

```bash
ros2 service call /place brickbot_interfaces/srv/Place "{position: {x: 0.23, y: 0.0, z: 2.0}}"
```

### Drop the Brick

```bash
ros2 service call /drop std_srvs/srv/Empty "{}"
```

### Tilt the Platform

```bash
ros2 topic pub --once /tilt brickbot_interfaces/msg/Tilt "{angle: -0.35}"
```

### Reset the Platform

```bash
ros2 topic pub --once /tilt brickbot_interfaces/msg/Tilt "{angle: 0.0}"
```

