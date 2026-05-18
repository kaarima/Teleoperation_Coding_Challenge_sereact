import cv2
import mediapipe as mp
import rclpy

from rclpy.node import Node

from geometry_msgs.msg import PoseStamped


class EETeleop(Node):

    def __init__(self):

        super().__init__(
            "ee_teleop"
        )

        self.left_pub = self.create_publisher(
            PoseStamped,
            "/left_target_pose",
            10
        )

        self.right_pub = self.create_publisher(
            PoseStamped,
            "/right_target_pose",
            10
        )

        self.cap = cv2.VideoCapture(
            0
        )

        self.mp_hands = (
            mp.solutions.hands
        )

        self.hands = self.mp_hands.Hands(
            max_num_hands=2
        )

        self.draw = (
            mp.solutions.drawing_utils
        )

        self.create_timer(
            0.03,
            self.tick
        )

    def publish_pose(
        self,
        pub,
        x,
        y
    ):

        msg = PoseStamped()

        msg.header.frame_id = (
            "world"
        )

        msg.pose.position.x = (
            0.4 +
            x * 0.3
        )

        msg.pose.position.y = (
            y * 0.3
        )

        msg.pose.position.z = (
            0.4
        )

        msg.pose.orientation.w = 1.0

        pub.publish(
            msg
        )

    def tick(self):

        ok, frame = (
            self.cap.read()
        )

        if not ok:
            return

        frame = cv2.flip(
            frame,
            1
        )

        rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        result = self.hands.process(
            rgb
        )

        if result.multi_hand_landmarks:

            for lm, handed in zip(
                result.multi_hand_landmarks,
                result.multi_handedness
            ):

                wrist = (
                    lm.landmark[0]
                )

                x = (
                    wrist.x - 0.5
                )

                y = (
                    0.5 - wrist.y
                )

                label = (
                    handed
                    .classification[0]
                    .label
                )

                if label == "Left":

                    self.publish_pose(
                        self.left_pub,
                        x,
                        y
                    )

                else:

                    self.publish_pose(
                        self.right_pub,
                        x,
                        y
                    )

                self.draw.draw_landmarks(
                    frame,
                    lm,
                    self.mp_hands.HAND_CONNECTIONS
                )

        cv2.imshow(
            "EE Teleop",
            frame
        )

        cv2.waitKey(
            1
        )


def main():

    rclpy.init()

    node = EETeleop()

    rclpy.spin(
        node
    )

    rclpy.shutdown()


if __name__ == "__main__":
    main()