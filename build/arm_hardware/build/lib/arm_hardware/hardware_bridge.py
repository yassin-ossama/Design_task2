
import rclpy
from rclpy.node import Node

from trajectory_msgs.msg import JointTrajectory

import serial
import math


class HardwareBridge(Node):

    def __init__(self):
        super().__init__('hardware_bridge')

        # Connect to ESP32
        self.serial_port = serial.Serial(
            '/dev/ttyUSB0',
            115200,
            timeout=1
        )

        # Subscribe to joint trajectory
        self.subscription = self.create_subscription(
            JointTrajectory,
            '/arm_controller/joint_trajectory',
            self.trajectory_callback,
            10
        )

        self.get_logger().info('Hardware bridge started!')

    def trajectory_callback(self, msg):

        # Ignore empty trajectories
        if not msg.points:
            return

        # Find the positions of joint1 and joint2
        try:
            joint1_index = msg.joint_names.index('joint1')
            joint2_index = msg.joint_names.index('joint2')

        except ValueError:
            self.get_logger().warning('Joint names not found!')
            return

        # Get the first trajectory point
        positions = msg.points[0].positions

        if len(positions) <= max(joint1_index, joint2_index):
            return

        # Convert radians to degrees
        angle1 = math.degrees(positions[joint1_index])
        angle2 = math.degrees(positions[joint2_index])

        # Limit angles to the servo range
        angle1 = max(-90.0, min(90.0, angle1))
        angle2 = max(-90.0, min(90.0, angle2))

        # Prepare CSV message
        angle1 = round(angle1)
        angle2 = round(angle2)

        message = f"{angle1},{angle2}\n"

        # Send angles to ESP32
        self.serial_port.write(message.encode('utf-8'))

        self.get_logger().info(
            f'Sent to ESP32: {angle1:.2f}, {angle2:.2f}'
        )


def main(args=None):

    rclpy.init(args=args)

    hardware_bridge = HardwareBridge()

    try:
        rclpy.spin(hardware_bridge)

    except KeyboardInterrupt:
        pass

    finally:
        hardware_bridge.serial_port.close()
        hardware_bridge.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
