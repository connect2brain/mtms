"""Run outside the checkout with only the ROS environment and wheel active."""

import sys
from pathlib import Path

import rclpy
from rclpy.type_support import check_for_type_support

from mtms_api import MTMSApi
from MTMSApi import MTMSApi as LegacyAPI
from MTMSApiNode import MTMSApiNode
from ExperimentHandler import ExperimentHandler
from mtms_device_interfaces.msg import SystemState

assert MTMSApi is LegacyAPI
assert Path(sys.modules["MTMSApi"].__file__).is_relative_to(sys.prefix)
for _, service in (*MTMSApiNode.ROS_SERVICES, *ExperimentHandler.ROS_SERVICES):
    check_for_type_support(service)

rclpy.init()
node = rclpy.create_node("mtms_install_check")
try:
    received = []
    node.create_subscription(SystemState, "/mtms/device/system_state", received.append, 1)
    if "--simulator" in sys.argv:
        for _ in range(30):
            rclpy.spin_once(node, timeout_sec=0.5)
            if received:
                break
        assert received, "No system state received from simulator"
finally:
    node.destroy_node()
    rclpy.shutdown()
