# Conceptual Overview

## Understanding ROS 2 Communication Patterns

### Introduction to ROS 2 Communication Architecture

ROS 2 implements a distributed computing architecture based on the Data Distribution Service (DDS) middleware, which provides three primary communication patterns: topics (publish/subscribe), services (request/response), and actions (goal-oriented with feedback). These patterns enable flexible, decoupled communication between nodes in a robotic system.

### Nodes: The Foundation of ROS 2

A **node** is the fundamental computational unit in ROS 2. Each node performs specific functions and communicates with other nodes through the various communication patterns. Nodes are designed to be modular and reusable, allowing complex systems to be built by combining simple components.

Key characteristics of nodes:
- Encapsulate specific functionality
- Communicate with other nodes through topics, services, or actions
- Can be written in different programming languages
- Can run on different machines in a network
- Have their own parameter namespace and lifecycle

### The Three Communication Patterns

#### 1. Topics (Publish/Subscribe)
Topics implement an asynchronous, many-to-many communication pattern where publishers send messages to topics and subscribers receive messages from topics. This pattern is ideal for streaming data like sensor readings or state updates.

**Characteristics:**
- Asynchronous communication
- Many-to-many: multiple publishers and/or subscribers can connect to the same topic
- Data-centric: communication is based on topic names and message types
- Quality of Service (QoS) configurable for different reliability needs

**Use Cases:**
- Sensor data streaming (LIDAR scans, camera images, IMU data)
- State publishing (odometry, joint states, robot status)
- Event broadcasting (button presses, sensor triggers)

#### 2. Services (Request/Response)
Services implement synchronous, one-to-one communication where a client sends a request to a service and receives a response. This pattern is ideal for discrete operations that have a clear input and output.

**Characteristics:**
- Synchronous communication: the client waits for a response
- One-to-one: typically one server for each service
- Request/response pattern: client sends request, server responds
- Blocking calls: the client is blocked until response is received

**Use Cases:**
- Configuration changes (setting parameters, calibration)
- Computations (path planning, image processing)
- State queries (current position, system status)

#### 3. Actions (Goal/Result/Feedback)
Actions implement asynchronous, goal-oriented communication with feedback. They are ideal for long-running tasks that provide ongoing status updates and can be preempted or canceled.

**Characteristics:**
- Asynchronous communication
- Goal-oriented: clients send goals to servers
- Feedback: servers provide ongoing feedback during execution
- Result: servers return final result when complete
- Cancellation: goals can be canceled before completion
- Preemption: new goals can preempt current goals

**Use Cases:**
- Navigation tasks (moving to a location)
- Manipulation tasks (picking up an object)
- Calibration procedures (sensor calibration)
- Long-running computations (mapping, SLAM)

### Quality of Service (QoS) Policies

ROS 2 provides Quality of Service (QoS) policies that allow fine-tuning of communication behavior to match application requirements:

#### Reliability Policy
- **Reliable**: All messages are guaranteed to be delivered (may retry if lost)
- **Best Effort**: Messages may be lost, but no retries are attempted

#### Durability Policy
- **Transient Local**: Late-joining subscribers receive historical data
- **Volatile**: Only future messages are sent to late-joining subscribers

#### History Policy
- **Keep Last**: Only the most recent messages are kept
- **Keep All**: All messages are kept (limited by memory)

#### Other QoS Settings
- **Depth**: Maximum number of messages to queue
- **Deadline**: Maximum time between consecutive messages
- **Lifespan**: Maximum lifetime of a message
- **Liveliness**: How to detect if a publisher is still active

### Communication Pattern Selection Guidelines

Choosing the right communication pattern is crucial for system performance and reliability:

| Use Case | Recommended Pattern | Reason |
|----------|-------------------|---------|
| Sensor data streaming | Topic | Continuous, high-frequency data |
| Configuration changes | Service | Discrete operation with clear response |
| Navigation tasks | Action | Long-running with feedback and cancellation |
| System monitoring | Topic | Continuous status updates |
| Complex computation | Service | Request/response with clear result |
| Manipulation tasks | Action | Long-running with progress feedback |

### Node-to-Node Communication Flow

```
┌─────────────────┐                    ┌─────────────────┐
│   Publisher     │                    │   Subscriber    │
│   Node          │                    │   Node          │
│  ┌───────────┐  │    Topic Message   │  ┌───────────┐  │
│  │ Publisher │──┼────────────────────┼──│Subscriber │  │
│  │Interface  │  │    /sensor_data    │  │Interface  │  │
│  └───────────┘  │                    │  └───────────┘  │
│                 │                    │                 │
│  ┌───────────┐  │                    │  ┌───────────┐  │
│  │Message    │  │                    │  │Message    │  │
│  │Generation │  │                    │  │Processing │  │
│  └───────────┘  │                    │  └───────────┘  │
└─────────────────┘                    └─────────────────┘
```

### Service Communication Flow

```
┌─────────────────┐                    ┌─────────────────┐
│   Client        │                    │   Server        │
│   Node          │                    │   Node          │
│  ┌───────────┐  │    Request/        │  ┌───────────┐  │
│  │Service    │──┼────Response────────┼──│Service    │  │
│  │Client     │  │    /compute_path   │  │Server     │  │
│  └───────────┘  │                    │  └───────────┘  │
│                 │                    │                 │
│  ┌───────────┐  │                    │  ┌───────────┐  │
│  │Request    │  │                    │  │Process     │  │
│  │Sending    │  │                    │  │Request     │  │
│  └───────────┘  │                    │  └───────────┘  │
└─────────────────┘                    └─────────────────┘
```

### Action Communication Flow

```
┌─────────────────┐                    ┌─────────────────┐
│   Action Client │                    │   Action Server │
│   Node          │                    │   Node          │
│  ┌───────────┐  │    Goal/           │  ┌───────────┐  │
│  │Action     │──┼────Feedback/       ├──│Action     │  │
│  │Client     │  │    Result          │  │Server     │  │
│  └───────────┘  │    /move_to_pose   │  └───────────┘  │
│                 │                    │                 │
│  ┌───────────┐  │                    │  ┌───────────┐  │
│  │Send Goal  │  │                    │  │Execute     │  │
│  │& Monitor  │  │                    │  │Goal        │  │
│  └───────────┘  │                    │  └───────────┘  │
└─────────────────┘                    └─────────────────┘
```

### Integration with DDS Middleware

ROS 2's communication patterns are built on top of DDS (Data Distribution Service), which provides:

- **Decentralized communication**: No central master required
- **Discovery**: Automatic node discovery and connection
- **Transport abstraction**: Works over various network protocols
- **Platform independence**: Language and OS agnostic
- **Quality of Service**: Configurable communication behavior

This architecture enables ROS 2 to support distributed robotic systems with robust, configurable communication patterns that can be tailored to specific application requirements.