"""Controller Node for Brickbot."""

import sys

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

        self._theta = 0.0
        self._phi = 0.0
        self._phi_old = None
        self._odom_x = 0.0
        self._odomy = 0.0


        self._odom_pub = self.create_publisher(Odometry, '/odom', 10)

        self._goal_sub = self.create_subscription(PoseStamped, "/goal_pose", self.goal_callback, 10)
        self._joint_sub = self.create_subscription(JointState, "/joint_states", self.joint_state_callback, 10)

        self._timer = self.create_timer( 1.0 /100.0, self.timer_callback)

    def timer_callback(self):
        """Publish wheel odometry"""
        odom_msg = Odometry()

        odom_msg.header.stamp = self.get_clock().now().to_msg()
        odom_msg.header.frame_id = "odom"
        odom_msg.child_frame_id = "base_link"

        self._odom_pub.publish(odom_msg)

    def goal_callback(self, msg):
        """Receive desired robot pose"""
        

    def joint_state_callback(self, msg):
        """Receive joint values"""
        self._theta = msg.position[msg.name.index("theta")]
        self._phi = msg.position[msg.name.index("phi")]

        pass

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
