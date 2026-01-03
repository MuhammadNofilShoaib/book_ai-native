# Contracts: AI-Native Textbook — Physical AI & Humanoid Robotics

**Feature**: AI-Native Textbook — Physical AI & Humanoid Robotics
**Date**: 2026-01-02
**Status**: In Progress

## Overview

This directory contains the API contracts, interface definitions, and integration specifications for the AI-Native Textbook project. These contracts define how different components of the textbook system interact and provide a specification for validation and testing.

## ROS 2 Interface Contracts

### Standard Message Types Used

#### Sensor Messages
- `sensor_msgs/Image` - Camera image data
- `sensor_msgs/LaserScan` - LIDAR scan data
- `sensor_msgs/Imu` - Inertial measurement unit data
- `sensor_msgs/JointState` - Robot joint positions, velocities, efforts

#### Navigation Messages
- `geometry_msgs/Twist` - Velocity commands (linear and angular)
- `geometry_msgs/Pose` - Position and orientation
- `nav_msgs/Odometry` - Odometry data with pose and twist

#### Action Messages
- `control_msgs/FollowJointTrajectory` - Trajectory following for manipulators
- `move_base_msgs/MoveBaseAction` - Navigation goals

### Service Interfaces

#### Standard Services
- `std_srvs/Empty` - Simple trigger services
- `std_srvs/SetBool` - Boolean state setting
- `std_srvs/Trigger` - Action triggering with success response

## Textbook Content API

### Chapter Structure Contract
Each chapter must provide the following sections:

```
GET /chapters/{module}/{chapter}/sections
Response:
{
  "learning_objectives": {
    "items": [
      {
        "id": "string",
        "text": "measurable objective",
        "measurable_indicator": "how to measure"
      }
    ]
  },
  "conceptual_overview": {
    "content": "high_level_intuition",
    "key_concepts": ["list", "of", "concepts"]
  },
  "system_architecture": {
    "description": "textual_description_of_diagrams",
    "components": ["list", "of", "components"],
    "connections": ["list", "of", "connections"]
  },
  "core_technologies": {
    "technologies": ["list", "of", "technologies"],
    "versions": {"tech_name": "version_number"}
  },
  "implementation_details": {
    "nodes": ["list", "of", "ros_nodes"],
    "launch_files": ["list", "of", "launch_files"],
    "configurations": ["list", "of", "config_files"]
  },
  "practical_example": {
    "scenario": "description_of_scenario",
    "steps": ["list", "of", "implementation_steps"],
    "expected_outcomes": ["list", "of", "expected_outcomes"]
  },
  "failure_modes": {
    "common_issues": [
      {
        "issue": "description",
        "symptoms": ["list", "of", "symptoms"],
        "solutions": ["list", "of", "solutions"]
      }
    ]
  },
  "hardware_considerations": {
    "requirements": {
      "minimum": "minimum_requirements",
      "recommended": "recommended_requirements"
    },
    "constraints": ["list", "of", "physical_constraints"]
  },
  "summary": {
    "key_points": ["list", "of", "key_points"]
  },
  "further_reading": {
    "references": [
      {
        "title": "reference_title",
        "url": "reference_url",
        "type": "documentation|paper|website"
      }
    ]
  }
}
```

### Code Example API
```
GET /chapters/{module}/{chapter}/code-examples
Response:
{
  "examples": [
    {
      "id": "unique_identifier",
      "title": "example_title",
      "language": "python|c++|bash|yaml|xml",
      "code": "actual_code_content",
      "description": "what_this_code_does",
      "file_path": "suggested_file_path",
      "dependencies": ["other_example_ids"],
      "execution_context": "how_to_run_this_code"
    }
  ]
}
```

## Simulation Interface Contracts

### Gazebo Plugin Interfaces
When creating custom Gazebo plugins for textbook examples:

#### Sensor Plugins
Must implement:
- Standard ROS 2 message publishing
- Configurable update rates
- Standard sensor message types

#### Controller Plugins
Must implement:
- Standard ROS 2 control interfaces
- Joint state publishing
- Safety limits enforcement

### Unity Robotics Interface
For Unity-based simulation examples:

#### ROS Communication
- Unity Robotics Package integration
- Standard message type compatibility
- Transform synchronization

## AI Integration Contracts

### Vision-Language-Action (VLA) Interface
```
POST /vla/process
Request:
{
  "command": "natural_language_command",
  "visual_input": "image_data_or_reference",
  "context": "additional_context"
}

Response:
{
  "action_sequence": ["list", "of", "robot_actions"],
  "confidence_scores": [0.0 - 1.0],
  "execution_plan": "detailed_execution_plan"
}
```

### Perception Pipeline Contract
Standard input/output for perception nodes:

Input: `sensor_msgs/Image`, `sensor_msgs/CameraInfo`
Output: `vision_msgs/Detection2DArray`, `geometry_msgs/PointStamped`

## Hardware Abstraction Layer

### Robot Interface Contract
All robot implementations must provide:

#### Required Topics
- `/joint_states` - Current joint positions, velocities, efforts
- `/tf` and `/tf_static` - Transform tree
- `/cmd_vel` - Velocity commands (for mobile base)

#### Required Services
- `/set_parameters` - Dynamic parameter configuration
- `/get_parameters` - Parameter query

#### Required Actions
- `/follow_joint_trajectory` - Trajectory execution (for manipulators)
- `/move_base` - Navigation goal setting (for mobile base)

## Validation Criteria

### Content Validation
- All chapters must include all 10 required sections
- Code examples must be syntactically correct
- Simulation examples must be reproducible
- All external links must be valid

### Technical Validation
- ROS 2 interfaces must follow standard message types
- Launch files must be syntactically correct
- Parameter configurations must be complete
- Node compositions must be valid

### Performance Validation
- Simulation examples must run in real-time or faster
- Perception pipelines must meet minimum frame rates
- Control loops must maintain required frequencies

## Versioning and Compatibility

### Textbook Content Versioning
- Content follows semantic versioning (MAJOR.MINOR.PATCH)
- Breaking changes to API contracts increment MAJOR version
- New features increment MINOR version
- Bug fixes increment PATCH version

### ROS 2 Compatibility
- Target ROS 2 Humble Hawksbill (LTS)
- Forward compatibility with Iron Irwini considered
- Backward compatibility with Galactic not guaranteed

### Hardware Compatibility
- Minimum requirements clearly specified
- Recommended configurations provided
- Performance expectations documented

## Testing Contracts

### Unit Test Requirements
Each code example should include:
- Basic functionality test
- Error handling test
- Edge case test

### Integration Test Requirements
- Node communication tests
- Message validation tests
- System behavior tests

### Simulation Test Requirements
- Scenario reproduction tests
- Performance validation tests
- Cross-platform compatibility tests