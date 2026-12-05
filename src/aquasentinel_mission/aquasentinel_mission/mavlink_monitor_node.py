import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from mavros_msgs.msg import State, RCOut
from sensor_msgs.msg import Imu
from geometry_msgs.msg import Vector3Stamped
from std_msgs.msg import Float32MultiArray

class MavLinkMonitor(Node):
	def __init__(self):
		super().__init__('mavlink_monitor')
		self.last_state = None
		self.last_time = None
		self.link_lost = None
		self.create_subscription(State, '/mavros/state', self.on_state, 10)
		self.create_timer(1,self.check_timeout)

		self.create_subscription(Imu,'/mavros/imu/data',self.on_imu,qos_profile_sensor_data)
		self.attitude_pub = self.create_publisher(Vector3Stamped,'/aquasentinel/attitude_deg',10)

		self.create_subscription(RCOut,'/mavros/rc/out',self.on_rc_out,qos_profile_sensor_data)
		self.thrust_pub = self.create_publisher(Float32MultiArray,'/aquasentinel/thrust_pct',10)



		self.get_logger().info('Monitoring Mavros...')

	def on_state(self,msg):
		self.last_time = self.get_clock().now()
		if self.last_state is None:
			self.get_logger().info(f'connected-{msg.connected} armed={msg.armed} mode={msg.mode}')
		else:
			if msg.connected != self.last_state.connected:
				self.get_logger().info(f'connected: {self.last_state.connected} -> {msg.connected}')
			if msg.armed != self.last_state.armed:
				self.get_logger().warn(f'armed : {self.last_state.armed} -> {msg.armed}')
			if msg.mode != self.last_state.mode:
				self.get_logger().info(f'mode: {self.last_state.mode} -> {msg.mode}')
		self.last_state = msg

	def check_timeout(self):
		if self.last_time is None:
			self.get_logger().warn('No /mavros/state received yet')
			return
		age = (self.get_clock().now() - self.last_time).nanoseconds / 1e9
		if age > 3.0:
			self.get_logger().warn(f'Link lost: no state for {age:.1f} s')
			self.link_lost = True
		elif self.link_lost:
			self.get_logger().info('Link restored')
			self.link_lost = False

	@staticmethod
	def quat_to_rpy_deg(x,y,z,w):
		roll = math.atan2(2.0*(w*x+y*y),1.0-2.0*(x*x+y*z))
		s = max(-1.0,min(1.0,2.0*(w*y-z*x)))
		pitch = math.asin(s)
		yaw = math.atan2(2.0*(w*z+x*y),1.0-2.0*(y*y+z*z))
		return math.degrees(roll),math.degrees(pitch),math.degrees(yaw)

	def on_imu(self,msg):
		q = msg.orientation
		roll,pitch,yaw = self.quat_to_rpy_deg(q.x,q.y,q.z,q.w)
		out = Vector3Stamped()
		out.header = msg.header
		out.vector.x = roll
		out.vector.y = pitch
		out.vector.z = yaw
		self.attitude_pub.publish(out)

	@staticmethod
	def pwn_to_pct(pwm):
		if pwm==0:
			return 0.0
		return (pwm-1500)/400.0*100.0

	def on_rc_out(self,msg):
		if len(msg.channels)<3:
			return
		left = self.pwn_to_pct(msg.channels[0])
		right = self.pwn_to_pct(msg.channels[2])
		out = Float32MultiArray()
		out.data = [float(left),float(right)]
		self.thrust_pub.publish(out)


def main():
	rclpy.init()
	node = MavLinkMonitor()
	try:
		rclpy.spin(node)
	except KeyboardInterrupt:
		pass
	finally:
		node.destroy_node()
		rclpy.try_shutdown()

if __name__ == '__main__':
	main()
