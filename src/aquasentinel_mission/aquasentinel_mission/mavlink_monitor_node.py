import rclpy
from rclpy.node import Node
from mavros_msgs.msg import State

class MavLinkMonitor(Node):
	def __init__(self):
		super().__init__('mavlink_monitor')
		self.last_state = None
		self.last_time = None
		self.link_lost = None
		self.create_subscription(State, '/mavros/state', self.on_state, 10)
		self.create_timer(1,self.check_timeout)
		self.get_logger().info('Monitoring /mavros/state...')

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
