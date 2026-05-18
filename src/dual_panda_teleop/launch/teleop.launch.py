from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    teleop_node = Node(
        package="dual_panda_teleop",
        executable="hand_teleop",
        name="hand_teleop",
        output="screen",
        parameters=[
            {
                "show_camera": True,
                "ema_alpha": 0.25,
                "linear_sensitivity": 1.0,
                "angular_sensitivity": 1.0,
                "deadzone_linear": 0.02,
                "deadzone_angular": 0.02,
                "max_linear": 0.3,
                "max_angular": 0.5,
                "pinch_closed_threshold": 0.04,
                "pinch_open_threshold": 0.06,
                "frame_id": "dual_arm_base_link",
            }
        ],
    )

    gripper_node = Node(
        package="dual_panda_teleop",
        executable="gripper_node",
        name="gripper_node",
        output="screen",
        parameters=[
            {
                "open_position": 0.04,
                "closed_position": 0.0,
                "command_time": 0.2,
            }
        ],
    )

    return LaunchDescription([teleop_node, gripper_node])
