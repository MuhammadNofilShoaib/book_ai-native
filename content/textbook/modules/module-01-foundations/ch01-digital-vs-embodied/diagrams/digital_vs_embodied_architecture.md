# Diagram: Digital AI vs. Embodied Intelligence Architecture

## Digital AI Architecture

```
┌─────────────────┐
│   Input Data    │
│   (Symbolic)    │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│  Processing     │
│  (Offline/      │
│   Batch)        │
└─────────┬───────┘
          │
          ▼
┌─────────────────┐
│   Output/       │
│   Decision      │
└─────────────────┘
```

**Characteristics:**
- Disconnected from physical environment
- No real-time constraints
- Deterministic behavior (in controlled environments)
- Fully observable state

## Embodied Intelligence Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Environment                          │
│                                                         │
│  ┌─────────────┐      Physical World      ┌─────────┐  │
│  │   Robot     │ ◄────────────────────────►│ Objects │  │
│  │             │                           │         │  │
│  └─────────────┘                           └─────────┘  │
└──────────┬──────────────────────────────────────────────┘
           │
    ┌─────────────┐
    │  Sensors    │ (Cameras, LIDAR, IMU, etc.)
    └──────┬──────┘
           │
    ┌─────────────┐
    │  Perception │ (Interpret sensor data)
    └──────┬──────┘
           │
    ┌─────────────┐
    │  Cognition  │ (Decision making)
    └──────┬──────┘
           │
    ┌─────────────┐
    │   Action    │ (Generate commands)
    └──────┬──────┘
           │
    ┌─────────────┐
    │  Actuators  │ (Motors, grippers, etc.)
    └─────────────┘
```

**Characteristics:**
- Continuous interaction with environment
- Real-time constraints
- Partial observability
- Feedback loops between action and perception

## Key Differences

| Aspect | Digital AI | Embodied Intelligence |
|--------|------------|----------------------|
| **Loop Type** | Open-loop (batch) | Closed-loop (continuous) |
| **Timing** | No real-time constraints | Strict real-time requirements |
| **State** | Fully observable | Partially observable |
| **Uncertainty** | Modeled separately | Intrinsic to system |
| **Feedback** | Optional | Essential for function |

## Middleware Architecture (ROS 2)

For robotic implementations, the architecture often includes middleware:

```
┌─────────────────────────────────────────────────────────┐
│                   Hardware Layer                        │
│  Sensors ────► Robot ────► Actuators                   │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                 ROS 2 Communication Layer               │
│  Topics, Services, Actions, Parameters, TF2           │
└─────────────────────┬───────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────┐
│                    Nodes Layer                          │
│  Perception │ Planning │ Control │ Applications       │
└─────────────────────────────────────────────────────────┘
```

This architecture enables modular development while maintaining the closed-loop interaction essential for embodied intelligence.