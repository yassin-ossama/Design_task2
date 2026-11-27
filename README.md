# Robotic Arm – ROS 2 Simulation and Hardware Control

## 1. Project Overview

This project implements a robotic arm using ROS 2 Jazzy, integrating Gazebo simulation, RViz2 visualization, GUI control, and physical hardware control using an ESP32 microcontroller.

The user can control the robotic arm through GUI sliders. The movements are reflected in Gazebo and RViz2, while the hardware bridge sends the corresponding joint angles to the ESP32 to control the physical servo motors.

## 2. Project Features

- Robotic arm model using URDF/Xacro.
- Gazebo simulation using ROS 2 Control.
- RViz2 robot visualization.
- GUI sliders for controlling joint angles.
- Trajectory publishing using `JointTrajectory`.
- Python serial bridge between ROS 2 and ESP32.
- Physical servo motor control using PWM signals.

## 3. Project Structure

```text
ros2_ws/
├── README.md
└── src/
    ├── arm_hardware/
    │   ├── arm_hardware/
    │   │   └── hardware_bridge.py
    │   ├── resource/
    │   ├── package.xml
    │   └── setup.py
    │
    ├── arm_simulation/
    │   ├── config/
    │   ├── launch/
    │   ├── rviz/
    │   ├── scripts/
    │   │   ├── slider_gui.py
    │   │   └── trajectory_publisher.py
    │   ├── urdf/
    │   ├── worlds/
    │   ├── CMakeLists.txt
    │   └── package.xml
    │
    └── esp_servo_code/
        └── esp_servo_code.ino
```

## 4. Hardware Components

- ESP32-WROOM-32 development board.
- 2 × SG90 9g servo motors.
- External regulated 5V power supply.
- Connecting wires.

### Pin Connections

| Component | ESP32 Pin |
|---|---|
| Servo 1 Signal | GPIO 18 |
| Servo 2 Signal | GPIO 19 |
| Servo Power | External 5V |
| Ground | Common GND |

## 5. Software Requirements

- Ubuntu 24.04
- ROS 2 Jazzy
- Gazebo
- RViz2
- Python 3
- Arduino IDE
- ESP32 board support package
- ESP32Servo library

### Dependencies Installation

Install the required ROS 2 packages:

```bash
sudo apt install ros-jazzy-ros-gz ros-jazzy-gz-ros2-control \
  ros-jazzy-ros2-controllers \
  ros-jazzy-robot-state-publisher ros-jazzy-xacro \
  ros-jazzy-rviz2 python3-tk python3-serial
```

## 6. Building the Workspace

Navigate to the workspace:

```bash
cd ~/Mechatronics/Design/Assignment2/ros2_ws
```

Source ROS 2:

```bash
source /opt/ros/jazzy/setup.bash
```

Build the workspace:

```bash
colcon build --symlink-install
```

Source the workspace:

```bash
source install/setup.bash
```

## 7. Running the Project

### 1. Build the Workspace

Navigate to the workspace:

```bash
cd ~/Mechatronics/Design/Assignment2/ros2_ws
```

Source ROS 2:

```bash
source /opt/ros/jazzy/setup.bash
```

Build the workspace:

```bash
colcon build --symlink-install
```

Source the workspace:

```bash
source install/setup.bash
```

### 2. Run the Complete System Using the Overall Launch File

Connect the ESP32 to the computer through USB and make sure the Arduino Serial Monitor is closed.

Open Terminal 1 and run:

```bash
source /opt/ros/jazzy/setup.bash
cd ~/Mechatronics/Design/Assignment2/ros2_ws
source install/setup.bash

ros2 launch arm_simulation simulation_control.launch.py
```

This launch file starts:

- Gazebo simulation.
- RViz2 visualization (through `sim.launch.py`).
- ROS 2 hardware bridge.

### 3. Run Components Separately (Alternative Method)

If you want to run each component individually, use three terminals.

**Terminal 1 – Gazebo and RViz2:**

