"""Data models for spec-driven development.

This module defines all data structures used in the spec engine for
requirements, designs, tasks, and verification.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


class RequirementType(Enum):
    """Types of requirements following EARS notation."""
    UBIQUITOUS = "ubiquitous"  # System shall...
    EVENT_DRIVEN = "event_driven"  # When <trigger> the system shall...
    STATE_DRIVEN = "state_driven"  # While <state> the system shall...
    OPTIONAL = "optional"  # Where <feature is included>, the system shall...
    UNWANTED = "unwanted"  # If <unwanted condition>, then the system shall...
    FUNCTIONAL = "functional"  # What the system must do
    NON_FUNCTIONAL = "non_functional"  # Quality attributes (performance, security, etc.)


@dataclass
class Requirement:
    """A single requirement following EARS notation.
    
    EARS (Easy Approach to Requirements Syntax) provides structured
    templates for writing clear, testable requirements.
    """
    id: str  # REQ-001, REQ-002, etc.
    type: RequirementType
    description: str  # The actual requirement text
    rationale: str  # Why this requirement exists
    acceptance_criteria: List[str]  # How to verify this requirement
    priority: str = "medium"  # low, medium, high, critical
    tags: List[str] = field(default_factory=list)  # For categorization
    dependencies: List[str] = field(default_factory=list)  # Other requirement IDs
    source: Optional[str] = None  # Where this came from (user, analysis, etc.)
    
    def to_ears_format(self) -> str:
        """Convert requirement to EARS notation string."""
        prefix_map = {
            RequirementType.UBIQUITOUS: "The system shall",
            RequirementType.EVENT_DRIVEN: "When <event> the system shall",
            RequirementType.STATE_DRIVEN: "While <state> the system shall",
            RequirementType.OPTIONAL: "Where <feature> the system shall",
            RequirementType.UNWANTED: "If <unwanted condition> the system shall",
            RequirementType.FUNCTIONAL: "The system shall",
            RequirementType.NON_FUNCTIONAL: "The system shall",
        }
        prefix = prefix_map.get(self.type, "The system shall")
        return f"{self.id}: {prefix} {self.description}"


@dataclass
class AcceptanceCriteria:
    """Criteria for verifying a requirement or feature."""
    id: str
    description: str
    test_type: str  # unit, integration, e2e, manual
    automated: bool = True
    verification_method: Optional[str] = None  # How to test this


@dataclass
class DesignSection:
    """A section of the design document."""
    title: str
    content: str
    subsections: List['DesignSection'] = field(default_factory=list)


@dataclass
class DesignDocument:
    """Technical design document generated from requirements."""
    title: str
    overview: str  # High-level summary
    architecture: str  # Architecture decisions and patterns
    components: List[Dict[str, Any]]  # Components to build
    data_models: List[Dict[str, Any]]  # Data structures needed
    apis: List[Dict[str, Any]]  # API endpoints or interfaces
    technologies: List[str]  # Technologies and frameworks to use
    design_decisions: List[Dict[str, str]]  # Key decisions and rationale
    sections: List[DesignSection] = field(default_factory=list)
    diagrams: List[Dict[str, str]] = field(default_factory=list)  # ASCII or mermaid
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_markdown(self) -> str:
        """Convert design document to markdown format."""
        lines = [
            f"# {self.title}",
            "",
            "## Overview",
            self.overview,
            "",
            "## Architecture",
            self.architecture,
            "",
        ]
        
        if self.components:
            lines.extend(["## Components", ""])
            for comp in self.components:
                lines.append(f"### {comp.get('name', 'Component')}")
                lines.append(comp.get('description', ''))
                lines.append("")
        
        if self.data_models:
            lines.extend(["## Data Models", ""])
            for model in self.data_models:
                lines.append(f"### {model.get('name', 'Model')}")
                lines.append(f"```{model.get('language', 'python')}")
                lines.append(model.get('definition', ''))
                lines.append("```")
                lines.append("")
        
        if self.apis:
            lines.extend(["## APIs", ""])
            for api in self.apis:
                lines.append(f"### {api.get('endpoint', 'API')}")
                lines.append(api.get('description', ''))
                lines.append("")
        
        if self.design_decisions:
            lines.extend(["## Design Decisions", ""])
            for i, decision in enumerate(self.design_decisions, 1):
                lines.append(f"{i}. **{decision.get('title', 'Decision')}**")
                lines.append(f"   - {decision.get('rationale', '')}")
                lines.append("")
        
        if self.technologies:
            lines.extend(["## Technologies", ""])
            for tech in self.technologies:
                lines.append(f"- {tech}")
            lines.append("")
        
        return "\n".join(lines)


class TaskStatus(Enum):
    """Status of an implementation task."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class ImplementationTask:
    """A single implementation task decomposed from the design."""
    id: str  # TASK-001, TASK-002, etc.
    title: str
    description: str
    type: str  # create, modify, test, refactor, document
    files_to_modify: List[str]  # Files this task will touch
    estimated_complexity: str  # simple, medium, complex
    dependencies: List[str] = field(default_factory=list)  # Other task IDs
    requirements: List[str] = field(default_factory=list)  # Requirement IDs this implements
    acceptance_criteria: List[str] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    assigned_agent: Optional[str] = None  # For parallel execution
    execution_log: List[str] = field(default_factory=list)
    result: Optional[Any] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    
    def can_start(self, completed_tasks: List[str]) -> bool:
        """Check if this task can start based on dependencies."""
        return all(dep in completed_tasks for dep in self.dependencies)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'type': self.type,
            'files_to_modify': self.files_to_modify,
            'estimated_complexity': self.estimated_complexity,
            'dependencies': self.dependencies,
            'requirements': self.requirements,
            'acceptance_criteria': self.acceptance_criteria,
            'status': self.status.value,
            'assigned_agent': self.assigned_agent,
            'execution_log': self.execution_log,
            'error_message': self.error_message,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
        }


