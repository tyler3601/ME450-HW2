"""Automated Brickbot demonstration."""

import time

import rclpy
from rclpy.node import Node
from std_srvs.srv import Empty

from brickbot_interfaces.srv import Place
from brickbot_interfaces.msg import Tilt


class Demo(Node):
    """Automatically demonstrate brick catching and platform tilting."""

    def __init__(self):
        super().__init__('demo')

        # Service clients
        self.place_client = self.create_client(Place, '/place')
        self.drop_client = self.create_client(Empty, '/drop')

        # Platform tilt publisher
        self.tilt_pub = self.create_publisher(Tilt, '/tilt', 10)

    def place_brick(self, x, y, z):
        """Place the brick at the specified coordinates."""

        request = Place.Request()

        request.position.x = x
        request.position.y = y
        request.position.z = z

        future = self.place_client.call_async(request)

        rclpy.spin_until_future_complete(self, future)

        future.result()

        self.get_logger().info(
            f'Brick placed at ({x}, {y}, {z})'
        )

    def drop_brick(self):
        """Release the brick."""

        request = Empty.Request()

        future = self.drop_client.call_async(request)

        rclpy.spin_until_future_complete(self, future)

        future.result()

        self.get_logger().info('Brick dropped')

    def tilt_platform(self, angle):
        """Set the platform angle in radians."""

        msg = Tilt()
        msg.angle = angle

        self.tilt_pub.publish(msg)

        self.get_logger().info(
            f'Platform angle: {angle} radians'
        )

    def run_demo(self):
        """Execute the demonstration sequence."""

        self.get_logger().info('Waiting for simulation...')

        # Wait for services
        if not self.place_client.wait_for_service(timeout_sec=30.0):
            raise RuntimeError('Place service unavailable')

        if not self.drop_client.wait_for_service(timeout_sec=30.0):
            raise RuntimeError('Drop service unavailable')

        # Allow RViz to initialize
        time.sleep(15.0)

        # Start with a level platform
        self.tilt_platform(0.0)

        time.sleep(1.0)

        # Place brick
        self.place_brick(0.23, 0.0, 2.0)

        time.sleep(3.0)

        # Drop brick
        self.drop_brick()

        # Allow robot to catch the brick
        time.sleep(3.0)

        # Tilt platform
        self.tilt_platform(-0.35)

        time.sleep(2.0)

        # Reset platform
        self.tilt_platform(0.0)

        time.sleep(1.0)

        self.get_logger().info('Demonstration complete!')


def main(args=None):
    """Run the automated demonstration."""

    with rclpy.init(args=args):
        node = Demo()

        try:
            node.run_demo()
        finally:
            node.destroy_node()


if __name__ == '__main__':
    main()