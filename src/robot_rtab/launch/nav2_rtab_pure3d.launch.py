import os, yaml, tempfile
from pathlib import Path
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, GroupAction,
                            IncludeLaunchDescription, SetEnvironmentVariable)
from launch_ros.actions import PushRosNamespace
from launch_ros.actions import Node
from launch.conditions import IfCondition

from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

def load_yaml(file_path: Path) -> dict:
    with open(file_path, 'r') as f:
        return yaml.safe_load(f)

def generate_launch_description():
    # Get the launch directory
    bringup_dir = get_package_share_directory('nav2_bringup')
    launch_dir = os.path.join(bringup_dir, 'launch')
    use_sim_time = LaunchConfiguration('use_sim_time', default='false')
    
    robot_nav_dir = get_package_share_directory('robot_nav2')
    map_yaml_path = LaunchConfiguration(
        'map', default=os.path.join(robot_nav_dir, 'map', 'MAP.yaml'))
        
    rtabmap_nav_dir = get_package_share_directory('robot_rtab')
    rtabmap_param_dir = os.path.join(rtabmap_nav_dir,'params')

    robot_bringup_dir = get_package_share_directory('bringup')
    robot_nav2_dir =  get_package_share_directory('robot_nav2')

    cfg_params = load_yaml(os.path.join(robot_bringup_dir,'config','param.yaml'))
    car_mode = cfg_params['car_mode']
    print(f"car_mode:{car_mode}")

    nav2_param_path = os.path.join(robot_nav2_dir,'param',f'param_{car_mode}.yaml')
    nav_params = load_yaml(nav2_param_path)
    
    for k in ['amcl', 'amcl_map_client', 'amcl_rclcpp_node', 'map_server', 'map_saver']:
        nav_params.pop(k, None)

    filtered_param_path = os.path.join(rtabmap_nav_dir, 'params', 'rtab_nav2param_filtered.yaml')
    with open(filtered_param_path, 'w') as f:
        yaml.dump(nav_params, f, allow_unicode=True)

    robot_bringup = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(robot_bringup_dir, 'launch','bringup.launch.py')),
    )
    robot_camera = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(robot_bringup_dir, 'launch', 'robot_camera.launch.py')),
    )
    robot_localization = IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(rtabmap_nav_dir, 'launch', 'rtabmap_localization_pure3d.launch.py')),
    )    

    time_dec = DeclareLaunchArgument('use_sim_time', default_value=use_sim_time,
                              description='Use simulation (Gazebo) clock if true')
    map_dec = DeclareLaunchArgument('map', default_value=map_yaml_path,
                              description='Full path to map file to load')


    depth_to_laserscan = GroupAction([
        Node(
            name='depth2laser1',
            package='depthimage_to_laserscan',
            executable='depthimage_to_laserscan_node',
            parameters=[{'scan_time': 0.033,
                        'range_min': 0.45,      #距离小于该值的点不识别
                        'range_max': 10.0,          #距离大于该值的点不识别
                        'scan_height': 10,       #截取的第几行的点云，取值范围0-475，初步测试输出scan数据为scan_height附近点云的集合，0为最高高度
                        'output_frame': 'laser1'}],
            remappings=[('depth','/camera/depth/image_raw'),
                        ('depth_camera_info','/camera/depth/camera_info'),
                        ('scan','/scan')],
            output='screen'),
        Node(
            name='depth2laser2',
            package='depthimage_to_laserscan',
            executable='depthimage_to_laserscan_node',
            parameters=[{'scan_time': 0.033,
                        'range_min': 0.45,      #距离小于该值的点不识别
                        'range_max': 10.0,          #距离大于该值的点不识别
                        'scan_height': 250,       #截取的第几行的点云，取值范围0-475，初步测试输出scan数据为scan_height附近点云的集合，0为最高高度
                        'output_frame': 'laser2'}],
            remappings=[('depth','/camera/depth/image_raw'),
                        ('depth_camera_info','/camera/depth/camera_info'),
                        ('scan','/scan2')],
            output='screen'),
        Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_to_laser1',
        arguments=['0.34', '0.0', '0.5', '0.0', '0.0', '0.0', "base_footprint", "laser1"]),
        Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='base_to_laser2',
        arguments=['0.34', '0.0', '0.1', '0.0', '0.0','0.0', "base_footprint", "laser2"]),
    ])

    nav_bringup = IncludeLaunchDescription(
            PythonLaunchDescriptionSource([bringup_dir, '/launch', '/bringup_launch.py']),
            launch_arguments={      
                'map': map_yaml_path,
                'use_sim_time': use_sim_time,
                'params_file': filtered_param_path}.items(),
        ) 
    waypoint_cycle = Node(
            name='waypoint_cycle',
            package='nav2_waypoint_cycle',
            executable='nav2_waypoint_cycle',
        )
    # Create the launch description and populate
    ld = LaunchDescription()

    #robot sensors
    ld.add_action(robot_bringup)
    ld.add_action(depth_to_laserscan)
    ld.add_action(robot_camera)
    #robot_localization
    #ld.add_action(robot_localization)
    # Declare the launch options
    ld.add_action(time_dec)
    ld.add_action(map_dec)
    ld.add_action(waypoint_cycle)

    ld.add_action(nav_bringup)

    return ld