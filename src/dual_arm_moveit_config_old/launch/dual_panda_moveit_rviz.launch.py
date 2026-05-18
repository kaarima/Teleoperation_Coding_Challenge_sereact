from launch import LaunchDescription
from launch_ros.actions import Node

from ament_index_python.packages import get_package_share_directory

import os
import xacro


def generate_launch_description():

    desc_pkg = get_package_share_directory(
        "dual_arm_description"
    )

    moveit_pkg = get_package_share_directory(
        "dual_arm_moveit_config"
    )

    urdf_path = os.path.join(
        desc_pkg,
        "urdf",
        "dual_panda.urdf.xacro"
    )

    srdf_path = os.path.join(
        moveit_pkg,
        "config",
        "dual_panda.srdf.xacro"
    )

    rviz_config = os.path.join(
        moveit_pkg,
        "rviz",
        "dual_panda_moveit.rviz"
    )

    robot_description = {

        "robot_description":

        xacro.process_file(
            urdf_path
        ).toxml()

    }

    robot_description_semantic = {

        "robot_description_semantic":

        xacro.process_file(
            srdf_path
        ).toxml()

    }

    rsp = Node(

        package=
        "robot_state_publisher",

        executable=
        "robot_state_publisher",

        parameters=[

            robot_description

        ],

        output="screen"

    )

    jsp = Node(

        package=
        "joint_state_publisher",

        executable=
        "joint_state_publisher",

        output="screen"

    )

    move_group = Node(

        package=
        "moveit_ros_move_group",

        executable=
        "move_group",

        parameters=[

            robot_description,

            robot_description_semantic

        ],

        output="screen"

    )

    rviz = Node(

        package=
        "rviz2",

        executable=
        "rviz2",

        arguments=[

            "-d",

            rviz_config

        ],

        parameters=[

            robot_description,

            robot_description_semantic

        ],

        output="screen"

    )

    return LaunchDescription([

        rsp,

        jsp,

        move_group,

        rviz

    ])