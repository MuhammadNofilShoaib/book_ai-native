# System Architecture

## ROS 2 System Architecture

### High-Level Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    ROS 2 Application Layer                           │
├─────────────────────────────────────────────────────────────────────────┤
│  Application Nodes (User-defined functionality)                       │
│  - Perception Nodes     - Planning Nodes     - Control Nodes         │
│  - Navigation Nodes     - Interface Nodes                            │
└─────────────────────────────────────────────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────────────┐
│                    ROS 2 Client Library Layer                          │
│  rclpy (Python) │ rclcpp (C++) │ rclc (C) │ Other language bindings │
└─────────────────────────────────────────────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────────────┐
│                    ROS 2 Middleware Layer                              │
│  rmw (ROS Middleware Interface) - Abstracts DDS implementation        │
│  DDS Implementation (Fast DDS, Cyclone DDS, RTI Connext, etc.)       │
└─────────────────────────────────────────────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────────────┐
│                    Operating System Layer                              │
│  Linux/Windows/macOS/Real-time OS │ Network Stack │ Process Manager   │
└─────────────────────────────────────────────────────────────────────────┘
```

### Detailed Component Architecture

#### 1. Application Layer
```
┌─────────────────────────────────────────────────────────────────────────┐
│                          Application Nodes                             │
├─────────────────────────────────────────────────────────────────────────┤
│  Perception Node         │  Planning Node         │  Control Node      │
│  • Camera Processing     │  • Path Planning       │  • Motor Control   │
│  • LIDAR Processing      │  • Trajectory Gen      │  • PID Control     │
│  • Sensor Fusion         │  • Collision Avoid     │  • Feedback Ctrl   │
└─────────────────────────────────────────────────────────────────────────┘
```

#### 2. Client Library Layer (rcl)
```
┌─────────────────────────────────────────────────────────────────────────┐
│                        ROS Client Libraries (rcl)                     │
├─────────────────────────────────────────────────────────────────────────┤
│  Node Interface    │  Topic Interface    │  Service Interface        │
│  • Node creation   │  • Publisher       │  • Client creation        │
│  • Parameter mgmt  │  • Subscriber      │  • Server creation        │
│  • Timer creation  │  • QoS policies    │  • Request/Response       │
└─────────────────────────────────────────────────────────────────────────┘
```

#### 3. Middleware Interface (rmw)
```
┌─────────────────────────────────────────────────────────────────────────┐
│                    ROS Middleware Interface (rmw)                     │
├─────────────────────────────────────────────────────────────────────────┤
│  Abstract DDS API     │  QoS Mapping        │  Type Support          │
│  • Abstract pub/sub  │  • Reliability      │  • Message types       │
│  • Service calls     │  • Durability       │  • Service types       │
│  • Action support    │  • History          │  • Action types        │
└─────────────────────────────────────────────────────────────────────────┘
```

### Communication Architecture

#### Topic-Based Communication
```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Topic Architecture                             │
├─────────────────────────────────────────────────────────────────────────┤
│  Publisher Node                    │  Subscriber Node                │
│  ┌─────────────────────────────┐   │   ┌─────────────────────────┐   │
│  │  Topic: /sensor_data        │   │   │  Topic: /sensor_data    │   │
│  │  Message: sensor_msgs/Image │   │   │  Message: sensor_msgs/Image│ │
│  │  QoS: Reliable, Keep-Last  │   │   │  QoS: Reliable, Keep-Last│ │
│  │  ┌─────────────────────┐   │   │   │  ┌─────────────────────┐ │   │
│  │  │  Publish()          │───┼───┼───┼──│  Callback()         │ │   │
│  │  └─────────────────────┘   │   │   │  └─────────────────────┘ │   │
│  └─────────────────────────────┘   │   └─────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
```

#### Service-Based Communication
```
┌─────────────────────────────────────────────────────────────────────────┐
│                       Service Architecture                            │
├─────────────────────────────────────────────────────────────────────────┤
│  Client Node                     │  Server Node                       │
│  ┌─────────────────────────────┐  │  ┌─────────────────────────────┐  │
│  │  Service: /compute_path    │  │  │  Service: /compute_path    │  │
│  │  Request: geometry_msgs/Pose│ │  │  Request: geometry_msgs/Pose│ │
│  │  Response: nav_msgs/Path   │  │  │  Response: nav_msgs/Path   │  │
│  │  ┌─────────────────────┐   │  │  │  ┌─────────────────────┐   │  │
│  │  │  async_send_request()│──┼──┼──┼──│  handle_request()   │   │  │
│  │  └─────────────────────┘   │  │  │  └─────────────────────┘   │  │
│  └─────────────────────────────┘  │  └─────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

### Node Lifecycle Architecture

#### Lifecycle States
```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Node Lifecycle States                          │
├─────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────┐ │
│  │ Unconfigured│───▶│  Inactive   │───▶│   Active    │───▶│Finalized│ │
│  │             │    │             │    │             │    │         │ │
│  └─────────────┘    └─────────────┘    └─────────────┘    └─────────┘ │
│       ▲                  │                    │                  ▲      │
│       └──────────────────┼────────────────────┼──────────────────┘      │
│                          ▼                    ▼                        │
│                    ┌─────────────┐    ┌─────────────┐                  │
│                    │   Error     │    │  Shutdown   │                  │
│                    │             │    │             │                  │
│                    └─────────────┘    └─────────────┘                  │
└─────────────────────────────────────────────────────────────────────────┘
```

### Parameter System Architecture

