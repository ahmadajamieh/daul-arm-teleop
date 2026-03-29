#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from rclpy.action import ActionClient
from moveit_msgs.action import MoveGroup
from moveit_msgs.msg import (MotionPlanRequest, Constraints,
                              PositionConstraint, OrientationConstraint,
                              BoundingVolume)
from shape_msgs.msg import SolidPrimitive
import time

class PoseGoalExecutor(Node):
    def __init__(self):
        super().__init__('pose_goal_executor')

        self.move_group_client = ActionClient(self, MoveGroup, '/move_action')
        self.move_group_client.wait_for_server()
        self.get_logger().info('Connected to MoveGroup action server')

        self.left_sub = self.create_subscription(
            PoseStamped, '/left_arm/target_pose', self.left_cb, 10)
        self.right_sub = self.create_subscription(
            PoseStamped, '/right_arm/target_pose', self.right_cb, 10)

        self.left_busy = False
        self.right_busy = False
        self.get_logger().info('Pose goal executor ready!')

    def make_goal(self, pose: PoseStamped, group: str):
        goal = MoveGroup.Goal()
        req = MotionPlanRequest()
        req.group_name = group
        req.num_planning_attempts = 3
        req.allowed_planning_time = 1.0
        req.max_velocity_scaling_factor = 0.3
        req.max_acceleration_scaling_factor = 0.3

        pos_constraint = PositionConstraint()
        pos_constraint.header = pose.header
        pos_constraint.link_name = f'{group.split("_")[0]}_tool0'
        pos_constraint.target_point_offset.x = 0.0
        pos_constraint.target_point_offset.y = 0.0
        pos_constraint.target_point_offset.z = 0.0

        sphere = SolidPrimitive()
        sphere.type = SolidPrimitive.SPHERE
        sphere.dimensions = [0.01]

        bv = BoundingVolume()
        bv.primitives = [sphere]
        bv.primitive_poses = [pose.pose]
        pos_constraint.constraint_region = bv
        pos_constraint.weight = 1.0

        ori_constraint = OrientationConstraint()
        ori_constraint.header = pose.header
        ori_constraint.link_name = f'{group.split("_")[0]}_tool0'
        ori_constraint.orientation = pose.pose.orientation
        ori_constraint.absolute_x_axis_tolerance = 0.4
        ori_constraint.absolute_y_axis_tolerance = 0.4
        ori_constraint.absolute_z_axis_tolerance = 0.4
        ori_constraint.weight = 0.5

        constraints = Constraints()
        constraints.position_constraints = [pos_constraint]
        constraints.orientation_constraints = [ori_constraint]
        req.goal_constraints = [constraints]
        goal.request = req
        return goal

    def left_cb(self, pose: PoseStamped):
        if self.left_busy:
            return
        self.left_busy = True
        goal = self.make_goal(pose, 'left_arm')
        future = self.move_group_client.send_goal_async(goal)
        future.add_done_callback(lambda f: self._done(f, 'left'))

    def right_cb(self, pose: PoseStamped):
        if self.right_busy:
            return
        self.right_busy = True
        goal = self.make_goal(pose, 'right_arm')
        future = self.move_group_client.send_goal_async(goal)
        future.add_done_callback(lambda f: self._done(f, 'right'))

    def _done(self, future, arm):
        if arm == 'left':
            self.left_busy = False
        else:
            self.right_busy = False

def main(args=None):
    rclpy.init(args=args)
    node = PoseGoalExecutor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
