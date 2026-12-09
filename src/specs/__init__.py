"""Spec-driven development engine for Local AI Development Environment.

This module implements Kiro's signature spec-driven development workflow:
Prompt → Requirements → Design → Tasks → Implementation → Testing → Verification

The spec engine allows structured, traceable software development with:
- Requirements generation (EARS notation support)
- Design document creation
- Task decomposition and planning
- Parallel task execution
- Acceptance criteria validation
- Full traceability from idea to implementation
"""

from .models import (
    Requirement,
    RequirementType,
    DesignDocument,
    ImplementationTask,
    TaskStatus,
    Spec,
    SpecStatus,
    AcceptanceCriteria,
    VerificationResult
)
from .requirements_generator import RequirementsGenerator
from .design_generator import DesignGenerator
from .task_planner import TaskPlanner
from .spec_executor import SpecExecutor
from .spec_manager import SpecManager

__all__ = [
    # Models
    'Requirement',
    'RequirementType',
    'DesignDocument',
    'ImplementationTask',
    'TaskStatus',
    'Spec',
    'SpecStatus',
    'AcceptanceCriteria',
    'VerificationResult',
    # Generators
    'RequirementsGenerator',
    'DesignGenerator',
    'TaskPlanner',
    # Execution
    'SpecExecutor',
    'SpecManager',
]
