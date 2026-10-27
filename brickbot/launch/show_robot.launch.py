"""Display the slidebot in rviz."""

from launch import LaunchDescription
from launch.substitutions import (
    Command,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.substitutions import ExecutableInPackage, FindPackageShare


def generate_launch_description():
    """Generate launch description for Brickbot visualizatoin."""
    return LaunchDescription(
        [
            Node(
                package="robot_state_publisher",
                executable="robot_state_publisher",
                parameters=[
                    {
                        "robot_description": Command(
                            [
                                ExecutableInPackage("xacro", "xacro"),
                                " ",
                                PathJoinSubstitution(
                                    [
                                        FindPackageShare("brickbot"),
                                        "urdf",
                                        "robot.urdf.xacro",
                                    ]
                                ),
                            ]
                        )
                    }
                ],
            ),
            Node(
                package="brickbot",
                executable="simulation",
                parameters=[
                    PathJoinSubstitution(
                        [FindPackageShare("brickbot"), "config", "robot.yaml"]
                    ),
                    PathJoinSubstitution(
                        [FindPackageShare("brickbot"), "config", "simulation.yaml"]
                    ),
                ],
            ),
            Node(
                package="brickbot",
                executable="controller",
                parameters=[
                    PathJoinSubstitution(
                        [FindPackageShare("brickbot"), "config", "robot.yaml"]
                    ),
                ],
            ),
            Node(
                package="rviz2",
                executable="rviz2",
                arguments=[
                    "-d",
                    PathJoinSubstitution(
                        [FindPackageShare("brickbot"), "config", "view_robot.rviz"]
                    ),
                ],
            ),
        ]
    )
