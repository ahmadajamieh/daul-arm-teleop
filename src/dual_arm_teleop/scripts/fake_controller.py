#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer
from control_msgs.action import FollowJointTrajectory
from sensor_msgs.msg import JointState
import time

class FakeController(Node):
    def __init__(self, name, joints):
        super().__init__(f'fake_{name}')
        self.joints = joints
        self.current_positions = {j: 0.0 for j in joints}
        self.current_positions['left_shoulder_lift_joint'] = -1.57
        self.current_positions['left_wrist_1_joint'] = -1.57
        self.current_positions['right_shoulder_lift_joint'] = -1.57
        self.current_positions['right_wrist_1_joint'] = -1.57

        self.pub = self.create_publisher(JointState, '/joint_states', 10)
        self._action_server = ActionServer(
            self,
            FollowJointTrajectory,
            f'/{name}/follow_joint_trajectory',
            self.execute_callback
        )
        self.get_logger().info(f'Fake controller ready for {name}')

    def execute_callback(self, goal_handle):
        traj = goal_handle.request.trajectory
        for point in traj.points:
            for i, name in enumerate(traj.joint_names):
                if name in self.current_positions:
                    self.current_positions[name] = point.positions[i]
            js = JointState()
            js.header.stamp = self.get_clock().now().to_msg()
            js.name = list(self.current_positions.keys())
            js.position = list(self.current_positions.values())
            self.pub.publish(js)
            time.sleep(0.05)
        goal_handle.succeed()
        return FollowJointTrajectory.Result()

def main():
    rclpy.init()
    left = FakeController('left_arm_controller', [
        'left_shoulder_pan_joint','left_shoulder_lift_joint',
        'left_elbow_joint','left_wrist_1_joint',
        'left_wrist_2_joint','left_wrist_3_joint'
    ])
    right = FakeController('right_arm_controller', [
        'right_shoulder_pan_joint','right_shoulder_lift_joint',
        'right_elbow_joint','right_wrist_1_joint',
        'right_wrist_2_joint','right_wrist_3_joint'
    ])
    executor = rclpy.executors.MultiThreadedExecutor()
    executor.add_node(left)
    executor.add_node(right)
    executor.spin()

if __name__ == '__main__':
    main()
