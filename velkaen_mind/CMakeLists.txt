cmake_minimum_required(VERSION 3.8)
project(velkaen_mind)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)
find_package(rclpy REQUIRED)
find_package(velkaen_msgs REQUIRED)

ament_python_install_package(${PROJECT_NAME})

install(PROGRAMS
  velkaen_mind/will_engine.py
  velkaen_mind/planner_llm.py
  velkaen_mind/executor.py
  velkaen_mind/rl_bandit.py
  velkaen_mind/memory.py
  velkaen_mind/state_sim.py
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
