import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import os
import time
import math
import pymycobot
from packaging import version
from rclpy.executors import ExternalShutdownException

# min low version require
MIN_REQUIRE_VERSION = '4.0.0'

current_verison = pymycobot.__version__
print('current pymycobot library version: {}'.format(current_verison))
if version.parse(current_verison) < version.parse(MIN_REQUIRE_VERSION):
    raise RuntimeError('The version of pymycobot library must be greater than {} or higher. The current version is {}. Please upgrade the library version.'.format(
        MIN_REQUIRE_VERSION, current_verison))
else:
    print('pymycobot library version meets the requirements!')
    from pymycobot import MyCobot280


class AngleController(Node):
    def __init__(self):
        super().__init__("angle_controller")

        self.declare_parameter('joint_angle_topic', 'joint_states')
        joint_angle_topic = self.get_parameter('joint_angle_topic').get_parameter_value().string_value


        self.subscription = self.create_subscription(
            JointState,
            joint_angle_topic,
            self.listener_callback,
            10
        )
        self.subscription

        self.declare_parameter('port', '/dev/ttyAMA0')
        self.declare_parameter('baud', 1000000)
        port = self.get_parameter('port').get_parameter_value().string_value
        baud = self.get_parameter('baud').get_parameter_value().integer_value
        self.get_logger().info("port:%s, baud:%d" % (port, baud))
        self.mc = MyCobot280(port, baud)
        time.sleep(0.05)
        self.mc.set_fresh_mode(1)
        time.sleep(0.05)

    def listener_callback(self, msg):

        data_list = []
        gripper_value = 0
        for i, value in enumerate(msg.position):
            if i < 6:
                radians_to_angles = round(math.degrees(value), 2)
                data_list.append(radians_to_angles)
            else:
                min_val = -0.74
                max_val = 0.15
                mapped_value = (value - min_val) / (max_val - min_val) * 100
                gripper_value = int(round(mapped_value, 2))

        # self.get_logger().info('data_list: {} gripper_value: {} '.format(data_list, gripper_value))
        self.mc.send_angles(data_list, 25, _async=True)
        self.mc.set_gripper_value(gripper_value, 80, gripper_type=1)


def main(args=None):
    rclpy.init(args=args)
    node = AngleController()

    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    


if __name__ == "__main__":
    main()
