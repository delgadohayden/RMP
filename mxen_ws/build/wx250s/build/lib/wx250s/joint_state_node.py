import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
try:
    from xarmclient import XArm
except ModuleNotFoundError:
    from wx250s.xarmclient_mock import XArm


JOINT_NAMES = [
    'waist',
    'shoulder',
    'elbow',
    'forearm_roll',
    'wrist_angle',
    'wrist_rotate',
]


class JointStateNode(Node):

    def __init__(self):
        super().__init__('joint_state_node')
        self.xarm = XArm()
        self.publisher = self.create_publisher(JointState, 'joint_state', 10)
        self.timer = self.create_timer(0.2, self.timer_callback) # 1/5Hz = 0.2 seconds
        self.get_logger().info('Joint state publisher started at 5 Hz on /joint_state')

    def timer_callback(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = JOINT_NAMES

        msg.position = self.xarm.get_joints()

        self.publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = JointStateNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()