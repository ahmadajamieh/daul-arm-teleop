# Dual Arm Teleop

A ROS2 Humble package for teleoperation of two UR5e arms with Robotiq 2F-85 grippers using MediaPipe hand tracking.

## System Architecture

- *URDF*: Two UR5e arms mounted on a shared world frame with Robotiq 2F-85 grippers
- *Motion Planning*: MoveIt2 with OMPL RRTConnect planner
- *Hand Tracking*: MediaPipe Hands → wrist pose → MoveIt2 pose goal
- *Visualization*: RViz2 with MoveIt2 MotionPlanning plugin

## Dependencies
bash
sudo apt install ros-humble-moveit ros-humble-ur-description ros-humble-robotiq-description
pip install mediapipe opencv-python


## Launch

Terminal 1 — MoveIt2:
bash
ros2 launch dual_arm_teleop moveit.launch.py


Terminal 2 — Fake controller:
bash
python3 scripts/fake_controller.py


Terminal 3 — Pose executor:
bash
python3 scripts/pose_goal_executor.py


Terminal 4 — Hand tracking teleop:
bash
python3 scripts/teleop_node.py


## Controls

- *Right hand* → controls left arm
- *Left hand* → controls right arm
- Hand position maps to robot end-effector position in 3D space

## Package Structure

dual_arm_teleop/
├── urdf/
│   └── dual_arm.urdf.xacro      # Robot description
├── config/
│   ├── dual_arm.srdf             # MoveIt2 semantic description
│   ├── kinematics.yaml           # KDL IK solver config
│   ├── ompl_planning.yaml        # OMPL planner config
│   └── moveit_controllers.yaml   # Controller config
├── launch/
│   └── moveit.launch.py          # Main launch file
└── scripts/
    ├── teleop_node.py            # MediaPipe hand tracking
    ├── pose_goal_executor.py     # MoveIt2 pose goal sender
    ├── fake_controller.py        # Simulated joint trajectory controller
    └── keyboard_teleop.py        # Keyboard fallback teleop
EOF


## References

- [Universal Robots ROS2 Description](https://github.com/UniversalRobots/Universal_Robots_ROS2_Description)
- [Robotiq ROS](https://github.com/ros-industrial/robotiq)
- [MoveIt2](https://github.com/ros-planning/moveit2)
- [OMPL](https://github.com/ompl/ompl)
- [MediaPipe](https://github.com/google/mediapipe)
- [ROS2 Humble](https://github.com/ros2/ros2)
- [UR ROS2 Driver](https://github.com/UniversalRobots/Universal_Robots_ROS2_Driver)
EOF
