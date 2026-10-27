"""Controller Node for Brickbot."""

import sys

import math
import rclpy
from geometry_msgs.msg import PoseStamped, Twist, TransformStamped
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import JointState
from tf2_ros import TransformBroadcaster


class Controller(Node):
    """
    Control Robot Motion.

    Publishes
    ---------
    /cmd_vel : Twist - Velocity commands sent to Simulation
    /odom : Odometry - Estimated Pose

    Subscribes
    ----------
    /goal_pose : PoseStamped - Desired pose from Catcher Node
    /joint_states : JointState - Wheel positions from simulation

    """

    def __init__(self):
        """Create Controller node."""
        super().__init__("controller")
        self.get_logger().info("Controller Node")

        self.declare_parameter("wheel_radius", 0.05)
        self._wheel_radius = self.get_parameter("wheel_radius").value

        self._theta = 0.0
        self._phi = 0.0
        self._phi_old = None
        self._odom_x = 0.0
        self._odom_y = 0.0

        self._goal = None

        self._odom_pub = self.create_publisher(Odometry, '/odom', 10)
        self._cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self._goal_sub = self.create_subscription(PoseStamped, "/goal_pose", self.goal_callback, 10)
        self._joint_sub = self.create_subscription(JointState, "/joint_states", self.joint_state_callback, 10)

        self._timer = self.create_timer( 1.0 /100.0, self.timer_callback)

    def timer_callback(self):
        """Publish wheel odometry"""
        odom_msg = Odometry()

        odom_msg.header.stamp = self.get_clock().now().to_msg()
        odom_msg.header.frame_id = "odom"
        odom_msg.child_frame_id = "base_link"

        odom_msg.pose.pose.position.x = self._odom_x
        odom_msg.pose.pose.position.y = self._odom_y

        self._odom_pub.publish(odom_msg)
        self.get_logger().info(f"robot position: ({self._odom_x:.2f}, {self._odom_y:.2f})")

        if self._goal is not None:
            error_x = self._goal.pose.position.x - self._odom_x
            error_y = self._goal.pose.position.y - self._odom_y

            cmd_msg = Twist()
            K = 0.5
            cmd_msg.linear.x = K * error_x
            cmd_msg.linear.y = K * error_y

            self._cmd_pub.publish(cmd_msg)


    def goal_callback(self, msg):
        """Receive desired robot pose"""
        self._goal = msg
        
        

    def joint_state_callback(self, msg):
        """Receive joint values"""
        self._theta = msg.position[msg.name.index("theta")]
        self._phi = msg.position[msg.name.index("phi")]

        if self._phi_old is not None:
            delta_phi = self._phi - self._phi_old
            distance = self._wheel_radius * delta_phi

            self._odom_x += distance * math.cos(self._theta)
            self._odom_y += distance * math.sin(self._theta)

        self._phi_old = self._phi

def main(args=None):
    """Entrypoint for the controller ROS node."""
    try:
        with rclpy.init(args=args):
            node = Controller()
            rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == "__main__":
    main(sys.argv)
