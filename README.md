<img width="800" height="266" alt="sereact_gripper" src="https://github.com/user-attachments/assets/ff7d6655-78d1-4d9c-a273-009629f71614" />

# dual-arm teleop (sereact coding challenge)

wave at a webcam and two Panda arms wave back. kind of.

a ROS 2 Humble workspace: a normal webcam tracks your hands, and two Franka Panda arms in RViz follow.
no simulator, it just publishes joint states, the same kind a real robot would eat.

## how it works

```
webcam
  → MediaPipe Hands (finds up to 2 hands)
  → smoothing filter (EMA, alpha 0.25, with a dead zone so it doesn't drift)
  → turns hand motion into velocity commands
  → MoveIt Servo (IK at ~100 Hz)
  → ros2_control controllers
  → RViz
```

- left hand → left arm, right hand → right arm
- pinch (thumb + index) → gripper closes
- only moves in the XY plane + wrist yaw, because a webcam has no idea how far away you are
- the two arms share one MoveIt scene so they don't punch each other

## what actually works right now

being honest:
- **pinch to open/close the grippers: works, both arms**
- moving the arms with your hands: everything's wired up (MoveIt Servo is configured), it's just not mapped to the hand yet

| you do | it does |
|---|---|
| pinch left hand | left gripper closes |
| open left hand | left gripper opens |
| pinch right hand | right gripper closes |
| open right hand | right gripper opens |

## you need

Ubuntu 22.04, ROS 2 Humble, Python 3.10+, a webcam.

```bash
sudo apt update
sudo apt install -y \
  ros-humble-moveit \
  ros-humble-moveit-servo \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers \
  ros-humble-joint-state-broadcaster \
  ros-humble-position-controllers \
  ros-humble-gripper-controllers \
  ros-humble-joint-trajectory-controller

pip install mediapipe opencv-python numpy
```

## build

```bash
cd ~/sereact_ws
git submodule update --init --recursive   # pymoveit2
colcon build --symlink-install
source install/setup.bash
```

## run

three terminals, and `source ~/sereact_ws/install/setup.bash` in each. yes, each.

```bash
# 1: RViz + MoveIt + controllers. wait until you see both arms
ros2 launch dual_arm_moveit_config_v2 demo.launch.py

# 2: MoveIt Servo
ros2 launch dual_arm_moveit_config_v2 servo.launch.py

# 3: the teleop node. a camera window opens with your hand skeleton on it
ros2 run dual_panda_teleop ee_teleop_node
```

tips: stand 1-2 m from the camera, have good light, and pinch like you mean it.

## topics

| topic | type | what |
|---|---|---|
| `/joint_states` | `sensor_msgs/JointState` | all joint angles |
| `/servo_left/delta_twist_cmds` | `geometry_msgs/TwistStamped` | left arm velocity → Servo |
| `/servo_right/delta_twist_cmds` | `geometry_msgs/TwistStamped` | right arm velocity → Servo |
| `/left_arm_controller/joint_trajectory` | `trajectory_msgs/JointTrajectory` | left arm → controller |
| `/right_arm_controller/joint_trajectory` | `trajectory_msgs/JointTrajectory` | right arm → controller |

frames: planning `dual_arm_base_link`, left hand `left_panda_hand`, right hand `right_panda_hand`.

## why i did it this way

- **MoveIt Servo, not replanning.** a full plan takes 200-800 ms, so the arms freeze while you wave. Servo streams IK at ~100 Hz, ~10 ms delay.
- **two Servo instances.** one planning group for both arms with one target kept failing IK. two separate ones, 7 joints each, just work.
- **smoothing.** MediaPipe is jittery at ~30 Hz. EMA (alpha 0.25) calms it down, and the dead zone stops drift when you hold still.
- **2D + yaw.** no depth camera, so `linear.z` is always 0. wrist yaw comes from the angle between the wrist (landmark 0) and the middle finger base (landmark 9).

## not perfect

- no depth, Z is stuck. a depth camera would fix that
- bad light or hands out of frame = sad tracking
- the gripper is open/closed by position, no force feedback

## links

- [MoveIt Servo tutorial](https://moveit.picknik.ai/main/doc/examples/realtime_servo/realtime_servo_tutorial.html)
- [MediaPipe Hands](https://developers.google.com/mediapipe/solutions/vision/hand_landmarker)
- [pymoveit2 by AndrejOrsula](https://github.com/AndrejOrsula/pymoveit2)
- [Franka ROS2](https://github.com/frankaemika/franka_ros2)
- [ros2_control](https://control.ros.org/humble/index.html)

made by Karima for the Sereact teleoperation coding challenge
