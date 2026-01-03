# System Architecture

## Architecture Comparison: Digital AI vs. Embodied Intelligence

### Digital AI Architecture

In traditional digital AI systems, the architecture typically follows a pipeline model:

```
Input Data → Processing → Output/Decision → Storage
```

**Components:**
- **Input Layer**: Receives symbolic data (text, images, numerical data)
- **Processing Engine**: Applies AI algorithms to transform input
- **Output Layer**: Generates results in symbolic form
- **Storage**: Maintains data and models

**Characteristics:**
- Disconnected from physical environment
- No real-time constraints
- Deterministic behavior (in controlled environments)
- Fully observable state

### Embodied Intelligence Architecture

Embodied systems require a closed-loop architecture that integrates perception, cognition, and action:

```
Environment → Sensors → Perception → Cognition → Action → Actuators → Environment
     ↑                                              ↓
     └────────────────── Feedback Loop ──────────────┘
```

**Components:**

1. **Sensors**: Physical devices that perceive the environment
   - Cameras, LIDAR, IMU, force/torque sensors
   - Convert physical phenomena to digital signals
   - Subject to noise, latency, and physical constraints

2. **Perception System**: Interprets sensor data
   - Processes raw sensor readings into meaningful representations
   - Handles uncertainty and partial observability
   - Provides context for decision making

3. **Cognition System**: Makes decisions based on perception and goals
   - Integrates current perception with prior knowledge
   - Plans actions considering physical constraints
   - Handles real-time requirements

4. **Action System**: Generates commands for actuators
   - Translates high-level decisions into low-level commands
   - Considers actuator limitations and dynamics
   - Maintains safety constraints

5. **Actuators**: Physical devices that interact with environment
   - Motors, grippers, displays, speakers
   - Convert digital commands to physical actions
   - Subject to power, speed, and precision limitations

6. **Environment**: The physical world that the system interacts with
   - Dynamic and often unpredictable
   - Influences sensor readings through physical laws
   - Responds to system actions

### Key Architectural Differences

| Aspect | Digital AI | Embodied Intelligence |
|--------|------------|----------------------|
| **Loop Type** | Open-loop (batch) | Closed-loop (continuous) |
| **Timing** | No real-time constraints | Strict real-time requirements |
| **State** | Fully observable | Partially observable |
| **Uncertainty** | Modelled separately | Intrinsic to system |
| **Feedback** | Optional | Essential for function |
| **Constraints** | Computational | Physical + Computational |

### Middleware Considerations

For robotic implementations, the architecture often includes middleware like ROS 2:

```
Hardware Abstraction Layer
         ↓
ROS 2 Communication Layer
         ↓
Perception Nodes
         ↓
Planning Nodes
         ↓
Control Nodes
         ↓
Application Logic
```

This layered approach allows for modular development while maintaining the closed-loop architecture essential for embodied intelligence.

### Design Implications

The embodied architecture requires:
- **Real-time capabilities**: Systems must respond within physical constraints
- **Uncertainty handling**: Built into every component, not just error handling
- **Safety considerations**: Actions must be safe for both system and environment
- **Efficiency**: Energy and computational constraints are physical realities
- **Robustness**: Systems must handle unexpected environmental conditions

This architecture fundamentally differs from digital AI by requiring continuous interaction with the physical world, creating feedback loops that shape the system's behavior and intelligence.