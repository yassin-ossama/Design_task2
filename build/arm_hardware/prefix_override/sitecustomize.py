import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/yassin/Mechatronics/Design/Assignment2/ros2_ws/install/arm_hardware'
