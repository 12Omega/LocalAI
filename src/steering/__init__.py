"""Steering system for persistent project-specific instructions.

This module implements Kiro's Steering feature, which allows projects to define
persistent rules and instructions that guide AI behavior across all sessions.

Steering provides:
- Project-specific coding standards
- Architectural constraints
- Testing requirements  
- Documentation expectations
- Technology preferences
- Custom workflows

Steering files live in .kiro/steering/ and are automatically loaded and applied
to agent prompts based on context.
"""

from .models import SteeringRule, RuleMatch, SteeringContext
from .parser import SteeringParser
from .matcher import SteeringMatcher
from .injector import SteeringInjector
from .manager import SteeringManager

__all__ = [
    'SteeringRule',
    'RuleMatch',
    'SteeringContext',
    'SteeringParser',
    'SteeringMatcher',
    'SteeringInjector',
    'SteeringManager',
]
