import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    default_config = os.path.join(
        get_package_share_directory('robot_eai'), 'config', 'default.yaml')

    config_arg = DeclareLaunchArgument(
        'config', default_value=default_config,
        description='Path to robot_eai config yaml')

    robot_eai_node = Node(
        package='robot_eai',
        executable='robot_eai_app',
        name='robot_eai',
        output='screen',
        arguments=[LaunchConfiguration('config')],
    )

    return LaunchDescription([config_arg, robot_eai_node])