#### Parameter Management
```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Parameter System                              │
├─────────────────────────────────────────────────────────────────────────┤
│  Parameter Server (Parameter Service)                                │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │  • Get Parameters                                               │  │
│  │  • Set Parameters                                               │  │
│  │  • List Parameters                                              │  │
│  │  • Parameter Descriptors                                        │  │
│  └─────────────────────────────────────────────────────────────────┘  │
│                                │                                      │
│  ┌─────────────────────────────▼─────────────────────────────────────┐  │
│  │                        Parameter Clients                        │  │
│  │  Node 1           Node 2           Node 3           Node N      │  │
│  │  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐      │  │
│  │  │param_a  │    │param_b  │    │param_c  │    │param_n  │      │  │
│  │  │param_x  │    │param_y  │    │param_z  │    │param_m  │      │  │
│  │  └─────────┘    └─────────┘    └─────────┘    └─────────┘      │  │
│  └─────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

### TF2 (Transform) Architecture

#### Coordinate Frame Management
```
┌─────────────────────────────────────────────────────────────────────────┐
│                           TF2 System                                │
├─────────────────────────────────────────────────────────────────────────┤
│  Transform Tree                                                      │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │                    map                                          │  │
│  │                     │                                           │  │
│  │                 odom                                            │  │
│  │                   │                                             │  │
│  │               base_link                                         │  │
│  │              /    │    \                                       │  │
│  │             /     │     \                                      │  │
│  │      base_footprint │   camera_link                             │  │
│  │                    │      │                                     │  │
│  │                laser_link │                                     │  │
│  │                        camera_optical_frame                    │  │
│  └─────────────────────────────────────────────────────────────────┘  │
│                                │                                      │
│  ┌─────────────────────────────▼─────────────────────────────────────┐  │
│  │                        TF2 Publishers/Listeners                 │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │  │
│  │  │  Robot State    │  │  Sensor TF's    │  │  Dynamic TF's   │  │  │
│  │  │  Publisher      │  │  Publishers     │  │  Publishers     │  │  │
│  │  └─────────────────┘  └─────────────────┘  └─────────────────┘  │  │
│  └─────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

### Quality of Service (QoS) Architecture

#### QoS Policy Configuration
```
┌─────────────────────────────────────────────────────────────────────────┐
│                        QoS Policy Architecture                       │
├─────────────────────────────────────────────────────────────────────────┤
│  Publisher QoS Configuration                                         │
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │  Reliability: RELIABLE or BEST_EFFORT                          │  │
│  │  Durability: VOLATILE or TRANSIENT_LOCAL                       │  │
│  │  History: KEEP_LAST(n) or KEEP_ALL                             │  │
│  │  Deadline: time_t                                              │  │
│  │  Lifespan: time_t                                              │  │
│  │  Liveliness: AUTOMATIC or MANUAL_BY_TOPIC                      │  │
│  └─────────────────────────────────────────────────────────────────┘  │
│                                │                                      │
│  ┌─────────────────────────────▼─────────────────────────────────────┐  │
│  │                        Matching Subscribers                      │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │  │
│  │  │  Subscriber 1   │  │  Subscriber 2   │  │  Subscriber N   │  │  │
│  │  │  (QoS Profile)  │  │  (QoS Profile)  │  │  (QoS Profile)  │  │  │
│  │  └─────────────────┘  └─────────────────┘  └─────────────────┘  │  │
│  └─────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

### Action Architecture

#### Action Communication Pattern
```
┌─────────────────────────────────────────────────────────────────────────┐
│                           Action Architecture                         │
├─────────────────────────────────────────────────────────────────────────┤
│  Action Client                    │  Action Server                    │
│  ┌─────────────────────────────┐  │  ┌─────────────────────────────┐  │
│  │  Action: /move_to_pose     │  │  │  Action: /move_to_pose     │  │
│  │  Goal: geometry_msgs/Pose  │  │  │  Goal: geometry_msgs/Pose  │  │
│  │  Result: nav_msgs/Path     │  │  │  Result: nav_msgs/Path     │  │
│  │  Feedback: std_msgs/Float64│  │  │  Feedback: std_msgs/Float64│  │
│  │  ┌─────────────────────┐   │  │  │  ┌─────────────────────┐   │  │
│  │  │  send_goal()        │───┼──┼──┼──│  execute_callback() │   │  │
│  │  │  get_result()       │   │  │  │  │  goal_callback()   │   │  │
│  │  │  feedback_callback()│   │  │  │  │  cancel_callback() │   │  │
│  │  └─────────────────────┘   │  │  │  └─────────────────────┘   │  │
│  └─────────────────────────────┘  │  └─────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

### Real-time and Safety Architecture

#### Real-time Considerations
```
┌─────────────────────────────────────────────────────────────────────────┐
│                        Real-time Architecture                         │
├─────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────────────┐  │
│  │                    Real-time OS Layer                         │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │  │
│  │  │  SCHED_FIFO     │  │  Memory Lock  │  │  Timer Setup   │  │  │
│  │  │  Priority: 80   │  │  mlockall()   │  │  CLOCK_MONOTONIC│  │  │
│  │  └─────────────────┘  └─────────────────┘  └─────────────────┘  │  │
│  └─────────────────────────────────────────────────────────────────┘  │
│                                │                                      │
│  ┌─────────────────────────────▼─────────────────────────────────────┐  │
│  │                    ROS 2 Real-time Nodes                        │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  │  │
│  │  │  Control Node   │  │  Safety Node   │  │  Monitor Node   │  │  │
│  │  │  (High Priority)│  │  (Critical)    │  │  (Monitoring)   │  │  │
│  │  └─────────────────┘  └─────────────────┘  └─────────────────┘  │  │
│  └─────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────┘
```

This architecture provides a robust, distributed, and real-time capable framework for developing complex robotic systems with proper isolation of concerns and clear communication patterns between components.