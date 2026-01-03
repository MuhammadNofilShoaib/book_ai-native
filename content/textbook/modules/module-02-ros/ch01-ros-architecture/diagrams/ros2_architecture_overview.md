# Diagram: ROS 2 Architecture Overview

## Complete ROS 2 System Architecture

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                           ROS 2 System Architecture                                    │
├─────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │                                    Application Layer                                            │  │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  ┌─────────┐  │  │
│  │  │   Navigation    │  │  Perception     │  │  Manipulation   │  │   Control       │  │  UI/    │  │  │
│  │  │   Node          │  │  Node           │  │  Node           │  │   Node          │  │  Apps   │  │  │
│  │  │  • Path Planning│  │  • Object       │  │  • Grasp        │  │  • Motion       │  │         │  │  │
│  │  │  • Obstacle     │  │    Detection    │  │    Planning     │  │    Control      │  │         │  │  │
│  │  │    Avoidance    │  │  • SLAM         │  │  • Trajectory   │  │  • Velocity     │  │         │  │  │
│  │  └─────────────────┘  └─────────────────┘  │    Generation   │  │    Commands     │  │         │  │  │
│  │                                            │  • Pick/Place   │  │  • Feedback     │  │         │  │  │
│  │                                            └─────────────────┘  │    Control       │  │         │  │  │
│  │                                                                 │  • Safety         │  │         │  │  │
│  │                                                                 │    Systems       │  │         │  │  │
│  │                                                                 └─────────────────┘  │         │  │  │
│  │                                                                                    └─────────┘  │  │
│  └─────────────────────────────────────────────────────────────────────────────────────────────────┘  │
│                                                                                                       │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │                              ROS 2 Client Library Layer (rcl)                                 │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐  │  │
│  │  │   rclpy     │  │   rclcpp    │  │   rcl       │  │   rclc      │  │   rcljava   │  │  Others │  │  │
│  │  │  (Python)   │  │   (C++)     │  │   (C)       │  │   (C)       │  │   (Java)    │  │         │  │  │
│  │  │             │  │             │  │             │  │             │  │             │  │         │  │  │
│  │  │  • Nodes    │  │  • Nodes    │  │  • Nodes    │  │  • Nodes    │  │  • Nodes    │  │         │  │  │
│  │  │  • Topics   │  │  • Topics   │  │  • Topics   │  │  • Topics   │  │  • Topics   │  │         │  │  │
│  │  │  • Services │  │  • Services │  │  • Services │  │  • Services │  │  • Services │  │         │  │  │
│  │  │  • Actions  │  │  • Actions  │  │  • Actions  │  │  • Actions  │  │  • Actions  │  │         │  │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘  │  │
│  └─────────────────────────────────────────────────────────────────────────────────────────────────┘  │
│                                                                                                       │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │                        ROS Middleware Interface (rmw)                                          │  │
│  │  ┌─────────────────────────────────────────────────────────────────────────────────────────┐  │  │
│  │  │  Abstract DDS Interface - Provides common API across DDS implementations               │  │  │
│  │  │  • Publisher/Subscriber abstraction                                                   │  │  │
│  │  │  • Service/Client abstraction                                                         │  │  │
│  │  │  • Action server/client abstraction                                                   │  │  │
│  │  │  • Parameter service abstraction                                                      │  │  │
│  │  │  • QoS policy mapping                                                                 │  │  │
│  │  │  • Type support abstraction                                                           │  │  │
│  │  └─────────────────────────────────────────────────────────────────────────────────────────┘  │  │
│  └─────────────────────────────────────────────────────────────────────────────────────────────────┘  │
│                                                                                                       │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │                        DDS (Data Distribution Service) Implementations                        │  │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────┐  │  │
│  │  │  Fast DDS   │  │ Cyclone DDS │  │ RTI Connext │  │ OpenSplice  │  │ Eclipse     │  │  Custom │  │  │
│  │  │  (eProsima) │  │  (Eclipse)  │  │  DDS        │  │  DDS        │  │  Zenoh      │  │  DDS    │  │  │
│  │  │             │  │             │  │  (RTI)      │  │  (ADLINK)   │  │             │  │         │  │  │
│  │  │  • High      │  │  • Lightweight│ │  • Commercial│ │  • Enterprise│ │  • Web-based│ │         │  │  │
│  │  │    performance│ │    footprint│ │    grade    │ │    grade    │ │    support  │ │         │  │  │
│  │  │  • Real-time │  │  • Open      │ │  • Security │ │  • Industrial│ │  • Low-latency││         │  │  │
│  │  │    capable   │  │    source   │ │    features │ │    features │ │    networking│ │         │  │  │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘  └─────────┘  │  │
│  └─────────────────────────────────────────────────────────────────────────────────────────────────┘  │
│                                                                                                       │
│  ┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  │
│  │                           Operating System Layer                                               │  │
│  │  ┌─────────────────────────────────────────────────────────────────────────────────────────┐  │  │
│  │  │  Linux │ Windows │ macOS │ Real-time OS │ Container Environment │ Network Stack      │  │  │
│  │  │  • Process management                                                                  │  │  │
│  │  │  • Memory management                                                                 │  │  │
│  │  │  • Thread scheduling                                                                 │  │  │
│  │  │  • Network protocols                                                                 │  │  │
│  │  │  • File systems                                                                      │  │  │
│  │  │  • Device drivers                                                                    │  │  │
│  │  └─────────────────────────────────────────────────────────────────────────────────────────┘  │  │
│  └─────────────────────────────────────────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Communication Architecture Patterns

