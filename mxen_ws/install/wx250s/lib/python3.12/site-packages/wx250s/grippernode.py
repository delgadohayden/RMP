import rclpy
from rclpy.node import Node
from std_srvs.srv import SetBool
try:
    from xarmclient import XArm
except ModuleNotFoundError:
    from wx250s.xarmclient_mock import XArm

class GripperNode(Node):
    
    def __init__(self):
        super().__init__('gripper_node')
        self.xarm = XArm()
        self.srv = self.create_service(SetBool, 'grip', self.gripper_callback)
        self.get_logger().info('Gripper service ready on /homing')

    def gripper_callback(self, request, response):
        if request.data:
            # Close gripper
            self.get_logger().info('Gripping...')
            self.xarm.grip(1)
        else:
            self.get_logger().info('Opening...')
            self.xarm.grip(0)

        response.success = True
        response.message = f'Gripper {"closed" if request.data else "opened"} successfully'
        return response

def main(args=None):
    rclpy.init(args=args)
    node = GripperNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()