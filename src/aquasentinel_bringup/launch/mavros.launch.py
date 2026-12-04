from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import AnyLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
	fcu_url_arg = DeclareLaunchArgument(
		'fcu_url',
		default_value='udp://0.0.0.0:14551@',
		description='MAVLINK Link to ArduRover (BlueOS UDP client -> port 14551)')
	apm_launch = PathJoinSubstitution(
		[FindPackageShare('mavros'), 'launch', 'apm.launch'])
	mavros = IncludeLaunchDescription(
		AnyLaunchDescriptionSource(apm_launch),
		launch_arguments={'fcu_url': LaunchConfiguration('fcu_url')}.items())

	return LaunchDescription([fcu_url_arg,mavros])
