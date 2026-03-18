import threading
import time

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
try:
    from xarmclient import XArm
except ModuleNotFoundError:
    from wx250s.xarmclient_mock import XArm

from wx250s_interface.action import JointPTP


JOINT_LIMITS = [
    (-180.0, 180.0),
    (-108.0, 114.0),
    (-123.0,  92.0),
    (-180.0, 180.0),
    (-100.0, 123.0),
    (-180.0, 180.0),
]

GOAL_THRESHOLD = 1.0 # Tolerance for robot joint reaching goal
STALL_THRESHOLD = 0.01 # Checks if robot joint has been moving since last stall check 
FEEDBACK_PERIOD = 0.1
STALL_CHECK_SKIP_CYCLES = 5


class JointPTPNode(Node):

    def __init__(self):
        super().__init__('joint_ptp_node')
        self.xarm = XArm()
        self.goal_handle = None
        self.goal_lock = threading.Lock()

        self.action_server = ActionServer(
            self,
            JointPTP,
            'set_joint_ptp',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            handle_accepted_callback=self.handle_accepted_callback,
            cancel_callback=self.cancel_callback,
            callback_group=ReentrantCallbackGroup(),
        )
        self.get_logger().info('Joint PTP action server ready on /set_joint_ptp')

    def destroy(self):
        self.action_server.destroy()
        super().destroy_node()

    def goal_callback(self, goal_request):
        for i, (angle, (lower, upper)) in enumerate(
                zip(goal_request.joint_goal, JOINT_LIMITS)):
            if not (lower <= angle <= upper):
                self.get_logger().warn(
                    f'Joint {i} goal {angle:.2f} deg is outside limits '
                    f'[{lower}, {upper}], goal REJECTED'
                )
                return GoalResponse.REJECT
        self.get_logger().info('Goal validated — ACCEPTED')
        return GoalResponse.ACCEPT

    def handle_accepted_callback(self, goal_handle):
        with self.goal_lock:
            if self.goal_handle is not None and self.goal_handle.is_active:
                self.get_logger().info('Aborting previous goal')
                self.goal_handle.abort()
            self.goal_handle = goal_handle
        goal_handle.execute()

    def cancel_callback(self, goal):
        self.get_logger().info('Cancel request received')
        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):
        joint_goal = list(goal_handle.request.joint_goal)
        self.get_logger().info(f'Executing goal: {[f"{a:.2f}" for a in joint_goal]}')

        self.xarm.set_joints(tuple(joint_goal))

        feedback_msg = JointPTP.Feedback()
        previous_angles = self.xarm.get_joints()
        cycle = 0

        while True:
            if not goal_handle.is_active:
                self.get_logger().info('Goal aborted')
                return JointPTP.Result()

            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info('Goal cancelled by client')
                return JointPTP.Result()

            current_angles = self.xarm.get_joints()

            feedback_msg.joint_present = current_angles
            goal_handle.publish_feedback(feedback_msg)

            # Check 1: goal reached
            goal_errors = [abs(g - c) for g, c in zip(joint_goal, current_angles)]
            if all(e < GOAL_THRESHOLD for e in goal_errors): # Checks if current joint is within 1 degree of target
                with self.goal_lock:
                    if not goal_handle.is_active:
                        return JointPTP.Result()
                goal_handle.succeed()
                result = JointPTP.Result()
                result.success = True
                self.get_logger().info('Goal reached')
                return result

            # Check 2: stall detection
            if cycle >= STALL_CHECK_SKIP_CYCLES:
                stall_errors = [abs(c - p) for c, p in zip(current_angles, previous_angles)]
                if all(e < STALL_THRESHOLD for e in stall_errors):
                    with self.goal_lock:
                        if not goal_handle.is_active:
                            return JointPTP.Result()
                    goal_handle.abort()
                    result = JointPTP.Result()
                    result.success = False
                    self.get_logger().warn('Stall detected')
                    return result

            previous_angles = current_angles
            cycle += 1
            time.sleep(FEEDBACK_PERIOD)


def main(args=None):
    try:
        with rclpy.init(args=args):
            node = JointPTPNode()
            executor = MultiThreadedExecutor()
            rclpy.spin(node, executor=executor)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()