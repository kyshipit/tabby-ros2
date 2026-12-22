🌐 Language: **English** | [中文](README.zh.md)

# ROS2 Ackermann Robot Autonomous Navigation System

An Ackermann robot project based on ROS2 Humble, including chassis driver, sensor bringup, SLAM mapping, Nav2 navigation, and RViz visualization.

Hardware: RK3588/RK3588S host + STM32 C30D Ackermann controller, N10P LiDAR, C70 USB camera.

## Dependencies

```bash
sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup
sudo apt install ros-humble-slam-toolbox ros-humble-cartographer-ros
sudo apt install ros-humble-slam-gmapping ros-humble-robot-localization
sudo apt install ros-humble-usb-cam ros-humble-rtabmap-ros
rosdep install --from-paths src --ignore-src -r -y
```

## Serial Devices

```bash
sudo bash src/bringup/udev.sh
sudo udevadm control --reload-rules
sudo udevadm trigger
```

## Build

```bash
colcon build --symlink-install
source install/setup.bash
```

Build only the application packages:

```bash
colcon build --symlink-install --packages-select \
  bringup description robot_nav2 robot_rtab robot_rviz2 \
  robot_keyboard robot_msgs auto_relocalization nav2_waypoint_cycle \
  slam_toolbox_config cartographer_config
```

## Run

### Standalone Chassis and Sensor Debug

```bash
ros2 launch bringup bringup.launch.py
ros2 launch bringup lidar.launch.py
ros2 launch bringup camera.launch.py
```

### Keyboard Teleoperation

```bash
ros2 run robot_keyboard robot_keyboard
```

### Mapping

Each of the mapping launch files below already starts the chassis and LiDAR:

gmapping:
```bash
ros2 launch slam_gmapping slam_gmapping.launch.py
```

slam_toolbox:
```bash
ros2 launch slam_toolbox_config online_async_launch.py
```

Cartographer:
```bash
ros2 launch cartographer_config cartographer.launch.py
```

### Save Map

```bash
ros2 launch robot_nav2 save_map.launch.py
```

The map is saved by default to:
```text
install/robot_nav2/share/robot_nav2/map/MAP.pgm
install/robot_nav2/share/robot_nav2/map/MAP.yaml
```


### Navigation

Complete mapping and save the map before navigating:

```bash
ros2 launch robot_nav2 nav2.launch.py
ros2 launch robot_rviz2 rviz.launch.py
```

`nav2.launch.py` already includes the chassis, LiDAR, and Nav2 nodes, so there is no need to start `bringup` or `lidar` manually.

![Nav2 Navigation](docs/nav2_navigation.png)


## Directory Structure

```text
src/
├── auto_relocalization/   # LiDAR map-based automatic relocalization
├── bodyreader/            # Human skeleton recognition, posture control and following (depth camera required)
├── bringup/               # Chassis serial driver, IMU, EKF and sensor bringup
├── depend/                # Basic dependencies such as serial and ackermann_msgs
├── description/           # Ackermann robot URDF and STL meshes
├── lidar/                 # N10P LiDAR driver
├── nav2_waypoint_cycle/   # Waypoint cycle navigation
├── navigation2-humble/    # Navigation2 source dependency
├── robot_eai/             # RK3588 vision detection, speech and LLM inference
├── robot_keyboard/        # Keyboard teleoperation
├── robot_msgs/            # Custom chassis messages
├── robot_nav2/            # Nav2 navigation, mapping, maps and robot parameters
├── robot_rtab/            # RTAB-Map visual/LiDAR fusion mapping and navigation
├── robot_rviz2/           # RViz2 launch and config
├── ros2_astra_camera/     # Depth camera driver (optional)
├── slam/                  # Cartographer and slam_toolbox configs
└── usb_cam-ros2/          # USB camera driver (optional, or apt install)
```

Third-party libraries and model files for `robot_eai` are described in `src/robot_eai/3rdparty/readme.md`. Large files such as `model/` are not committed to the repository.

`depend/`, `navigation2-humble/`, `ros2_astra_camera/`, and `usb_cam-ros2/` are third-party dependencies or optional source packages; fetch them separately or install via apt/rosdep.
