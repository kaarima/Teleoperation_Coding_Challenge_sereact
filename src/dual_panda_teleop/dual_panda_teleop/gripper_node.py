import rclpy

from rclpy.node import Node

from std_msgs.msg import Bool
from trajectory_msgs.msg import JointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint


class GripperNode(Node):

    def __init__(self):

        super().__init__("gripper_node")

        self.declare_parameter("open_position", 0.04)
        self.declare_parameter("closed_position", 0.0)
        self.declare_parameter("command_time", 0.2)

        self.left_pub = self.create_publisher(
            JointTrajectory,
            "/left_gripper_controller/joint_trajectory",
            10,
        )
        self.right_pub = self.create_publisher(
            JointTrajectory,
            "/right_gripper_controller/joint_trajectory",
            10,
        )

        self.create_subscription(
            Bool,
            "/left_gripper_cmd",
            self.left_cb,
            10,
        )
        self.create_subscription(
            Bool,
            "/right_gripper_cmd",
            self.right_cb,
            10,
        )

        self.left_state = None
        self.right_state = None

    def publish_gripper(self, pub, joint_name, closed):

        open_pos = float(self.get_parameter("open_position").value)
        closed_pos = float(self.get_parameter("closed_position").value)
        duration = float(self.get_parameter("command_time").value)

        target = closed_pos if closed else open_pos

        msg = JointTrajectory()
        msg.joint_names = [joint_name]

        point = JointTrajectoryPoint()
        point.positions = [target]
        point.time_from_start = rclpy.time.Duration(seconds=duration).to_msg()
        msg.points.append(point)

        pub.publish(msg)

    def left_cb(self, msg):

        if self.left_state is not None and self.left_state == msg.data:
            return

        self.left_state = msg.data
        self.publish_gripper(self.left_pub, "left_panda_finger_joint1", msg.data)

    def right_cb(self, msg):

        if self.right_state is not None and self.right_state == msg.data:
            return

        self.right_state = msg.data
        self.publish_gripper(self.right_pub, "right_panda_finger_joint1", msg.data)


def main():

    rclpy.init()

    node = GripperNode()

    rclpy.spin(node)

    rclpy.shutdown()


if __name__ == "__main__":

    main()