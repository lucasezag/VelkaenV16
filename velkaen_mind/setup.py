from setuptools import setup
package_name = 'velkaen_mind'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/mind_bringup.launch.py']),
    ],
    install_requires=['setuptools','requests','numpy','faiss-cpu','scikit-learn'],
    zip_safe=True,
    maintainer='you',
    maintainer_email='you@example.com',
    description='Reasoning, will, memory, RL, LLM planner',
    license='MIT',
    entry_points={
        'console_scripts': [
            'will_engine = velkaen_mind.will_engine:main',
            'planner_llm = velkaen_mind.planner_llm:main',
            'executor = velkaen_mind.executor:main',
            'memory = velkaen_mind.memory:main',
            'rl_bandit = velkaen_mind.rl_bandit:main',
            'state_sim = velkaen_mind.state_sim:main',
        ],
    },
)
