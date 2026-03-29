import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
import xacro
import yaml

def load_yaml(package_name, file_path):
    pkg = get_package_share_directory(package_name)
    absolute_file_path = os.path.join(pkg, file_path)
    with open(absolute_file_path, 'r') as f:
        return yaml.safe_load(f)

def generate_launch_description():
    pkg = get_package_share_directory('dual_arm_teleop')

    xacro_file = os.path.join(pkg, 'urdf', 'dual_arm.urdf.xacro')
    robot_description = {'robot_description': xacro.process_file(xacro_file).toxml()}

    srdf_file = os.path.join(pkg, 'config', 'dual_arm.srdf')
    with open(srdf_file, 'r') as f:
        robot_description_semantic = {'robot_description_semantic': f.read()}

    kinematics = {'robot_description_kinematics': load_yaml('dual_arm_teleop', 'config/kinematics.yaml')}
    ompl_planning = {'robot_description_planning': load_yaml('dual_arm_teleop', 'config/ompl_planning.yaml')}

    controllers = {
        'moveit_simple_controller_manager': load_yaml('dual_arm_teleop', 'config/moveit_controllers.yaml')['moveit_simple_controller_manager'],
        'moveit_controller_manager': 'moveit_simple_controller_manager/MoveItSimpleControllerManager',
        'execution_duration_monitoring': False,
        'allowed_execution_duration_scaling': 1.2,
        'trajectory_execution/allowed_start_tolerance': 0.0,
    }

    initial_positions = {
        'left_shoulder_pan_joint': 0.0,
        'left_shoulder_lift_joint': -1.57,
        'left_elbow_joint': 0.0,
        'left_wrist_1_joint': -1.57,
        'left_wrist_2_joint': 0.0,
        'left_wrist_3_joint': 0.0,
        'right_shoulder_pan_joint': 0.0,
        'right_shoulder_lift_joint': -1.57,
        'right_elbow_joint': 0.0,
        'right_wrist_1_joint': -1.57,
        'right_wrist_2_joint': 0.0,
        'right_wrist_3_joint': 0.0,
    }

    rviz_config = os.path.join(pkg, 'config', 'dual_arm.rviz')

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            output='screen',
            parameters=[robot_description]
        ),
        Node(
            package='moveit_ros_move_group',
            executable='move_group',
            output='screen',
            parameters=[
                robot_description,
                robot_description_semantic,
                kinematics,
                ompl_planning,
                controllers,
                {'use_sim_time': False},
                {'publish_robot_description_semantic': True},
                {'trajectory_execution.allowed_start_tolerance': 0.0},
            ],
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            output='screen',
            parameters=[{'zeros': initial_positions}]
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            output='screen',
            arguments=['-d', rviz_config] if os.path.exists(rviz_config) else [],
            parameters=[robot_description, robot_description_semantic, kinematics]
        ),
    ])
