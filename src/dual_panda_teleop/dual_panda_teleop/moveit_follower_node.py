import rclpy

from rclpy.node import Node

from geometry_msgs.msg import PoseStamped
from geometry_msgs.msg import TwistStamped

import math


class ServoTeleop(Node):

    def __init__(self):

        super().__init__("servo_teleop")

        self.prev_left=None
        self.prev_right=None

        self.pub_left=self.create_publisher(
            TwistStamped,
            "/servo_left/delta_twist_cmds",
            10
        )

        self.pub_right=self.create_publisher(
            TwistStamped,
            "/servo_right/delta_twist_cmds",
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


    def pose_to_twist(self,msg,last):

        t=TwistStamped()

        t.header.stamp=(
            self.get_clock()
            .now()
            .to_msg()
        )

        if last is None:
            return t

        dx=(
            msg.pose.position.x
            -
            last.pose.position.x
        )

        dy=(
            msg.pose.position.y
            -
            last.pose.position.y
        )

        t.twist.linear.x=dx*4

        t.twist.linear.y=dy*4

        t.twist.linear.z=0.0

        t.twist.angular.z=dx*2

        return t


    def left_cb(self,msg):

        t=self.pose_to_twist(
            msg,
            self.prev_left
        )

        self.pub_left.publish(t)

        self.prev_left=msg


    def right_cb(self,msg):

        t=self.pose_to_twist(
            msg,
            self.prev_right
        )

        self.pub_right.publish(t)

        self.prev_right=msg



def main():

    rclpy.init()

    node=ServoTeleop()

    rclpy.spin(node)

    rclpy.shutdown()


if __name__=="__main__":

    main()