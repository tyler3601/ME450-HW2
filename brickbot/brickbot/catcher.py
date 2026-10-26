"""Catcher Node for Brickbot."""

import sys

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.executors import ExternalShutdownException
from visualization_msgs.msg import Marker
from rclpy.node import Node
from std_srvs.srv import Empty 
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener

from brickbot_interfaces.msg import Tilt


class Catcher(Node):
    """
    Control Robot Motion.

    Publishes
    ---------
    /goal_pose : PoseStamped - Desired robot location to catch brick
    /visualization_marker: Marker - Marker for unreachable poistions
    /tilt : Tilt - Command platform tilt
    """

    def __init__(self):
        """Create Catcher node."""
        super().__init__("controller")
        self.get_logger().info("Catcher Node")

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)


        self._goal_pub = self.create_subscription(PoseStamped, "/goal_pose", 10)
        self._marker_pub = self.create_subscription(Marker, "/visualization_marker", 10)
        self._tilt_pub = self.create_subscription(PoseStamped, "/tilt", 10)

        self._timer = self.create_timer( 1.0 /10.0, self.timer_callback)


    def timer_callback(self):
        """Get brick position from tf tree"""
        
        time = self.get_clock().now().to_msg()
        #base_right.header.stamp = time
        #base_left.header.stamp = time
    

def main(args=None):
    """Entrypoint for the catcher ROS node."""
    try:
        with rclpy.init(args=args):
            node = Catcher()
            rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == "__main__":
    main(sys.argv)
