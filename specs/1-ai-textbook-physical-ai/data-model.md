# Data Model: AI-Native Textbook — Physical AI & Humanoid Robotics

**Feature**: AI-Native Textbook — Physical AI & Humanoid Robotics
**Date**: 2026-01-02
**Status**: Complete

## Overview

This document defines the data models for the AI-Native Textbook on Physical AI & Humanoid Robotics. It establishes the structure and relationships for textbook content, metadata, and associated resources to ensure consistency across chapters and modules.

## Core Entities

### 1. Textbook

**Description**: The complete AI-Native Textbook project
**Attributes**:
- `id`: Unique identifier for the textbook
- `title`: "AI-Native Textbook: Physical AI & Humanoid Robotics"
- `version`: Semantic version of the textbook
- `description`: Brief overview of the textbook's purpose and content
- `target_audience`: Advanced students and engineers with backgrounds in software engineering, AI, or robotics
- `prerequisites`: Required background knowledge
- `learning_outcomes`: Overall learning outcomes for the complete textbook
- `modules`: List of modules that compose the textbook
- `authors`: List of textbook authors and contributors
- `last_updated`: Timestamp of last content modification

### 2. Module

**Description**: A major section of the textbook covering a coherent topic area
**Attributes**:
- `id`: Unique identifier for the module
- `title`: Descriptive title of the module
- `subtitle`: Optional subtitle providing additional context
- `description`: Detailed description of the module's content and purpose
- `module_number`: Sequential number for the module
- `learning_outcomes`: Specific learning outcomes for this module
- `prerequisites`: Knowledge required before starting this module
- `chapters`: List of chapters within the module
- `estimated_duration`: Estimated time to complete the module
- `difficulty_level`: Beginner, Intermediate, Advanced, or Expert

**Relationships**:
- Belongs to one Textbook
- Contains many Chapters

### 3. Chapter

**Description**: A standalone section of a module following the 10-section constitution structure
**Attributes**:
- `id`: Unique identifier for the chapter
- `title`: Descriptive title of the chapter
- `chapter_number`: Sequential number within the module
- `subtitle`: Optional subtitle providing additional context
- `module_id`: Reference to the parent module
- `learning_objectives`: Measurable and concrete learning objectives
- `conceptual_overview`: High-level intuition without fluff
- `system_architecture`: Textual description of data flow, ROS graph, or pipeline diagrams
- `core_technologies`: Tools, frameworks, and hardware involved
- `implementation_details`: Details about ROS nodes, launch files, configs, or simulation setup
- `practical_example`: Realistic and reproducible scenario walkthrough
- `failure_modes`: Common failure modes and debugging tips
- `hardware_considerations`: Hardware and compute requirements
- `summary`: Brief summary of the chapter content
- `further_reading`: Links to official docs, SDKs, or reputable sources
- `estimated_duration`: Estimated time to complete the chapter
- `difficulty_level`: Beginner, Intermediate, Advanced, or Expert
- `dependencies`: List of other chapters this chapter depends on
- `keywords`: List of important keywords for AI retrieval

**Relationships**:
- Belongs to one Module
- References many Sections (structured content)

### 4. Section

**Description**: One of the 10 required sections in each chapter
**Attributes**:
- `id`: Unique identifier for the section
- `chapter_id`: Reference to the parent chapter
- `section_type`: One of: "Learning Objectives", "Conceptual Overview", "System Architecture", "Core Technologies", "Implementation Details", "Practical Example", "Failure Modes & Debugging", "Hardware & Compute Considerations", "Summary", "Further Reading"
- `title`: Title of the section
- `content`: The content of the section in Markdown format
- `order`: The order of this section within the chapter (1-10)
- `is_mandatory`: Whether this section is required by the constitution

**Relationships**:
- Belongs to one Chapter

### 5. CodeExample

**Description**: A code snippet or example included in textbook content
**Attributes**:
- `id`: Unique identifier for the code example
- `chapter_id`: Reference to the chapter containing this example
- `section_id`: Reference to the section containing this example
- `title`: Descriptive title for the code example
- `language`: Programming language (e.g., "python", "bash", "yaml")
- `code`: The actual code content
- `description`: Explanation of what the code does
- `file_path`: Suggested file path if the code is part of a project
- `line_numbers`: Whether to include line numbers in the display
- `is_executable`: Whether this code is meant to be executed
- `execution_context`: Description of how to execute the code
- `dependencies`: List of other code examples or files this depends on

**Relationships**:
- Belongs to one Chapter and one Section