@dataclass
class VerificationResult:
    """Result of verifying a requirement or task."""
    requirement_id: str
    passed: bool
    criteria_results: Dict[str, bool]  # criteria_id -> passed
    test_output: str
    error_message: Optional[str] = None
    verified_at: datetime = field(default_factory=datetime.now)


class SpecStatus(Enum):
    """Status of the overall spec."""
    DRAFT = "draft"  # Requirements being written
    REQUIREMENTS_COMPLETE = "requirements_complete"
    DESIGN_IN_PROGRESS = "design_in_progress"
    DESIGN_COMPLETE = "design_complete"
    TASKS_PLANNED = "tasks_planned"
    IN_PROGRESS = "in_progress"  # Tasks being executed
    VERIFICATION = "verification"  # Testing acceptance criteria
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class Spec:
    """Complete specification for a feature or project.
    
    This is the top-level container for the entire spec-driven development
    workflow from initial prompt through verified implementation.
    """
    id: str
    name: str
    description: str  # Original user prompt/idea
    
    # Spec-driven workflow stages
    requirements: List[Requirement] = field(default_factory=list)
    design: Optional[DesignDocument] = None
    tasks: List[ImplementationTask] = field(default_factory=list)
    verification_results: List[VerificationResult] = field(default_factory=list)
    
    # Metadata
    status: SpecStatus = SpecStatus.DRAFT
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    created_by: str = "user"
    
    # Execution tracking
    files_modified: List[str] = field(default_factory=list)
    execution_log: List[str] = field(default_factory=list)
    
    # Configuration
    parallel_execution: bool = False  # Allow parallel task execution
    max_parallel_agents: int = 3
    
    def get_pending_tasks(self) -> List[ImplementationTask]:
        """Get all tasks that are ready to execute."""
        completed = [t.id for t in self.tasks if t.status == TaskStatus.COMPLETED]
        return [
            t for t in self.tasks
            if t.status == TaskStatus.PENDING and t.can_start(completed)
        ]
    
    def get_progress(self) -> Dict[str, Any]:
        """Get progress statistics."""
        total = len(self.tasks)
        if total == 0:
            return {'total': 0, 'completed': 0, 'progress': 0.0}
        
        completed = len([t for t in self.tasks if t.status == TaskStatus.COMPLETED])
        in_progress = len([t for t in self.tasks if t.status == TaskStatus.IN_PROGRESS])
        failed = len([t for t in self.tasks if t.status == TaskStatus.FAILED])
        
        return {
            'total': total,
            'completed': completed,
            'in_progress': in_progress,
            'failed': failed,
            'pending': total - completed - in_progress - failed,
            'progress': (completed / total) * 100
        }
    
    def to_markdown(self) -> str:
        """Export spec to markdown format."""
        lines = [
            f"# Spec: {self.name}",
            "",
            f"**Status:** {self.status.value}",
            f"**Created:** {self.created_at.strftime('%Y-%m-%d %H:%M')}",
            "",
            "## Description",
            self.description,
            "",
        ]
        
        if self.requirements:
            lines.extend(["## Requirements", ""])
            for req in self.requirements:
                lines.append(f"### {req.id}: {req.description}")
                lines.append(f"**Type:** {req.type.value}")
                lines.append(f"**Priority:** {req.priority}")
                if req.acceptance_criteria:
                    lines.append("**Acceptance Criteria:**")
                    for ac in req.acceptance_criteria:
                        lines.append(f"- {ac}")
                lines.append("")
        
        if self.design:
            lines.extend(["## Design", "", self.design.to_markdown(), ""])
        
        if self.tasks:
            lines.extend(["## Implementation Tasks", ""])
            for task in self.tasks:
                status_icon = {
                    TaskStatus.COMPLETED: "✅",
                    TaskStatus.IN_PROGRESS: "🔄",
                    TaskStatus.FAILED: "❌",
                    TaskStatus.BLOCKED: "🚫",
                    TaskStatus.PENDING: "⏳",
                    TaskStatus.SKIPPED: "⏭️",
                }.get(task.status, "")
                lines.append(f"### {status_icon} {task.id}: {task.title}")
                lines.append(f"**Status:** {task.status.value}")
                lines.append(f"**Complexity:** {task.estimated_complexity}")
                if task.dependencies:
                    lines.append(f"**Dependencies:** {', '.join(task.dependencies)}")
                lines.append("")
        
        progress = self.get_progress()
        if progress['total'] > 0:
            lines.extend([
                "## Progress",
                f"- Total tasks: {progress['total']}",
                f"- Completed: {progress['completed']}",
                f"- In progress: {progress['in_progress']}",
                f"- Failed: {progress['failed']}",
                f"- Progress: {progress['progress']:.1f}%",
                "",
            ])
        
        return "\n".join(lines)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'requirements': [
                {
                    'id': r.id,
                    'type': r.type.value,
                    'description': r.description,
                    'rationale': r.rationale,
                    'acceptance_criteria': r.acceptance_criteria,
                    'priority': r.priority,
                    'tags': r.tags,
                    'dependencies': r.dependencies,
                }
                for r in self.requirements
            ],
            'design': {
                'title': self.design.title,
                'overview': self.design.overview,
                'architecture': self.design.architecture,
                'components': self.design.components,
                'technologies': self.design.technologies,
            } if self.design else None,
            'tasks': [t.to_dict() for t in self.tasks],
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'progress': self.get_progress(),
        }
