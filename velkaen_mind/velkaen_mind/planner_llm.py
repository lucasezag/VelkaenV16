#!/usr/bin/env python3
import os, json, requests, rclpy
from rclpy.node import Node
from velkaen_msgs.msg import ActionProposal, Plan
from rclpy.qos import QoSProfile, ReliabilityPolicy

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
MODEL = os.getenv("OLLAMA_MODEL", "tinyllama")

PROMPT_TEMPLATE = """You are the planning core of a small robot.
State summary: {state_summary}
Top action proposal: {action}
In 1-3 short steps, output a compact plan that could be executed, avoiding fancy wording.
Return JSON: {{"steps": ["step1","step2","step3 (optional)"]}}
"""

class PlannerLLM(Node):
    def __init__(self):
        super().__init__('planner_llm')
        qos = QoSProfile(depth=10)
        qos.reliability = ReliabilityPolicy.RELIABLE
        self.sub = self.create_subscription(ActionProposal, 'action_proposals', self.on_proposal, qos)
        self.pub = self.create_publisher(Plan, 'plan', qos)
        self.state_summary = "valence/arousal/curiosity/battery summarized by Will Engine (TODO hook full state)."

    def on_proposal(self, p: ActionProposal):
        # Only plan for the very top proposals (threshold)
        if p.motivation < 0.6: 
            return
        try:
            prompt = PROMPT_TEMPLATE.format(
                state_summary=self.state_summary,
                action=f"{p.family}:{p.action} (mot {p.motivation:.2f})"
            )
            r = requests.post(f"{OLLAMA_URL}/api/generate",
                              json={"model": MODEL, "prompt": prompt, "stream": False},
                              timeout=8)
            r.raise_for_status()
            txt = r.json().get("response","{}")
            # extract steps JSON if present
            steps = []
            try:
                data = json.loads(txt[txt.index('{'): txt.rindex('}')+1])
                steps = data.get("steps", [])
            except Exception:
                steps = ["Execute the action carefully.", "Report outcome."]

            plan = Plan()
            plan.stamp = self.get_clock().now().to_msg()
            plan.selected_action_id = p.id
            plan.natural_language_plan = f"Plan for {p.action}"
            plan.steps = steps[:3]
            self.pub.publish(plan)
        except Exception as e:
            self.get_logger().warn(f"LLM planner error: {e}")

def main():
    rclpy.init()
    node = PlannerLLM()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