```bash
source /opt/ros/jazzy/setup.bash
cd ~/Mechatronics/Design/Assignment2/ros2_ws
source install/setup.bash

ros2 launch arm_simulation sim.launch.py

This launch file starts:

- Gazebo simulation.
- RViz2 visualization
```

**Terminal 2 – Hardware Bridge:**

```bash
source /opt/ros/jazzy/setup.bash
cd ~/Mechatronics/Design/Assignment2/ros2_ws
source install/setup.bash

ros2 run arm_hardware hardware_bridge
```

## 8. Demo Trajectory Publisher

Instead of using the GUI, the trajectory publisher can be used to control the simulated arm.

Run the demo loop:

```bash
ros2 run arm_simulation trajectory_publisher.py
```

Run a single trajectory command:

```bash
ros2 run arm_simulation trajectory_publisher.py --ros-args \
  -p mode:=once -p positions:="[0.5, -0.3, 0.8, 0.0]" -p duration:=2.0
```

## 9. ROS 2 Communication Interface

### Joint Trajectory Topic

| Item | Value |
|---|---|
| Topic | `/arm_controller/joint_trajectory` |
| Message Type | `trajectory_msgs/msg/JointTrajectory` |
| Joint Names | `joint1`, `joint2`, `joint3`, `joint4` |
| Units | Radians |
| Joint Range | -1.5708 to +1.5708 rad |
| Partial Commands | Allowed |

The GUI publishes the desired joint positions in radians through the trajectory publisher.

### Hardware Bridge

The hardware bridge:

1. Subscribes to `/arm_controller/joint_trajectory`.
2. Reads the positions of `joint1` and `joint2`.
3. Converts the positions from radians to degrees.
4. Limits the angles to the range of -90° to +90°.
5. Rounds the angles to integers.
6. Sends the angles to the ESP32 through serial communication.

### Serial Communication

| Item | Value |
|---|---|
| Serial Port | `/dev/ttyUSB0` |
| Baud Rate | 115200 |
| Data Format | CSV (Comma-Separated Values) |
| Message Example | `30,-45` |

The example message represents:

- Joint 1: +30°
- Joint 2: -45°

### ESP32 Servo Angle Mapping

The ESP32 converts the received angles into servo positions:

| ROS Joint Angle | Physical Servo Position |
|---|---|
| -90° | 0° |
| 0° | 90° |
| +90° | 180° |

The ESP32 uses the ESP32Servo library to generate PWM signals for the servo motors.

## 10. Checking the Simulation

Check the active controllers:

```bash
ros2 control list_controllers
```

The `joint_state_broadcaster` and `arm_controller` should be active.

Check the joint states:

```bash
ros2 topic echo /joint_states --once
```

Check the trajectory topic:

```bash
ros2 topic echo /arm_controller/joint_trajectory
```

Publish a test trajectory:

```bash
ros2 topic pub --once /arm_controller/joint_trajectory \
trajectory_msgs/msg/JointTrajectory \
"{joint_names: ['joint1','joint2'], points: [{positions: [1.0, 0.5], time_from_start: {sec: 2}}]}"
```

## 11. How RViz2 Follows Gazebo

The `joint_state_broadcaster` publishes the simulated joint positions to `/joint_states`.

The `robot_state_publisher` uses these joint states to calculate the robot's transforms (TF).

RViz2 uses these transforms to display the robot's current position, allowing it to follow the Gazebo simulation.

Do not run `joint_state_publisher` or `joint_state_publisher_gui` at the same time as the simulation's joint state broadcaster.

## 12. Testing

The following components have been tested:

- Gazebo robotic arm simulation.
- RViz2 robot visualization.
- GUI joint control.
- ROS 2 trajectory publishing.
- Serial communication between ROS 2 and ESP32.
- Individual servo motor operation.
- Physical servo response to GUI commands.

## 13. Author

Mechatronics and Robotics Engineering Student  
Alexandria University

## 14. Repository

GitHub Repository: https://github.com/yassin-ossama/Design_task2.git