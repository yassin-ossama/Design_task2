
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

        # Find the positions of all four joints
        joint_names = ['joint1', 'joint2', 'joint3', 'joint4']

        try:
            joint_indices = [
                msg.joint_names.index(name)
                for name in joint_names
            ]

        except ValueError:
            self.get_logger().warning('Joint names not found!')
            return

        # Get the first trajectory point
        positions = msg.points[0].positions

        if len(positions) <= max(joint_indices):
            return

        # Convert radians to degrees and limit angles
        angles = []

        for index in joint_indices:

            angle = math.degrees(positions[index])

            angle = max(-90.0, min(90.0, angle))

            angles.append(round(angle))

        # Prepare CSV message
        message = ','.join(map(str, angles)) + '\n'

        # Send angles to ESP32
        self.serial_port.write(message.encode('utf-8'))

        self.get_logger().info(
            f'Sent to ESP32: {angles}'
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
