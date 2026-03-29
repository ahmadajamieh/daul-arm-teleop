#!/usr/bin/env python3
"""
Keyboard teleop — simulates hand tracking without camera
WASD = left arm X/Y
IJKL = right arm X/Y  
Q/E  = left arm Z up/down
U/O  = right arm Z up/down
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
import sys
import tty
import termios
import threading

class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('keyboard_teleop')
        self.left_pub  = self.create_publisher(PoseStamped, '/left_arm/target_pose', 10)
        self.right_pub = self.create_publisher(PoseStamped, '/right_arm/target_pose', 10)

        self.left_pos  = [0.5,  0.3, 0.5]
        self.right_pos = [0.5, -0.3, 0.5]
        self.step = 0.02

        self.timer = self.create_timer(0.1, self.publish_poses)
        self.get_logger().info('''
Keyboard Teleop Ready!
  LEFT ARM:  W/S=forward/back  A/D=left/right  Q/E=up/down
  RIGHT ARM: I/K=forward/back  J/L=left/right  U/O=up/down
  CTRL+C to quit
        ''')

        self.key_thread = threading.Thread(target=self.read_keys, daemon=True)
        self.key_thread.start()

    def get_key(self):
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            return sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)

    def read_keys(self):
        while True:
            k = self.get_key().lower()
            # Left arm
            if k == 'w': self.left_pos[0] += self.step
            elif k == 's': self.left_pos[0] -= self.step
            elif k == 'a': self.left_pos[1] += self.step
            elif k == 'd': self.left_pos[1] -= self.step
            elif k == 'q': self.left_pos[2] += self.step
            elif k == 'e': self.left_pos[2] -= self.step
            # Right arm
            elif k == 'i': self.right_pos[0] += self.step
            elif k == 'k': self.right_pos[0] -= self.step
            elif k == 'j': self.right_pos[1] += self.step
            elif k == 'l': self.right_pos[1] -= self.step
            elif k == 'u': self.right_pos[2] += self.step
            elif k == 'o': self.right_pos[2] -= self.step
            elif k == '\x03': break  # Ctrl+C

            # Clamp
            self.left_pos  = [max(0.2, min(0.8, v)) for v in self.left_pos]
            self.right_pos = [max(0.2, min(0.8, v)) for v in self.right_pos]

            print(f'LEFT: {[round(v,2) for v in self.left_pos]}  RIGHT: {[round(v,2) for v in self.right_pos]}', end='\r')

    def make_pose(self, pos, offset_y):
        pose = PoseStamped()
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.header.frame_id = 'world'
        pose.pose.position.x = float(pos[0])
        pose.pose.position.y = float(pos[1])
        pose.pose.position.z = float(pos[2])
        pose.pose.orientation.x = 0.0
        pose.pose.orientation.y = 1.0
        pose.pose.orientation.z = 0.0
        pose.pose.orientation.w = 0.0
        return pose

    def publish_poses(self):
        self.left_pub.publish(self.make_pose(self.left_pos, 0.3))
        self.right_pub.publish(self.make_pose(self.right_pos, -0.3))

def main(args=None):
    rclpy.init(args=args)
    node = KeyboardTeleop()
    rclpy.spin(node)

if __name__ == '__main__':
    main()