### 1. Topic-Based Communication (Publish/Subscribe)
```
┌─────────────────┐                ┌─────────────────┐
│   Publisher     │                │   Subscriber    │
│   Node          │    Topic       │   Node          │
│                 │◄───────────────┤                 │
│  ┌───────────┐  │  /sensor_data  │  ┌───────────┐  │
│  │ Publisher │──┼────────────────┼──│Subscriber │  │
│  │(sensor)   │  │                │  │(processing)│  │
│  └───────────┘  │                │  └───────────┘  │
│                 │                │                 │
│  Message:       │                │  Message:       │
│  sensor_msgs/   │                │  sensor_msgs/   │
│  LaserScan      │                │  LaserScan      │
└─────────────────┘                └─────────────────┘
```

### 2. Service-Based Communication (Request/Response)
```
┌─────────────────┐                ┌─────────────────┐
│   Client        │                │   Server        │
│   Node          │    Service     │   Node          │
│                 │    /compute    │                 │
│  ┌───────────┐  │    _path       │  ┌───────────┐  │
│  │Client     │──┼────────────────┼──│Service   │  │
│  │(request)  │  │                │  │(compute) │  │
│  └───────────┘  │                │  └───────────┘  │
│       │         │                │       │         │
│       ▼         │                │       ▲         │
│  Request:       │                │  Response:      │
│  geometry_msgs/ │                │  nav_msgs/      │
│  Pose           │                │  Path           │
└─────────────────┘                └─────────────────┘
```

### 3. Action-Based Communication (Goal/Result/Feedback)
```
┌─────────────────┐                ┌─────────────────┐
│   Action Client │                │   Action Server │
│   Node          │    Action      │   Node          │
│                 │    /move_to    │                 │
│  ┌───────────┐  │    _pose       │  ┌───────────┐  │
│  │Action     │──┼────────────────┼──│Action    │  │
│  │(send goal)│  │                │  │(execute) │  │
│  └───────────┘  │                │  └───────────┘  │
│       │         │                │       │         │
│       ├─────────┼────────────────┼───────┤         │
│       │ Goal    │                │       │         │
│       │         │                │       │         │
│       │         │                │       ├─────────┤
│       │         │                │       │ Result  │
│       │         │                │       │         │
│       │         │                │       │         │
│       │         │                │       └─────────┤
│       │         │                │         Feedback│
│       │         │                │                 │
└─────────────────┘                └─────────────────┘
```

## Quality of Service (QoS) Profile Combinations

### 1. Reliable Communication Profile
```
Reliability: RELIABLE
Durability: TRANSIENT_LOCAL
History: KEEP_ALL
Depth: N/A (all samples kept)
Use Case: Configuration data, maps, parameters
```

### 2. Real-time Sensor Profile
```
Reliability: BEST_EFFORT
Durability: VOLATILE
History: KEEP_LAST
Depth: 1 (only latest)
Use Case: High-frequency sensor data
```

### 3. Safety-Critical Profile
```
Reliability: RELIABLE
Durability: VOLATILE
History: KEEP_LAST
Depth: 10 (recent samples)
Use Case: Safety monitoring, control commands
```

## Parameter System Architecture

```
Parameter Server (Built into ROS 2)
├── Node 1 Parameters
│   ├── max_velocity: 0.5
│   ├── safety_distance: 0.3
│   └── robot_radius: 0.4
├── Node 2 Parameters
│   ├── camera_gain: 1.2
│   ├── exposure_time: 0.01
│   └── resolution: [640, 480]
└── Node 3 Parameters
    ├── kp: 1.0
    ├── ki: 0.1
    └── kd: 0.05

Parameter Client APIs
├── Declare Parameter
├── Get Parameter
├── Set Parameter
├── List Parameters
└── Parameter Callbacks
```

## Transform (TF2) System Architecture

```
Transform Tree:
┌─────────────┐
│    map      │
│             │
│    │        │
│    ▼        │
│   odom      │
│             │
│    │        │
│    ▼        │
│ base_link   │
│             │
│   / │ \     │
│  /  │  \    │
│ ▼   ▼   ▼   │
│laser│camera│imu│
│frame│frame│frame│
└─────────────────┘

TF2 Components:
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│ Transform       │    │ Transform       │    │ Transform       │
│ Broadcaster     │    │ Listener        │    │ Buffer          │
│ (Publishes      │    │ (Subscribes     │    │ (Stores         │
│ transforms)     │    │ to transforms)  │    │ transforms)     │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

This diagram illustrates the complete ROS 2 architecture from application nodes down to the underlying operating system, highlighting the key components and communication patterns that make up the ROS 2 ecosystem.