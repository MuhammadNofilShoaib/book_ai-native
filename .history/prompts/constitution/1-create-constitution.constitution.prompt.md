---
id: 1
title: Create Constitution
stage: constitution
date: 2026-01-02
surface: agent
model: Claude Sonnet 4.5
feature: none
branch: master
user: user
command: /sp.constitution
labels:
  - constitution
  - ai-textbook
  - physical-ai
  - humanoid-robotics
files:
  - .specify/memory/constitution.md
tests: []
spec: null
ticket: null
adr: null
pr: null
---

# Prompt History Record

## Prompt Text

```
Project: AI-Native Textbook — Physical AI & Humanoid Robotics

Mission:
Create a unified, AI-native technical textbook that teaches Physical AI and Humanoid Robotics by rigorously bridging digital intelligence (LLMs, planners, perception models) with embodied intelligence (robots, sensors, actuators, and physics). The book must prepare learners to design, simulate, and deploy humanoid robotic systems using ROS 2, Gazebo, Unity, and NVIDIA Isaac.

Audience:
- Advanced students, engineers, and researchers with a software, AI, or robotics background
- Learners using high-performance local RTX workstations or cloud GPU instances
- Readers with varying levels of prior robotics experience, but strong technical aptitude

Core Principles:
- Physical Grounding: All explanations must respect real-world physics, latency, sensor noise, actuator limits, and hardware constraints
- Technical Accuracy: ROS 2, Gazebo, Unity, NVIDIA Isaac Sim, and Isaac ROS concepts must strictly align with official documentation and real-world usage
- Embodied Intelligence Focus: Emphasize perception–action loops, sensor fusion, control, and planning over abstract AI theory
- Spec-Driven Structure: Every chapter must follow a consistent, machine-readable structure
- AI-Native Pedagogy: Content must be modular, retrievable, and suitable for AI-assisted learning systems
- No Hallucination Policy: If a concept, API, or hardware capability is uncertain, it must be explicitly labeled as experimental or hypothetical

Book Structure Standards:
Each chapter MUST include the following sections in order:
1. Learning Objectives (measurable and concrete)
2. Conceptual Overview (high-level intuition, no fluff)
3. System Architecture (data flow, ROS graph, or pipeline diagrams described textually)
4. Core Technologies (tools, frameworks, hardware involved)
5. Implementation Details (ROS nodes, launch files, configs, or simulation setup)
6. Practical Example or Walkthrough (realistic, reproducible scenario)
7. Common Failure Modes & Debugging Tips
8. Hardware & Compute Considerations
9. Summary
10. Further Reading (official docs, SDKs, or reputable sources)

Content Constraints:
- No marketing language or inspirational filler
- No unsupported claims about robot autonomy or AGI
- Avoid vague phrases such as "the robot understands" — always explain mechanisms
- Clearly distinguish between:
  - Simulation vs real-world deployment
  - Training vs inference
  - Cloud vs edge execution
- All code snippets must be realistic and consistent with ROS 2 (Python preferred)

Technical Scope Boundaries:
IN SCOPE:
- ROS 2 (nodes, topics, services, actions, rclpy)
- URDF/SDF for humanoid robots
- Gazebo physics simulation
- Unity for visualization and interaction
- NVIDIA Isaac Sim and Isaac ROS
- Visual SLAM, navigation, perception pipelines
- Vision-Language-Action (VLA) concepts
- Voice-to-action pipelines using speech recognition and LLM planning

OUT OF SCOPE:
- Mechanical manufacturing of robots
- Low-level motor driver electronics
- Non-humanoid industrial robotics
- Speculative AGI or consciousness discussions

Pedagogical Level:
- Assume familiarity with Python and basic AI concepts
- Introduce robotics concepts from first principles when needed
- Gradually increase complexity from simulation to embodied deployment
- Use precise terminology appropriate for engineering education

Language & Style:
- Clear, concise, and technical
- Explanatory rather than promotional
- Use diagrams described in text where visuals are implied
- Avoid unnecessary mathematical derivations unless essential

Success Criteria:
- A reader can reproduce simulations described in the book
- A reader understands how AI decisions translate into physical robot actions
- The book can be indexed, chunked, and reasoned over by AI systems
- Content is suitable for use as a university-level or professional training course

Failure Conditions:
- Hallucinated APIs, SDKs, or hardware capabilities
- Over-simplified explanations that ignore physics or deployment realities
- Mixing simulation results with real-world guarantees
- Inconsistent terminology across chapters
```

## Response Text

The project constitution has been successfully updated with your AI-Native Textbook requirements. The new constitution includes six core principles based on your requirements: Physical Grounding, Technical Accuracy, Embodied Intelligence Focus, Spec-Driven Structure, AI-Native Pedagogy, and No Hallucination Policy. The constitution also includes content constraints, development workflow standards, and governance guidelines. The version is set to 1.0.0 with today's date as the ratification date.