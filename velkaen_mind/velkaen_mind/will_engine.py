#!/usr/bin/env python3
import rclpy, uuid, numpy as np
from rclpy.node import Node
from builtin_interfaces.msg import Time
from velkaen_msgs.msg import State, ActionProposal
from velkaen_msgs.msg import ExecutionFeedback
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy

FAMILIES = {
    "maintenance": ["self_check", "cool_down", "seek_charge"],
    "safety": ["reduce_noise_exposure", "avoid_heat"],
    "explore": ["look_around", "patrol_loop"],
    "social": ["greet_nearby", "beep_pattern"],
    "idle": ["idle_standby"]
}

def clip01(x): return float(max(0.0, min(1.0, x)))

class WillEngine(Node):
    def __init__(self):
        super().__init__('will_engine')
        qos = QoSProfile(depth=20)
        qos.reliability = ReliabilityPolicy.RELIABLE
        qos.history = HistoryPolicy.KEEP_LAST

        self.sub_state = self.create_subscription(State, 'state', self.on_state, qos)
        self.sub_feedback = self.create_subscription(ExecutionFeedback, 'execution_feedback', self.on_feedback, qos)
        self.pub_proposal = self.create_publisher(ActionProposal, 'action_proposals', qos)

        # simple running average of rewards per family to bias motivations
        self.family_scores = {k: 0.5 for k in FAMILIES.keys()}
        self.alpha = 0.2

        self.latest_state = None
        self.get_logger().info("WillEngine up")

    def on_feedback(self, msg: ExecutionFeedback):
        # Update a small family bias from feedback reward
        for fam, actions in FAMILIES.items():
            if msg.action_id.startswith(fam):
                self.family_scores[fam] = (1 - self.alpha)*self.family_scores[fam] + self.alpha*clip01(msg.reward)
                self.get_logger().info(f"Family {fam} score -> {self.family_scores[fam]:.2f}")
                break

    def on_state(self, s: State):
        self.latest_state = s
        proposals = self.compute_proposals(s)
        # publish top-N proposals (e.g., 3)
        for p in proposals[:3]:
            self.pub_proposal.publish(p)

    def compute_proposals(self, s: State):
        # base drives from state
        maint = max(1.0 - float(s.battery_level if s.battery_level >= 0 else 1.0), 0.0)
        maint = max(maint, clip01((s.temp_device - 55.0)/20.0))   # high temp -> maintenance
        safety = clip01(s.env_noise*0.6 + max((s.temp_device-50)/25,0)*0.4)
        explore = clip01((s.curiosity + (1.0 - s.env_noise)) * 0.5)
        social  = clip01((s.valence + s.social_drive + 0.5* (1.0 - s.env_noise)) / 3.0)
        idle    = clip01((s.fatigue + (0.5 - s.arousal)) * 0.5)

        base = {
            "maintenance": maint,
            "safety": safety,
            "explore": explore,
            "social": social,
            "idle": idle
        }

        # bias by learned family scores (from RL bandit + executor feedback)
        for fam in base:
            base[fam] = clip01(0.7*base[fam] + 0.3*self.family_scores.get(fam, 0.5))

        # produce concrete actions with a touch of noise
        out = []
        now = self.get_clock().now().to_msg()
        for fam, actions in FAMILIES.items():
            for a in actions:
                p = ActionProposal()
                p.stamp = now
                p.id = f"{fam}:{a}:{uuid.uuid4().hex[:6]}"
                p.family = fam
                p.action = a
                mot = base[fam] + 0.05*np.random.randn()
                p.motivation = clip01(float(mot))
                p.rationale = f"{fam} drive={base[fam]:.2f} (bias {self.family_scores[fam]:.2f})"
                out.append(p)

        # sort by motivation desc
        out.sort(key=lambda x: x.motivation, reverse=True)
        return out

def main():
    rclpy.init()
    node = WillEngine()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
