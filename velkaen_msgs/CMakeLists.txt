cmake_minimum_required(VERSION 3.8)
project(velkaen_msgs)

find_package(ament_cmake REQUIRED)
find_package(rosidl_default_generators REQUIRED)
find_package(std_msgs REQUIRED)
find_package(builtin_interfaces REQUIRED)

set(msg_files
  "msg/State.msg"
  "msg/ActionProposal.msg"
  "msg/Plan.msg"
  "msg/MemoryItem.msg"
  "msg/ExecutionFeedback.msg"
)

set(srv_files
  "srv/MemoryQuery.srv"
  "srv/MemoryWrite.srv"
)

rosidl_generate_interfaces(${PROJECT_NAME}
  ${msg_files}
  ${srv_files}
  DEPENDENCIES std_msgs builtin_interfaces
)

ament_export_dependencies(rosidl_default_runtime)
ament_package()
