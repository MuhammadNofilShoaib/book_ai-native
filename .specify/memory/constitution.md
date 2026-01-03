<!--
SYNC IMPACT REPORT:
Version change: N/A → 1.0.0
Modified principles: N/A (new constitution)
Added sections: All sections (new constitution)
Removed sections: N/A
Templates requiring updates:
- .specify/templates/plan-template.md ⚠ pending - Need to ensure "Constitution Check" section aligns with Physical AI principles
- .specify/templates/spec-template.md ⚠ pending - Need to ensure scope/requirements align with robotics textbook content constraints
- .specify/templates/tasks-template.md ⚠ pending - Need to ensure task categorization reflects textbook development principles
- .specify/templates/commands/*.md ⚠ pending - No specific command templates found
- README.md ⚠ pending - No README file found
Follow-up TODOs: None
-->
# AI-Native Textbook — Physical AI & Humanoid Robotics Constitution

## Core Principles

### Physical Grounding
All explanations and implementations must respect real-world physics, latency, sensor noise, actuator limits, and hardware constraints. Content must acknowledge the gap between simulation and reality, ensuring readers understand the practical limitations of robotic systems.

### Technical Accuracy
ROS 2, Gazebo, Unity, NVIDIA Isaac Sim, and Isaac ROS concepts must strictly align with official documentation and real-world usage. All code snippets, API references, and hardware capabilities must be verified against current SDKs and documentation.

### Embodied Intelligence Focus
Emphasize perception–action loops, sensor fusion, control, and planning over abstract AI theory. Content must prioritize the integration of digital intelligence (LLMs, planners, perception models) with embodied intelligence (robots, sensors, actuators, and physics).

### Spec-Driven Structure
Every chapter must follow a consistent, machine-readable structure with 10 required sections: Learning Objectives, Conceptual Overview, System Architecture, Core Technologies, Implementation Details, Practical Example, Failure Modes & Debugging, Hardware & Compute Considerations, Summary, and Further Reading.

### AI-Native Pedagogy
Content must be modular, retrievable, and suitable for AI-assisted learning systems. Chapters should be structured for indexing, chunking, and reasoning by AI systems while maintaining pedagogical coherence for human readers.

### No Hallucination Policy
If a concept, API, or hardware capability is uncertain, it must be explicitly labeled as experimental or hypothetical. All content must distinguish clearly between simulation vs real-world deployment, training vs inference, and cloud vs edge execution.

## Content Constraints and Technical Scope

IN SCOPE: ROS 2 (nodes, topics, services, actions, rclpy), URDF/SDF for humanoid robots, Gazebo physics simulation, Unity for visualization and interaction, NVIDIA Isaac Sim and Isaac ROS, Visual SLAM, navigation, perception pipelines, Vision-Language-Action (VLA) concepts, Voice-to-action pipelines using speech recognition and LLM planning.

OUT OF SCOPE: Mechanical manufacturing of robots, low-level motor driver electronics, non-humanoid industrial robotics, speculative AGI or consciousness discussions.

## Development Workflow and Quality Standards

All code snippets must be realistic and consistent with ROS 2 (Python preferred). Content must assume familiarity with Python and basic AI concepts, introduce robotics concepts from first principles when needed, and gradually increase complexity from simulation to embodied deployment. Use precise terminology appropriate for engineering education with clear, concise, and technical language that is explanatory rather than promotional.

## Governance

All content must follow the prescribed 10-section chapter structure. Each chapter must be technically accurate, reproducible by readers, and distinguish clearly between simulation and real-world deployment. Content must be suitable for use as a university-level or professional training course. Any deviations from these principles require explicit approval and documentation.

**Version**: 1.0.0 | **Ratified**: 2026-01-02 | **Last Amended**: 2026-01-02