"""Simulate Brickbot robot."""

import math
import sys

import rclpy
from brickbot_interfaces.msg import Tilt
from brickbot_interfaces.srv import Place
from geometry_msgs.msg import TransformStamped, Twist
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import JointState
from std_srvs.srv import Empty
from tf2_ros import TransformBroadcaster
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster
from visualization_msgs.msg import Marker, MarkerArray

from brickbot.physics import Brick, Robot


class Simulation(Node):
    """
    Simulate Brickbot Robot.

    Publishes
    ---------
    joint_states : sensor_msgs/msg/JointState - Current position of each of the robot's joints

    Parameters
    ----------
    platform_height : flaot - Height parameter for robot platform
    platform_length : float - Length of platform
    wheel_radius : float - Radius of wheel
    max_velocity : float - Maximum velocity of robot is capable of

    Services
    --------
    place : brickbot_interfaces/srv/Place - Place a brick in the simulation
    drop : std_srvs/srv/Empty - Drop the brick

    Subscribes
    ----------
    cmd_vel : geometry_msgs/msg/Twist - Velocity of robot
    tilt : brickbot_interfaces/msg/Tilt - Tilt of platform

    """

    def __init__(self):
        """Create simulation node."""
        super().__init__("simulation")
        self.get_logger().info("Simulation Node")

        self.declare_parameter("platform_height", 0.5)
        self._platform_height = self.get_parameter("platform_height").value

        self.declare_parameter("platform_length", 0.4)
        self._platform_length = self.get_parameter("platform_length").value

        self.declare_parameter("wheel_radius", 0.1)
        self._wheel_radius = self.get_parameter("wheel_radius").value

        self.declare_parameter("max_velocity", 0.1)
        self._max_velocity = self.get_parameter("max_velocity").value

        self.declare_parameter("width", 5.0)
        self._width = self.get_parameter("width").value

        self.declare_parameter("length", 5.0)
        self._length = self.get_parameter("length").value

        # Initial robot position
        self.declare_parameter("x0", 0.0)
        self._x0 = self.get_parameter("x0").value

        self.declare_parameter("y0", 0.0)
        self._y0 = self.get_parameter("y0").value

        self.declare_parameter("gravity", 9.81)
        self._gravity = self.get_parameter("gravity").value

        self.declare_parameter("timestep", 0.01)
        self._timestep = self.get_parameter("timestep").value

        self.declare_parameter("brick_side_length", 0.1)
        self._brick_side_length = self.get_parameter("brick_side_length").value

        self._brick_dropped = False
        self._brick_on_platform = False
        self._brick_left_platform = False
        self._brick_robot_relative_distance_x = 0.0
        self._brick_robot_relative_distance_y = 0.0

        # Initialize the joint angles
        self._theta = 0.0
        self._phi = 0.0

        # Initialize Tilt Angle
        self._tilt_angle = 0.0

        # Initialize quaternion
        self._qx = 0.0
        self._qy = 0.0
        self._qz = 0.0
        self._qw = 1.0

        # Initialize velocity command
        self._velocity = Twist()

        self._joint_pub = self.create_publisher(JointState, "joint_states", 10)
        self._arena_pub = self.create_publisher(
            MarkerArray, "/visualization_marker_array", 10
        )
        self._brick_pub = self.create_publisher(Marker, "/visualization_marker", 10)

        self._tmr = self.create_timer(self._timestep, self.timer_callback)
        self._vel_cmd_sub = self.create_subscription(Twist, "cmd_vel", self.vel_cmd_callback, 10)
        self._tilt_sub = self.create_subscription(Tilt, "/tilt", self.tilt_platform_callback, 10)
        self._place_srv = self.create_service(Place, "/place", self.place_callback)
        self._drop_srv = self.create_service(Empty, "/drop", self.drop_callback)

        self._static_broadcaster = StaticTransformBroadcaster(self)
        world_odom_tf = TransformStamped()
        world_odom_tf.header.stamp = self.get_clock().now().to_msg()
        world_odom_tf.header.frame_id = "world"
        world_odom_tf.child_frame_id = "odom"
        world_odom_tf.transform.translation.x = self._x0
        world_odom_tf.transform.translation.y = self._y0
        world_odom_tf.transform.translation.z = 0.0
        world_odom_tf.transform.rotation.w = 1.0
        self._static_broadcaster.sendTransform(world_odom_tf)

        self._tf_broadcaster = TransformBroadcaster(self)

        # Create Robot and Brick Objects in Simulation Node
        self._robot = Robot((self._x0, self._y0, 0.0), self._timestep)
        self._brick = Brick(
            (self._x0, self._y0, self._platform_height),
            self._gravity,
            self._brick_side_length,
            self._timestep,
        )

    def timer_callback(self):
        """Publish Joint Positions."""
        forward_velocity_x = self._velocity.linear.x
        forward_velocity_y = self._velocity.linear.y

        # Calculate direction
        if forward_velocity_x != 0.0 or forward_velocity_y != 0:
            self._theta = math.atan2(forward_velocity_y, forward_velocity_x)

        # Calculate Speed and update wheel rotation
        speed = math.sqrt(forward_velocity_x**2 + forward_velocity_y**2)
        self._phi += (speed * self._timestep) / self._wheel_radius

        # Call drive method from physics simulator
        self._robot.drive((forward_velocity_x, forward_velocity_y))
        self._robot.tilt(self._tilt_angle)

        # Get updated state
        robot_x, robot_y, alpha = self._robot.configuration

        base_tf = TransformStamped()
        base_tf.header.stamp = self.get_clock().now().to_msg()
        base_tf.header.frame_id = "odom"
        base_tf.child_frame_id = "base_link"
        base_tf.transform.translation.x = robot_x - self._x0
        base_tf.transform.translation.y = robot_y - self._y0
        base_tf.transform.translation.z = 0.0
        base_tf.transform.rotation.w = 1.0
        self._tf_broadcaster.sendTransform(base_tf)

        joint_msg = JointState()

        # BEGIN_CITATION [4]
        joint_msg.header.stamp = self.get_clock().now().to_msg()
        # END_CITATION
        joint_msg.name = ["alpha", "theta", "phi"]
        joint_msg.position = [alpha, self._theta, self._phi]
        self._joint_pub.publish(joint_msg)

        if self._brick_dropped == True:
            self._brick.drop_gravity()

            brick_x, brick_y, brick_z = self._brick.position

            # Check xy plane position
            distance_x = abs(brick_x - robot_x)
            distance_y = abs(brick_y - robot_y)

            if (
                not self._brick_left_platform
                and distance_x <= (self._platform_length / 2)
                and distance_y <= (self._platform_length / 2)
                and brick_z <= 0.47
            ):
                self._brick.position = (brick_x, brick_y, 0.47)
                self._brick.stop()
                self._brick_dropped = False
                self._brick_robot_relative_distance_x = brick_x - robot_x
                self._brick_robot_relative_distance_y = brick_y - robot_y
                self._brick_on_platform = True

            # Collision Check
            elif brick_z <= self._brick_side_length / 2:
                self._brick.position = (brick_x, brick_y, self._brick_side_length / 2)
                self._brick.stop()
                self._brick_dropped = False

        # Brick Landed on Platform
        if self._brick_on_platform == True:
            self._brick.slide_ramp(alpha)
            brick_x, brick_y, brick_z = self._brick.position

            # Use brick slide distance attribute from physics.py
            # Add initial relative offset position to amount brick slides
            distance_on_platform = (
                self._brick_robot_relative_distance_x + self._brick.brick_slide_distance
            )

            # Check if brick falls off platform
            if abs(distance_on_platform) > self._platform_length / 2:
                self._brick_on_platform = False
                self._brick_dropped = True
                self._brick_left_platform = True
                self._brick.stop()

            height_above_platform = 0.06
            hinge_height = 0.41

            # Extra term accounts for vertical offset of the brick
            tilt_brick_x = distance_on_platform * math.cos(
                alpha
            ) + height_above_platform * math.sin(alpha)
            tilt_brick_z = -distance_on_platform * math.sin(
                alpha
            ) + height_above_platform * math.cos(alpha)

            # Now convert back to world coordinatees
            brick_world_x = robot_x + tilt_brick_x
            brick_world_y = robot_y + self._brick_robot_relative_distance_y
            brick_world_z = hinge_height + tilt_brick_z

            self._brick.position = (brick_world_x, brick_world_y, brick_world_z)

            # Update quaternion so it slides properly
            # BEGIN_CITATION [8]
            self._qx = 0.0
            self._qy = math.sin(self._tilt_angle / 2.0)
            self._qz = 0.0
            self._qw = math.cos(self._tilt_angle / 2.0)
            # END_CITATION

        self.create_arena()
        self.create_brick()

    def vel_cmd_callback(self, vel_msg):
        """Store velocity commands."""
        self._velocity = vel_msg

        self.get_logger().info(f"Received velocity: {self._velocity.linear.x}")

    def tilt_platform_callback(self, tilt_msg):
        """Store platform requested tilt angle."""
        self._tilt_angle = tilt_msg.angle

    def place_callback(self, request, response):
        """Place brick given location request."""
        brick_x = request.position.x
        brick_y = request.position.y
        brick_z = request.position.z
        self._brick.position = (brick_x, brick_y, brick_z)
        self._brick.stop()
        self._brick_dropped = False
        self._brick_on_platform = False

        # reset quaternion
        self._qx = 0.0
        self._qy = 0.0
        self._qz = 0.0
        self._qw = 1.0

        return response

    def drop_callback(self, request, response):
        """Drop the Brick."""
        self._brick_dropped = True
        return response

    def create_arena(self):
        """Create Arena Elements."""
        wall1 = Marker()
        wall1.header.stamp = self.get_clock().now().to_msg()
        wall1.header.frame_id = "world"
        wall1.ns = "arena"
        wall1.id = 0
        wall1.type = Marker.CUBE
        wall1.action = Marker.ADD
        wall1.scale.x = self._length
        wall1.scale.y = 0.1
        wall1.scale.z = 0.5
        wall1.pose.position.x = 0.0
        wall1.pose.position.y = self._width / 2
        wall1.pose.position.z = 0.25
        wall1.pose.orientation.x = 0.0
        wall1.pose.orientation.y = 0.0
        wall1.pose.orientation.z = 0.0
        wall1.pose.orientation.w = 1.0
        wall1.color.r = 0.13
        wall1.color.g = 0.59
        wall1.color.b = 0.95
        wall1.color.a = 1.0

        wall2 = Marker()
        wall2.header.stamp = self.get_clock().now().to_msg()
        wall2.header.frame_id = "world"
        wall2.ns = "arena"
        wall2.id = 1
        wall2.type = Marker.CUBE
        wall2.action = Marker.ADD
        wall2.scale.x = self._length
        wall2.scale.y = 0.1
        wall2.scale.z = 0.5
        wall2.pose.position.x = 0.0
        wall2.pose.position.y = -self._width / 2
        wall2.pose.position.z = 0.25
        wall2.pose.orientation.x = 0.0
        wall2.pose.orientation.y = 0.0
        wall2.pose.orientation.z = 0.0
        wall2.pose.orientation.w = 1.0
        wall2.color.r = 0.13
        wall2.color.g = 0.59
        wall2.color.b = 0.95
        wall2.color.a = 1.0

        wall3 = Marker()
        wall3.header.stamp = self.get_clock().now().to_msg()
        wall3.header.frame_id = "world"
        wall3.ns = "arena"
        wall3.id = 2
        wall3.type = Marker.CUBE
        wall3.action = Marker.ADD
        wall3.scale.x = 0.1
        wall3.scale.y = self._width
        wall3.scale.z = 0.5
        wall3.pose.position.x = -self._length / 2
        wall3.pose.position.y = 0.0
        wall3.pose.position.z = 0.25
        wall3.pose.orientation.x = 0.0
        wall3.pose.orientation.y = 0.0
        wall3.pose.orientation.z = 0.0
        wall3.pose.orientation.w = 1.0
        wall3.color.r = 0.13
        wall3.color.g = 0.59
        wall3.color.b = 0.95
        wall3.color.a = 1.0

        wall4 = Marker()
        wall4.header.stamp = self.get_clock().now().to_msg()
        wall4.header.frame_id = "world"
        wall4.ns = "arena"
        wall4.id = 3
        wall4.type = Marker.CUBE
        wall4.action = Marker.ADD
        wall4.scale.x = 0.1
        wall4.scale.y = self._width
        wall4.scale.z = 0.5
        wall4.pose.position.x = self._length / 2
        wall4.pose.position.y = 0.0
        wall4.pose.position.z = 0.25
        wall4.pose.orientation.x = 0.0
        wall4.pose.orientation.y = 0.0
        wall4.pose.orientation.z = 0.0
        wall4.pose.orientation.w = 1.0
        wall4.color.r = 0.13
        wall4.color.g = 0.59
        wall4.color.b = 0.95
        wall4.color.a = 1.0

        arena = MarkerArray()
        arena.markers.append(wall1)
        arena.markers.append(wall2)
        arena.markers.append(wall3)
        arena.markers.append(wall4)
        self._arena_pub.publish(arena)

    def create_brick(self):
        """Create brick visualization marker."""
        brick = Marker()
        brick.header.stamp = self.get_clock().now().to_msg()
        brick.header.frame_id = "world"
        brick.ns = "arena"
        brick.id = 4
        brick.type = Marker.CUBE
        brick.action = Marker.ADD
        brick.scale.x = self._brick_side_length
        brick.scale.y = self._brick_side_length
        brick.scale.z = self._brick_side_length
        x, y, z = self._brick.position
        brick.pose.position.x = x
        brick.pose.position.y = y
        brick.pose.position.z = z
        brick.pose.orientation.x = self._qx
        brick.pose.orientation.y = self._qy
        brick.pose.orientation.z = self._qz
        brick.pose.orientation.w = self._qw
        brick.color.r = 0.91
        brick.color.g = 0.12
        brick.color.b = 0.39
        brick.color.a = 1.0
        self._brick_pub.publish(brick)

        brick_tf = TransformStamped()
        brick_tf.header.stamp = self.get_clock().now().to_msg()
        brick_tf.header.frame_id = "world"
        brick_tf.child_frame_id = "brick"

        brick_tf.transform.translation.x = x
        brick_tf.transform.translation.y = y
        brick_tf.transform.translation.z = z
        brick_tf.transform.rotation.x = self._qx
        brick_tf.transform.rotation.y = self._qy
        brick_tf.transform.rotation.z = self._qz
        brick_tf.transform.rotation.w = self._qw
    
        self._tf_broadcaster.sendTransform(brick_tf)



def main(args=None):
    """Entrypoint for the simulation ROS node."""
    try:
        with rclpy.init(args=args):
            node = Simulation()
            rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == "__main__":
    main(sys.argv)
