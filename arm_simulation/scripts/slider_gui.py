#!/usr/bin/env python3
"""Slider GUI (tkinter) that publishes JointTrajectory commands.

Moving a slider publishes the full 4-joint pose to
/arm_controller/joint_trajectory, so Gazebo, RViz2 and the real servos
(through the hardware bridge node) all follow the same command.

Needs: sudo apt install python3-tk
"""
import tkinter as tk
import math
import rclpy
from builtin_interfaces.msg import Duration
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectory, JointTrajectoryPoint

JOINT_NAMES = ['joint1', 'joint2', 'joint3', 'joint4']
LIMIT = 90
MOVE_TIME = 0.3  # seconds


class SliderPublisher(Node):
    def __init__(self):
        super().__init__('slider_gui')
        self.pub = self.create_publisher(
            JointTrajectory, '/arm_controller/joint_trajectory', 10)

    def send(self, positions):
        msg = JointTrajectory()
        msg.joint_names = JOINT_NAMES
        point = JointTrajectoryPoint()
        point.positions = [float(p) for p in positions]
        point.time_from_start = Duration(
            sec=0, nanosec=int(MOVE_TIME * 1e9))
        msg.points = [point]
        self.pub.publish(msg)


def main():
    rclpy.init()
    node = SliderPublisher()

    root = tk.Tk()
    root.title('Arm sliders -> /arm_controller/joint_trajectory')

    vars_ = []

    def publish(_=None):
        node.send([math.radians(v.get()) for v in vars_])

    for name in JOINT_NAMES:
        var = tk.DoubleVar(value=0.0)
        vars_.append(var)
        frame = tk.Frame(root)
        frame.pack(fill='x', padx=10, pady=4)
        tk.Label(frame, text=name, width=8, anchor='w').pack(side='left')
        tk.Scale(frame, from_=-LIMIT, to=LIMIT, resolution=0.01,
                 orient='horizontal', length=320, variable=var,
                 command=publish).pack(side='left')

    def center():
        for v in vars_:
            v.set(0.0)
        publish()

    tk.Button(root, text='Center', command=center).pack(pady=8)

    def spin():
        rclpy.spin_once(node, timeout_sec=0)
        root.after(20, spin)

    root.after(20, spin)
    try:
        root.mainloop()
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
