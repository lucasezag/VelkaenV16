from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='velkaen_mind', executable='memory', name='memory', output='screen'),
        Node(package='velkaen_mind', executable='rl_bandit', name='rl_bandit', output='screen'),
        Node(package='velkaen_mind', executable='will_engine', name='will_engine', output='screen'),
        Node(package='velkaen_mind', executable='planner_llm', name='planner_llm', output='screen'),
        Node(package='velkaen_mind', executable='executor', name='executor', output='screen'),
        # Optional state simulator for now:
        Node(package='velkaen_mind', executable='state_sim', name='state_sim', output='screen'),
    ])

