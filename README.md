Your push worked! Now I can see your exact files. Here is the accurate README based on your real setup:

```bash
cd ~/sereact_ws
nano README.md
```

Paste this exactly:

```markdown
# Dual-Arm Teleoperation System — Sereact Coding Challenge

A ROS2 Humble workspace for real-time teleoperation of dual Franka Panda robot 
arms using hand tracking from a standard webcam. The operator controls two 6DOF 
arms visualized in RViz by moving their hands in front of the camera. No 
simulator is used — the system publishes joint states compatible with a real robot.

---

## System Requirements

- Ubuntu 22.04
- ROS2 Humble
- Standard webcam (USB or built-in)
- Python 3.10+

---

## Architecture

```
Webcam
  → MediaPipe Hands (landmark detection, up to 2 hands)
  → EMA noise filter (alpha=0.25, dead zone applied)
  → Twist velocity conversion (2D + 1D rotation)
  → MoveIt Servo (streaming IK ~100Hz)
  → ros2_control joint trajectory controllers
  → RViz visualization
```

- Left hand  → controls left arm  (planning group: left_arm)
- Right hand → controls right arm (planning group: right_arm)
- Pinch gesture (thumb tip + index tip) → gripper open/close
- Motion constrained to XY plane + Z-axis yaw (no depth camera needed)
- Self-collision avoidance via MoveIt planning scene (shared between both arms)

---

## Workspace Structure

```
sereact_ws/
  src/
    dual_arm_description/          # URDF/xacro: dual Panda arms + grippers
      config/
        controllers.yaml           # ros2_control controller definitions
    dual_arm_moveit_config_v2/     # MoveIt2 config
      config/
        servo/
          servo_left.yaml          # MoveIt Servo config for left arm
          servo_right.yaml         # MoveIt Servo config for right arm
      launch/
        demo.launch.py             # RViz + MoveIt + controllers
        servo.launch.py            # MoveIt Servo nodes (left + right)
        move_group.launch.py
        spawn_controllers.launch.py
    dual_panda_teleop/             # Teleoperation package
      dual_panda_teleop/
        ee_teleop_node.py          # Main teleop node (camera + hand tracking)
        hand_teleop_node.py        # Hand pose processing
        gripper_node.py            # Gripper gesture control
        moveit_follower_node.py    # MoveIt Servo twist publisher
      launch/
        teleop.launch.py           # Launches full teleop pipeline
    pymoveit2/                     # Third-party: AndrejOrsula/pymoveit2
```

---

## Install Dependencies

```bash
# ROS2 MoveIt and control packages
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

# Python packages
pip install mediapipe opencv-python numpy
```

---

## Build

```bash
cd ~/sereact_ws

# Initialize pymoveit2 submodule
git submodule update --init --recursive

# Build the workspace
colcon build --symlink-install

# Source
source install/setup.bash
```

---

## Run

Open **three terminals**. In each one, source the workspace first:

```bash
source ~/sereact_ws/install/setup.bash
```

**Terminal 1 — RViz + MoveIt + controllers:**
```bash
ros2 launch dual_arm_moveit_config_v2 demo.launch.py
```
Wait until RViz opens and both arms are visible before proceeding.

**Terminal 2 — MoveIt Servo nodes:**
```bash
ros2 launch dual_arm_moveit_config_v2 servo.launch.py
```
Wait until you see no crash — expected log: planning scene monitor active.

**Terminal 3 — Teleoperation node:**
```bash
ros2 run dual_panda_teleop ee_teleop_node
```
A camera window opens showing the live feed with hand landmarks drawn.

---

## How to Operate

| Action | Result |
|---|---|
| Move **left hand** in any direction | Left arm end-effector follows in XY plane |
| Move **right hand** in any direction | Right arm end-effector follows in XY plane |
| Rotate **left wrist** | Left arm rotates around Z axis |
| Rotate **right wrist** | Right arm rotates around Z axis |
| **Pinch** left hand (thumb + index close together) | Left gripper closes |
| **Open** left hand | Left gripper opens |
| **Pinch** right hand | Right gripper closes |
| **Open** right hand | Right gripper opens |

**Operating tips:**
- Stand **1–2 meters** from the camera
- Ensure **good lighting** on your hands
- Both hands can be tracked simultaneously
- Small tremors are filtered out automatically — only deliberate movement drives the arms
- The system constrains motion to a reachable workspace automatically via MoveIt

---

## Key ROS Topics

| Topic | Type | Description |
|---|---|---|
| `/joint_states` | `sensor_msgs/JointState` | All joint angles published continuously |
| `/servo_left/delta_twist_cmds` | `geometry_msgs/TwistStamped` | Left arm velocity input to Servo |
| `/servo_right/delta_twist_cmds` | `geometry_msgs/TwistStamped` | Right arm velocity input to Servo |
| `/left_arm_controller/joint_trajectory` | `trajectory_msgs/JointTrajectory` | Left arm output to controller |
| `/right_arm_controller/joint_trajectory` | `trajectory_msgs/JointTrajectory` | Right arm output to controller |

Planning frame: `dual_arm_base_link`  
Left EE frame: `left_panda_hand`  
Right EE frame: `right_panda_hand`

---

## Design Decisions

**MoveIt Servo over OMPL replanning**  
Full trajectory planning takes 200–800ms per call, causing freezing during 
real-time hand tracking. MoveIt Servo streams incremental IK at ~100Hz with 
~10ms latency — safe for a real robot to consume directly.

**Two independent Servo instances**  
A single dual_arm planning group with one EE target causes IK failures (cannot 
sample valid states for 14 joints with a single target). Two independent Servo 
nodes each solve for 7 joints — reliable and decoupled.

**EMA noise filtering**  
MediaPipe landmarks are noisy at ~30Hz. Exponential moving average (alpha=0.25) 
removes high-frequency jitter. A dead zone ignores sub-threshold movement to 
prevent drift when the operator holds still.

**2D + 1D constraint**  
Since no depth camera is available, twist.linear.z is always set to 0.0. 
Wrist yaw is extracted from the angle between wrist landmark (0) and middle 
finger MCP (9), mapped to twist.angular.z.

---

## Limitations

- No depth control (Z axis fixed) — depth camera would enable full 3D
- Tracking degrades in poor lighting or when hands leave the frame
- Gripper uses position threshold, not force feedback

---

## References

- [MoveIt Servo Tutorial](https://moveit.picknik.ai/main/doc/examples/realtime_servo/realtime_servo_tutorial.html)
- [MediaPipe Hands](https://developers.google.com/mediapipe/solutions/vision/hand_landmarker)
- [pymoveit2 — AndrejOrsula](https://github.com/AndrejOrsula/pymoveit2)
- [Franka ROS2](https://github.com/frankaemika/franka_ros2)
- [ros2_control](https://control.ros.org/humble/index.html)

---

## Author

Karima — Sereact Teleoperation Coding Challenge
```

Then commit and push:

```bash
git add README.md
git commit -m "Update README with accurate project structure and run instructions"
git push origin main
```