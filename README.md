
# ME450 Embedded Systems Homework 2
Author: Tyler Moran

This ROS 2 package simulates a robot catching a falling brick.

## Quickstart
1. Use `ros2 launch brickbot show_robot.launch.py` to start the arena and robot simulation.

2. Use `ros2 service call /place brickbot_interfaces/srv/Place "{position: {x: 0.0, y: 0.0, z: 1.0}}"` to place a brick.

3. Use `ros2 service call /drop std_srvs/srv/Empty "{}"` to drop a brick.

4. Use `ros2 topic pub --once /tilt brickbot_interfaces/msg/Tilt "{angle: 0.5}"` to tilt the platform.

5. Use `ros2 topic pub --once /tilt brickbot_interfaces/msg/Tilt "{angle: 0.0}"` to reset the platform.

6. Use `ros2 run brickbot catcher` in a separate terminal to start the Catcher node.

7. Use `ros2 service call /place brickbot_interfaces/srv/Place "{position: {x: 0.0, y: 0.0, z: 1.0}}"` to place a brick directly above the robot. Then use `ros2 service call /drop std_srvs/srv/Empty "{}"` to drop it onto the platform.

8. Use `ros2 topic pub --once /tilt brickbot_interfaces/msg/Tilt "{angle: 0.5}"` to tilt the platform and slide the brick off. Use `ros2 topic pub --once /tilt brickbot_interfaces/msg/Tilt "{angle: 0.0}"` to reset the platform.

9. Use `ros2 service call /place brickbot_interfaces/srv/Place "{position: {x: 1.0, y: 1.0, z: 1.0}}"` to place a brick farther away from the robot. Then use `ros2 service call /drop std_srvs/srv/Empty "{}"` to drop it. The Catcher node will detect the falling brick and the Controller will attempt to move the robot underneath it. I'm still working on finishing this part.

10. Here is a video of the robot when the brick is within catching range.

   TODO: Upload video as a GitHub issue attachment and embed it here.

11. Here is a screenshot of the robot when the brick cannot be caught.

   TODO: Add screenshot.

12. Here is a screenshot when `big_robot.yaml` is loaded by the `show_robot.launch.xml` launch file.

   TODO: Add screenshot.

## My Remaining TODOs on this assignment 
- **Catcher:** Be able to display an `"Unreachable"` marker and automatically tilt the platform after the brick is caught.
- **Big Robot:** Create `big_robot.yaml` 
- **Launch Files:** Complete `control.launch.xml` and `catcher.launch.xml`
- **Testing:** Create Launch tests (`test_brick_launch.py`, `test_frames_launch.py`).
- **Submission:** Add video/screenshots,
