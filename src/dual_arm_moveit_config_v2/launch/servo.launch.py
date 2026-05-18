import os
import yaml

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node

from moveit_configs_utils import MoveItConfigsBuilder


def load_yaml(file_path):
    try:
        with open(file_path, "r") as file:
            return yaml.safe_load(file)
    except OSError:
        return None


def generate_launch_description():
    package_share = get_package_share_directory("dual_arm_moveit_config_v2")

    moveit_config = (
        MoveItConfigsBuilder(
            "dual_panda",
            package_name="dual_arm_moveit_config_v2"
        )
        .to_moveit_configs()
    )

    servo_left_yaml = load_yaml(
        os.path.join(package_share, "config", "servo", "servo_left.yaml")
    )
    servo_right_yaml = load_yaml(
        os.path.join(package_share, "config", "servo", "servo_right.yaml")
    )
    left_servo_params = {"moveit_servo": servo_left_yaml}
    right_servo_params = {"moveit_servo": servo_right_yaml}

    left_servo = Node(
        package="moveit_servo",
        executable="servo_node_main",
        name="left_servo",
        parameters=[
            left_servo_params,
            moveit_config.to_dict(),
        ],
        output="screen"
    )

    right_servo = Node(
        package="moveit_servo",
        executable="servo_node_main",
        name="right_servo",
        parameters=[
            right_servo_params,
            moveit_config.to_dict(),
        ],
        output="screen"
    )

    return LaunchDescription([
        left_servo,
        right_servo
    ])