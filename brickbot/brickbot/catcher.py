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
import tf2_ros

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
        super().__init__("catcher")
        self.get_logger().info("Catcher Node")

        self._z_prev = None

        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)


        self._goal_pub = self.create_publisher(PoseStamped, "/goal_pose", 10)
        self._marker_pub = self.create_publisher(Marker, "/visualization_marker", 10)
        self._tilt_pub = self.create_publisher(PoseStamped, "/tilt", 10)

        self._timer = self.create_timer( 1.0 /10.0, self.timer_callback)


    def timer_callback(self):
        """Get brick position from tf tree"""
        
        try:
            trans = self.tf_buffer.lookup_transform('world', 'brick', rclpy.time.Time())
            #self.get_logger().info(f'Transform is: {trans}')
        except tf2_ros.LookupException as e:
            # the frames don't exist yet
            self.get_logger().info(f'Lookup exception: {e}')
            return


        # Extract brick position
        x = trans.transform.translation.x
        y = trans.transform.translation.y
        z = trans.transform.translation.z

        #self.get_logger().info(f"Brick position: ({x}, {y}, {z})")

        # Check if brick is falling by seeing if position changes

        if self._z_prev is not None:
            if z < self._z_prev:
                self.get_logger().info("Brick Falling")
                goal = PoseStamped()
                goal.header.stamp = self.get_clock().now().to_msg()
                goal.header.frame_id = "world"

                goal.pose.position.x = x
                goal.pose.position.y = y

                self._goal_pub.publish(goal)


        self._z_prev = z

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
