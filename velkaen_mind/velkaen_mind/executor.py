#!/usr/bin/env python3
import rclpy, time, random
from rclpy.node import Node
from velkaen_msgs.msg import Plan, ExecutionFeedback
from rclpy.qos import QoSProfile

class Executor(Node):
    def __init__(self):
        super().__init__('executor')
        qos = QoSProfile(depth=10)
        self.sub = self.create_subscription(Plan, 'plan', self.on_plan, qos)
        self.pub = self.create_publisher(ExecutionFeedback, 'execution_feedback', qos)

    def on_plan(self, plan: Plan):
        self.get_logger().info(f"EXECUTE -> {plan.selected_action_id} | steps={list(plan.steps)}")
        # TODO: translate to actions on Machine A (topic/service). For now simulate:
        time.sleep(0.5)
        success = random.random() > 0.2
        reward = 1.0 if success else 0.0
        fb = ExecutionFeedback()
        fb.stamp = self.get_clock().now().to_msg()
        fb.action_id = plan.selected_action_id
        fb.success = success
        fb.reward = reward
        fb.notes = "simulated"
        self.pub.publish(fb)

def main():
    rclpy.init()
    node = Executor()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