### 6. Diagram

**Description**: A visual representation referenced in textbook content
**Attributes**:
- `id`: Unique identifier for the diagram
- `chapter_id`: Reference to the chapter containing this diagram
- `section_id`: Reference to the section containing this diagram
- `title`: Descriptive title for the diagram
- `description`: Textual description of the diagram
- `type`: Type of diagram (e.g., "ROS graph", "system architecture", "workflow", "process")
- `format`: Format of the diagram (e.g., "mermaid", "plantuml", "svg", "png", "textual")
- `content`: The diagram definition or description
- `caption`: Caption to display below the diagram
- `alt_text`: Alternative text for accessibility

**Relationships**:
- Belongs to one Chapter and one Section

### 7. Asset

**Description**: Supplementary material such as images, videos, or downloadable files
**Attributes**:
- `id`: Unique identifier for the asset
- `filename`: Name of the asset file
- `file_path`: Path to the asset in the repository
- `content_type`: MIME type (e.g., "image/png", "video/mp4", "application/pdf")
- `size`: File size in bytes
- `description`: Description of the asset's purpose
- `usage_context`: Where the asset is used (chapter, section)
- `created_date`: When the asset was created
- `last_modified`: When the asset was last modified

**Relationships**:
- Referenced by many Chapters/Sections

### 8. Reference

**Description**: A citation or reference to external resources
**Attributes**:
- `id`: Unique identifier for the reference
- `chapter_id`: Reference to the chapter containing this citation
- `type`: Type of reference ("book", "paper", "website", "documentation", "code", "video")
- `title`: Title of the referenced work
- `author`: Author or organization of the reference
- `url`: URL or location of the reference
- `doi`: DOI for academic papers (if applicable)
- `publication_date`: Date of publication
- `description`: Brief description of what the reference contains
- `relevance`: Explanation of why this reference is relevant to the chapter

**Relationships**:
- Belongs to one Chapter

### 9. LearningObjective

**Description**: A specific, measurable learning objective
**Attributes**:
- `id`: Unique identifier for the learning objective
- `chapter_id`: Reference to the chapter this objective belongs to
- `module_id`: Reference to the module this objective belongs to
- `text`: The actual text of the learning objective
- `measurable_indicator`: How this objective will be measured
- `difficulty_level`: How difficult this objective is to achieve
- `related_concepts`: Other concepts related to this objective

**Relationships**:
- Belongs to one Chapter

### 10. PracticeExercise

**Description**: An exercise for students to practice concepts learned
**Attributes**:
- `id`: Unique identifier for the exercise
- `chapter_id`: Reference to the chapter containing this exercise
- `title`: Descriptive title for the exercise
- `description`: Detailed description of what the exercise entails
- `difficulty_level`: How difficult the exercise is
- `estimated_duration`: Estimated time to complete the exercise
- `learning_objectives`: List of learning objectives addressed by this exercise
- `instructions`: Step-by-step instructions for the exercise
- `expected_outcome`: What the student should achieve
- `solution`: Suggested solution (may be hidden from students)
- `solution_type`: Type of solution (textual, code, diagram, etc.)

**Relationships**:
- Belongs to one Chapter

## Data Relationships

```
Textbook (1) -- (M) Module (1) -- (M) Chapter (10) -- (M) Section
Textbook (1) -- (M) Module (M) -- (M) Chapter
Chapter (1) -- (M) CodeExample
Chapter (1) -- (M) Diagram
Chapter (1) -- (M) Asset
Chapter (1) -- (M) Reference
Chapter (1) -- (M) LearningObjective
Chapter (1) -- (M) PracticeExercise
Section (1) -- (M) CodeExample (via section_id)
Section (1) -- (M) Diagram (via section_id)
```

## Content Organization Structure

