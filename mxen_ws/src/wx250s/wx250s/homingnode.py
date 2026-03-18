import rclpy
from rclpy.node import Node
from std_srvs.srv import Trigger
try:
    from xarmclient import XArm
except ModuleNotFoundError:
    from wx250s.xarmclient_mock import XArm

class HomingNode(Node):
    
    def __init__(self):
        super().__init__('homing_node')
        self.xarm = XArm()
        self.srv = self.create_service(Trigger, 'homing', self.homing_callback)
        self.get_logger().info('Homing service ready on /homing')

    def homing_callback(self, request, response):
        self.get_logger().info('Starting homing procedure')
        self.xarm.home()
        response.success = True
        response.message = 'Homing complete.'
        self.get_logger().info('Homing complete')
        return response

def main(args=None):
    rclpy.init(args=args)
    node = HomingNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()