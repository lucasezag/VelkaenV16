#!/usr/bin/env python3
import rclpy, random
from rclpy.node import Node
from velkaen_msgs.msg import State
from rclpy.qos import QoSProfile

class StateSim(Node):
    def __init__(self):
        super().__init__('state_sim')
        self.pub = self.create_publisher(State, 'state', QoSProfile(depth=10))
        self.timer = self.create_timer(1.0, self.tick)
        self.kcap = ["move","beep","greet","track","charge"]

    def tick(self):
        s = State()
        s.stamp = self.get_clock().now().to_msg()
        s.arousal = random.uniform(-1,1)
        s.valence = random.uniform(-1,1)
        s.fatigue = random.uniform(0,1)
        s.hunger = random.uniform(0,1)
        s.curiosity = random.uniform(0,1)
        s.social_drive = random.uniform(0,1)
        s.battery_level = random.uniform(0.2,1.0)
        s.temp_device = random.uniform(40,70)
        s.env_noise = random.uniform(0,1)
        s.env_light = random.uniform(0,1)
        s.known_capabilities = self.kcap
        self.pub.publish(s)

def main():
    rclpy.init()
    node = StateSim()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