### Directory Structure
```
content/
├── textbook/
│   ├── textbook-metadata.json           # Overall textbook metadata
│   ├── modules/
│   │   ├── module-01-foundations/
│   │   │   ├── module-metadata.json   # Module metadata
│   │   │   ├── chapters/
│   │   │   │   ├── ch01-digital-vs-embodied/
│   │   │   │   │   ├── chapter-metadata.json  # Chapter metadata
│   │   │   │   │   ├── sections/              # Section files
│   │   │   │   │   │   ├── 01-learning-objectives.md
│   │   │   │   │   │   ├── 02-conceptual-overview.md
│   │   │   │   │   │   ├── 03-system-architecture.md
│   │   │   │   │   │   ├── 04-core-technologies.md
│   │   │   │   │   │   ├── 05-implementation-details.md
│   │   │   │   │   │   ├── 06-practical-example.md
│   │   │   │   │   │   ├── 07-failure-modes.md
│   │   │   │   │   │   ├── 08-hardware-considerations.md
│   │   │   │   │   │   ├── 09-summary.md
│   │   │   │   │   │   └── 10-further-reading.md
│   │   │   │   │   ├── code-examples/
│   │   │   │   │   ├── diagrams/
│   │   │   │   │   └── exercises/
│   │   │   │   └── ch02-physics-constraints/
│   │   │   │       └── ... (same structure as above)
│   │   │   └── module-metadata.json
│   └── assets/
│       ├── images/
│       ├── diagrams/
│       ├── videos/
│       └── code-templates/
```

### Metadata Schema Examples

**Textbook Metadata (textbook-metadata.json)**:
```json
{
  "id": "ai-textbook-physical-ai",
  "title": "AI-Native Textbook: Physical AI & Humanoid Robotics",
  "version": "1.0.0",
  "description": "A comprehensive textbook on Physical AI and Humanoid Robotics",
  "target_audience": [
    "advanced students",
    "engineers",
    "researchers"
  ],
  "prerequisites": [
    "Python programming",
    "basic AI concepts",
    "linear algebra"
  ],
  "learning_outcomes": [
    "Explain the difference between digital AI and embodied intelligence",
    "Implement ROS 2-based humanoid control architecture",
    "Design sim-to-real humanoid robotics systems"
  ],
  "modules_count": 7,
  "chapters_count": 15,
  "estimated_duration_hours": 60,
  "last_updated": "2026-01-02T00:00:00Z",
  "authors": [
    {
      "name": "Textbook Author",
      "role": "primary_author"
    }
  ]
}
```

**Module Metadata (module-metadata.json)**:
```json
{
  "id": "module-01-foundations",
  "module_number": 1,
  "title": "Foundations of Physical AI & Embodied Intelligence",
  "subtitle": "Understanding the difference between digital and embodied intelligence",
  "description": "This module introduces the fundamental concepts that differentiate digital AI from embodied intelligence, covering physics constraints, sensorimotor coupling, and real-world challenges.",
  "learning_outcomes": [
    "Define embodied intelligence",
    "Identify physics constraints in robotic systems",
    "Compare digital AI to embodied AI"
  ],
  "prerequisites": [
    "Basic understanding of AI concepts",
    "Familiarity with programming concepts"
  ],
  "chapters_count": 2,
  "estimated_duration_hours": 8,
  "difficulty_level": "intermediate"
}
```

**Chapter Metadata (chapter-metadata.json)**:
```json
{
  "id": "ch01-digital-vs-embodied",
  "chapter_number": 1,
  "title": "Digital AI vs. Embodied Intelligence",
  "subtitle": "Understanding the fundamental differences",
  "module_id": "module-01-foundations",
  "learning_objectives": [
    {
      "id": "lo-001",
      "text": "Explain the fundamental differences between digital AI and embodied intelligence",
      "measurable_indicator": "Student can list at least 3 key differences in a written response"
    }
  ],
  "estimated_duration_hours": 4,
  "difficulty_level": "intermediate",
  "keywords": [
    "digital AI",
    "embodied intelligence",
    "sensorimotor coupling",
    "physics constraints",
    "real-time processing"
  ],
  "dependencies": [],
  "sections_count": 10,
  "code_examples_count": 0,
  "diagrams_count": 2,
  "last_updated": "2026-01-02T00:00:00Z"
}
```

## Validation Rules

1. **Constitution Compliance**: Every chapter must contain all 10 required sections
2. **Learning Objective Specificity**: All learning objectives must be measurable and concrete
3. **Technical Accuracy**: All code examples must be validated against current ROS 2 versions
4. **AI-Native Structure**: Content must be modular and suitable for AI-assisted retrieval
5. **No Hallucination**: All hardware capabilities and APIs must be verified against official documentation
6. **Consistency**: Terminology must be consistent across all chapters and modules

## Indexing Strategy for AI Retrieval

Each entity includes fields specifically designed for AI retrieval:

- **Keywords**: Extracted from content for semantic search
- **Concept Tags**: Hierarchical tags representing knowledge areas
- **Dependency Graph**: Shows relationships between concepts
- **Context Window**: Provides sufficient context for AI understanding
- **Validation Status**: Indicates if content has been verified for accuracy