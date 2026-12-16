🌐 语言: **中文** | [English](README.md)

# 基于 ROS2 的阿克曼小车自主导航系统

基于 ROS2 Humble 的阿克曼小车项目，包含底盘驱动、传感器接入、SLAM 建图、自动重定位、Nav2 导航、RTAB-Map 与 RViz 可视化。

硬件平台：RK3588/RK3588S 上位机 + STM32 C30D 阿克曼下位机、N10P 激光雷达、C70 USB 相机。

## 目录结构

```text
src/
├── auto_relocalization/   # 激光地图自动重定位
├── bodyreader/            # 人体骨架识别、姿态控制与跟随（需深度相机）
├── bringup/               # 底盘串口驱动、IMU、EKF 与传感器启动
├── depend/                # serial、ackermann_msgs 等基础依赖
├── description/           # 阿克曼小车 URDF、STL 网格
├── lidar/                 # N10P 激光雷达驱动
├── nav2_waypoint_cycle/   # 航点循环巡航
├── navigation2-humble/    # Navigation2 源码依赖
├── robot_eai/             # RK3588 视觉检测、语音与大模型推理
├── robot_keyboard/        # 键盘遥控
├── robot_msgs/            # 底盘自定义消息
├── robot_nav2/            # Nav2 导航、建图、地图与车型参数
├── robot_rtab/            # RTAB-Map 视觉/激光融合建图与导航
├── robot_rviz2/           # RViz2 启动与配置
├── ros2_astra_camera/     # 深度相机驱动（可选）
├── slam/                  # Cartographer、slam_toolbox 配置
└── usb_cam-ros2/          # USB 相机驱动（可选，或 apt 安装）
```

`depend/`、`navigation2-humble/`、`ros2_astra_camera/`、`usb_cam-ros2/` 属于第三方依赖或按需源码，可自行获取或通过 apt/rosdep 安装。

## 依赖

```bash
sudo apt install ros-humble-navigation2 ros-humble-nav2-bringup
sudo apt install ros-humble-slam-toolbox ros-humble-cartographer-ros
sudo apt install ros-humble-rtabmap-ros ros-humble-usb-cam
rosdep install --from-paths src --ignore-src -r -y
```

`robot_eai` 的第三方库与模型文件按 `src/robot_eai/3rdparty/readme.md` 和 `docs/` 获取，`model/` 等大文件不纳入仓库。

## 串口设备

```bash
sudo bash src/bringup/udev.sh
sudo udevadm control --reload-rules
sudo udevadm trigger
```

## 编译

```bash
colcon build --symlink-install
source install/setup.bash
```

只编译业务包：

```bash
colcon build --symlink-install --packages-select bringup robot_nav2 robot_rtab robot_rviz2 robot_keyboard robot_msgs auto_relocalization nav2_waypoint_cycle
```

`robot_eai` 按 `src/robot_eai/docs/` 或 `build-linux.sh` 单独编译。

## 运行

### 一键建图

```bash
ros2 launch robot_nav2 slam_launch.py
```

### 一键导航

```bash
ros2 launch robot_nav2 nav2.launch.py
```

以上 launch 已包含底盘、雷达、相机和对应算法节点，不需要再手动启动 `bringup`、`lidar`、`camera`。

### 保存地图

```bash
ros2 launch robot_nav2 save_map.launch.py
```

地图默认保存到：

```text
install/robot_nav2/share/robot_nav2/map/MAP.pgm
install/robot_nav2/share/robot_nav2/map/MAP.yaml
```

### 单独调试底盘与传感器

```bash
ros2 launch bringup bringup.launch.py
ros2 launch bringup lidar.launch.py
ros2 launch bringup camera.launch.py
```

### 键盘遥控

```bash
ros2 run robot_keyboard robot_keyboard
```

### 单独使用 SLAM

slam_toolbox：

```bash
ros2 launch slam_toolbox_config online_async_launch.py
```

Cartographer：

```bash
ros2 launch cartographer_config cartographer.launch.py
```

### 自动重定位

```bash
ros2 run auto_relocalization simple_relocalization
```

### RTAB-Map

视觉 + 激光建图：
```bash
ros2 launch robot_rtab slam_rtab.launch.py
```

定位与导航：
```bash
ros2 launch robot_rtab rtabmap_localization.launch.py
ros2 launch robot_rtab nav2_rtab.launch.py
```

纯视觉模式需要深度相机：
```bash
ros2 launch robot_rtab slam_rtab_pure3d.launch.py
ros2 launch robot_rtab nav2_rtab_pure3d.launch.py
```

### RViz2 可视化

```bash
ros2 launch robot_rviz2 rviz.launch.py
ros2 launch robot_rviz2 rtabmapviz.launch.py
```

### 人体骨架与跟随

需要 Astra/深度相机与 OpenNI 驱动：
```bash
ros2 launch bodyreader bodyinteraction.launch.py
ros2 launch bodyreader bodyfollow.launch.py
ros2 launch bodyreader final.launch.py
```

### 视觉、语音与大模型

参见 `src/robot_eai/docs/`。