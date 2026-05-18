# Dual-Arm Teleoperation (ROS 2 Humble)

This workspace provides dual-arm teleoperation for a pair of Franka Panda arms using webcam hand tracking. The system uses MoveIt Servo for low-latency streaming control and publishes gripper commands from pinch gestures.

## Dependencies

System packages (Ubuntu + ROS 2 Humble):

- ROS 2 Humble
- MoveIt 2 + MoveIt Servo
- ros2_control + ros2_controllers
- Python message packages

Example install commands:

```bash
sudo apt update
sudo apt install -y \
  ros-humble-moveit \
  ros-humble-moveit-servo \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers \
  ros-humble-geometry-msgs \
  ros-humble-sensor-msgs
```

Python packages (camera + hand tracking):

```bash
pip install mediapipe opencv-python numpy
```

## Build

From the workspace root:

```bash
source /opt/ros/humble/setup.bash
colcon build --packages-select \
  dual_arm_description \
  dual_arm_moveit_config_v2 \
  dual_panda_teleop
```

## Run

Recommended launch order (separate terminals):

1) Core MoveIt + RViz:

```bash
source install/setup.bash
ros2 launch dual_arm_moveit_config_v2 demo.launch.py
```

2) MoveIt Servo nodes:

```bash
source install/setup.bash
ros2 launch dual_arm_moveit_config_v2 servo.launch.py
```

3) Hand teleoperation:

```bash
source install/setup.bash
ros2 launch dual_panda_teleop teleop.launch.py
```

## Teleoperation Behavior

- Left hand -> left arm
- Right hand -> right arm
- 2D translation + 1D yaw
- Pinch gesture opens/closes the corresponding gripper

### Key Topics

- /left_servo/delta_twist_cmds (geometry_msgs/TwistStamped)
- /right_servo/delta_twist_cmds (geometry_msgs/TwistStamped)
- /left_gripper_cmd (std_msgs/Bool)
- /right_gripper_cmd (std_msgs/Bool)
- /joint_states (sensor_msgs/JointState)

## Notes

- The Servo nodes rely on MoveIt planning groups: left_arm and right_arm.
- No absolute paths are used in launch/config files.
- If you see warnings about missing finger joints, ensure teleop is running so gripper joint states are published.

### Troubleshooting

- RViz crash with `GLIBC_PRIVATE` from `/snap/core20`: remove conflicting snap runtime or install RViz from apt and run with a clean `LD_LIBRARY_PATH`.
- Camera not found: confirm `/dev/video0` is present and your user is in the `video` group (`sudo usermod -a -G video $USER`, then log out/in).
