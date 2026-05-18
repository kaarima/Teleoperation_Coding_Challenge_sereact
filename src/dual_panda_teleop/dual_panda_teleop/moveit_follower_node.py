import rclpy

from rclpy.node import Node

from geometry_msgs.msg import PoseStamped

from sensor_msgs.msg import JointState

class MoveFollower(Node):

    def __init__(self):

        super().__init__("moveit_follower")

        self.left_goal = None
        self.right_goal = None

        self.pub = self.create_publisher(
            JointState,
            "/joint_states",
            10
        )

        self.create_subscription(
            PoseStamped,
            "/left_target_pose",
            self.left_cb,
            10
        )

        self.create_subscription(
            PoseStamped,
            "/right_target_pose",
            self.right_cb,
            10
        )

        self.timer = self.create_timer(
            0.05,
            self.tick
        )

    def left_cb(self,msg):

        self.left_goal = msg

    def right_cb(self,msg):

        self.right_goal = msg

    def tick(self):

        if (
            self.left_goal is None
            or
            self.right_goal is None
        ):

            return

        js = JointState()

        js.header.stamp = (
            self.get_clock()
            .now()
            .to_msg()
        )

        js.name = [

            "left_panda_joint1",
            "left_panda_joint2",
            "left_panda_joint3",
            "left_panda_joint4",
            "left_panda_joint5",
            "left_panda_joint6",
            "left_panda_joint7",

            "right_panda_joint1",
            "right_panda_joint2",
            "right_panda_joint3",
            "right_panda_joint4",
            "right_panda_joint5",
            "right_panda_joint6",
            "right_panda_joint7"

        ]

        lx = self.left_goal.pose.position.x
        ly = self.left_goal.pose.position.y

        rx = self.right_goal.pose.position.x
        ry = self.right_goal.pose.position.y

        js.position = [

            lx,
            ly,
            -lx,
            -2.5,
            ly,
            lx,
            -ly,

            rx,
            ry,
            -rx,
            -2.5,
            ry,
            rx,
            -ry

        ]

        self.pub.publish(js)


def main():

    rclpy.init()

    node = MoveFollower()

    rclpy.spin(node)

    rclpy.shutdown()


if __name__ == "__main__":

    main()