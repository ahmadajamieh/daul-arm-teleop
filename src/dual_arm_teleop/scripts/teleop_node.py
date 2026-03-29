#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
import cv2
import mediapipe as mp
import numpy as np

class TeleopNode(Node):
    def __init__(self):
        super().__init__('teleop_node')
        self.left_pub  = self.create_publisher(PoseStamped, '/left_arm/target_pose', 10)
        self.right_pub = self.create_publisher(PoseStamped, '/right_arm/target_pose', 10)

        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        self.cap = cv2.VideoCapture(0, cv2.CAP_V4L2)
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M','J','P','G'))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        self.timer = self.create_timer(0.033, self.loop)
        self.get_logger().info('Teleop node started — show your hands!')

    def hand_to_pose(self, landmarks, arm_offset_y):
        wrist = landmarks.landmark[self.mp_hands.HandLandmark.WRIST]
        x = float(np.clip(0.4 + (0.5 - wrist.z) * 0.3, 0.2, 0.8))
        y = float(np.clip(arm_offset_y + (0.5 - wrist.x) * 0.3, -0.8, 0.8))
        z = float(np.clip(0.2 + (1.0 - wrist.y) * 0.5, 0.1, 0.9))

        pose = PoseStamped()
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.header.frame_id = 'world'
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z
        pose.pose.orientation.x = 0.0
        pose.pose.orientation.y = 1.0
        pose.pose.orientation.z = 0.0
        pose.pose.orientation.w = 0.0
        return pose

    def loop(self):
        ret, frame = self.cap.read()
        if not ret:
            return

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)

        if results.multi_hand_landmarks and results.multi_handedness:
            for landmarks, handedness in zip(
                results.multi_hand_landmarks,
                results.multi_handedness
            ):
                label = handedness.classification[0].label
                if label == 'Right':
                    pose = self.hand_to_pose(landmarks, 0.3)
                    self.left_pub.publish(pose)
                    self.get_logger().info(
                        f'LEFT ARM: x={pose.pose.position.x:.2f} y={pose.pose.position.y:.2f} z={pose.pose.position.z:.2f}',
                        throttle_duration_sec=0.5)
                else:
                    pose = self.hand_to_pose(landmarks, -0.3)
                    self.right_pub.publish(pose)
                    self.get_logger().info(
                        f'RIGHT ARM: x={pose.pose.position.x:.2f} y={pose.pose.position.y:.2f} z={pose.pose.position.z:.2f}',
                        throttle_duration_sec=0.5)

    def destroy_node(self):
        self.cap.release()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = TeleopNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
