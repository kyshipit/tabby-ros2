🌐 Language: **English** | [中文](README.zh.md)

# ROS2 Ackermann Robot Autonomous Navigation System

An Ackermann robot project based on ROS2 Humble, including chassis driver, sensor bringup, SLAM mapping, automatic relocalization, Nav2 navigation, RTAB-Map, and RViz visualization.

Hardware: RK3588/RK3588S host + STM32 C30D Ackermann controller, N10P LiDAR, C70 USB camera.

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

`depend/`, `navigation2-humble/`, `ros2_astra_camera/`, and `usb_cam-ros2/` are third-party dependencies or optional source packages; fetch them separately or install via apt/rosdep.

## Dependencies

bash

```
sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup
sudo apt install ros-humble-slam-toolbox ros-humble-cartographer-ros
sudo apt install ros-humble-rtabmap-ros ros-humble-usb-cam
rosdep install --from-paths src --ignore-src -r -y
```

Third-party libraries and model files for `robot_eai` are described in `src/robot_eai/3rdparty/readme.md` and `docs/`. Large files such as `model/` are not committed to the repository.

## Serial Devices

```
sudo bash src/bringup/udev.sh
sudo udevadm control --reload-rules
sudo udevadm trigger
```

## Build

```
colcon build --symlink-install
source install/setup.bash
```

Build only the application packages:

```
colcon build --symlink-install --packages-select bringup robot_nav2 robot_rtab robot_rviz2 robot_keyboard robot_msgs auto_relocalization nav2_waypoint_cycle
```

Build `robot_eai` separately according to `src/robot_eai/docs/` or `build-linux.sh`.

## Run

### One-Command Mapping

```
ros2 launch robot_nav2 slam_launch.py
```

### One-Command Navigation

```
ros2 launch robot_nav2 nav2.launch.py
```

These launch files already start the chassis, LiDAR, camera, and corresponding algorithm nodes. There is no need to start `bringup`, `lidar`, or `camera` manually beforehand.

### Save Map

```
ros2 launch robot_nav2 save_map.launch.py
```

The map is saved to:

```
install/robot_nav2/share/robot_nav2/map/MAP.pgm
install/robot_nav2/share/robot_nav2/map/MAP.yaml
```

### Standalone Chassis and Sensor Debug

```
ros2 launch bringup bringup.launch.py
ros2 launch bringup lidar.launch.py
ros2 launch bringup camera.launch.py
```

### Keyboard Teleoperation

```
ros2 run robot_keyboard robot_keyboard
```

### Standalone SLAM

slam_toolbox:

```
ros2 launch slam_toolbox_config online_async_launch.py
```

Cartographer:

```
ros2 launch cartographer_config cartographer.launch.py
```

### Automatic Relocalization

```
ros2 run auto_relocalization simple_relocalization
```

### RTAB-Map

Visual + LiDAR mapping:

```
ros2 launch robot_rtab slam_rtab.launch.py
```

Localization and navigation:

```
ros2 launch robot_rtab rtabmap_localization.launch.py
ros2 launch robot_rtab nav2_rtab.launch.py
```

Pure visual mode requires a depth camera:

```
ros2 launch robot_rtab slam_rtab_pure3d.launch.py
ros2 launch robot_rtab nav2_rtab_pure3d.launch.py
```



### RViz2 Visualization

```
ros2 launch robot_rviz2 rviz.launch.py
ros2 launch robot_rviz2 rtabmapviz.launch.py
```

### Human Skeleton and Following

Requires an Astra/depth camera and OpenNI driver:

```
ros2 launch bodyreader bodyinteraction.launch.py
ros2 launch bodyreader bodyfollow.launch.py
ros2 launch bodyreader final.launch.py
```



### Vision, Speech, and LLM

See `src/robot_eai/docs/`.


