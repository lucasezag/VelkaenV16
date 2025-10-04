#!/usr/bin/env python3
import rclpy, json, os
from rclpy.node import Node
from velkaen_msgs.msg import ExecutionFeedback

STATE_PATH = os.path.expanduser("~/.velkaen/bandit.json")

class RLBandit(Node):
    def __init__(self):
        super().__init__('rl_bandit')
        self.sub = self.create_subscription(ExecutionFeedback, 'execution_feedback', self.on_feedback, 10)
        self.scores = self.load()
        self.alpha = 0.15

    def load(self):
        try:
            os.makedirs(os.path.dirname(STATE_PATH), exist_ok=True)
            if os.path.exists(STATE_PATH):
                return json.load(open(STATE_PATH))
        except Exception:
            pass
        return {"maintenance":0.5,"safety":0.5,"explore":0.5,"social":0.5,"idle":0.5}

    def save(self):
        try:
            json.dump(self.scores, open(STATE_PATH,"w"), indent=2)
        except Exception as e:
            self.get_logger().warn(f"save bandit: {e}")

    def on_feedback(self, fb: ExecutionFeedback):
        # family is prefix in action_id "family:action:xxxx"
        try:
            fam = fb.action_id.split(':',1)[0]
            r = max(0.0, min(1.0, fb.reward))
            self.scores[fam] = (1-self.alpha)*self.scores.get(fam,0.5) + self.alpha*r
            self.save()
            self.get_logger().info(f"[Bandit] {fam} -> {self.scores[fam]:.2f}")
        except Exception as e:
            self.get_logger().warn(f"bandit parse: {e}")

def main():
    rclpy.init()
    node = RLBandit()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
