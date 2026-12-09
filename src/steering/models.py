"""Data models for the steering system."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime


class RulePriority(Enum):
    """Priority levels for steering rules."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class MatchCondition(Enum):
    """Conditions for when a rule should match."""
    ALWAYS = "always"  # Always apply this rule
    FILE_PATTERN = "file_pattern"  # Match against file path pattern
    FILE_TYPE = "file_type"  # Match against file extension
    KEYWORD = "keyword"  # Match if prompt contains keyword
    CONTEXT = "context"  # Match based on context (task type, etc.)


@dataclass
class SteeringRule:
    """A single steering rule that guides AI behavior.
    
    Steering rules can be:
    - Always active (global rules)
    - File-specific (apply to certain files)
    - Context-specific (apply to certain task types)
    - Keyword-triggered (apply when keywords mentioned)
    """
    id: str  # Unique identifier
    name: str  # Human-readable name
    description: str  # What this rule does
    instructions: str  # The actual instructions for the AI
    
    # Matching conditions
    priority: RulePriority = RulePriority.MEDIUM
    condition: MatchCondition = MatchCondition.ALWAYS
    pattern: Optional[str] = None  # Regex pattern for matching
    keywords: List[str] = field(default_factory=list)  # Keywords that trigger this rule
    file_types: List[str] = field(default_factory=list)  # File extensions (e.g., ['.py', '.js'])
    
    # Metadata
    source_file: Optional[str] = None  # Which steering file this came from
    created_at: datetime = field(default_factory=datetime.now)
    enabled: bool = True
    
    # Context restrictions
    task_types: List[str] = field(default_factory=list)  # ['create', 'modify', 'test', etc.]
    exclude_patterns: List[str] = field(default_factory=list)  # Patterns to NOT match
    
    def matches_file(self, file_path: str) -> bool:
        """Check if this rule applies to a specific file."""
        if not self.enabled:
            return False
        
        if self.condition == MatchCondition.ALWAYS:
            return True
        
        # Check exclusions first
        import re
        for exclude in self.exclude_patterns:
            if re.search(exclude, file_path):
                return False
        
        # Check pattern match
        if self.condition == MatchCondition.FILE_PATTERN and self.pattern:
            if re.search(self.pattern, file_path):
                return True
        
        # Check file type
        if self.condition == MatchCondition.FILE_TYPE and self.file_types:
            for ext in self.file_types:
                if file_path.endswith(ext):
                    return True
        
        return False
    
    def matches_context(self, context: 'SteeringContext') -> bool:
        """Check if this rule applies to a given context."""
        if not self.enabled:
            return False
        
        if self.condition == MatchCondition.ALWAYS:
            return True
        
        # Check task type
        if self.task_types and context.task_type:
            if context.task_type not in self.task_types:
                return False
        
        # Check keywords in prompt
        if self.condition == MatchCondition.KEYWORD and self.keywords:
            prompt_lower = context.prompt.lower() if context.prompt else ""
            if not any(kw.lower() in prompt_lower for kw in self.keywords):
                return False
        
        # Check file matches
        if context.files:
            for file_path in context.files:
                if self.matches_file(file_path):
                    return True
            # If we have file-specific rules but no files matched, don't apply
            if self.condition in [MatchCondition.FILE_PATTERN, MatchCondition.FILE_TYPE]:
                return False
        
        return True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'instructions': self.instructions,
            'priority': self.priority.value,
            'condition': self.condition.value,
            'pattern': self.pattern,
            'keywords': self.keywords,
            'file_types': self.file_types,
            'source_file': self.source_file,
            'enabled': self.enabled,
            'task_types': self.task_types,
            'exclude_patterns': self.exclude_patterns,
        }


@dataclass
class SteeringContext:
    """Context information for rule matching.
    
    This represents the current situation where steering rules
    should be applied (e.g., a specific task being executed).
    """
    prompt: Optional[str] = None  # User's prompt/task description
    files: List[str] = field(default_factory=list)  # Files being operated on
    task_type: Optional[str] = None  # Type of task (create, modify, test, etc.)
    language: Optional[str] = None  # Programming language
    framework: Optional[str] = None  # Framework being used
    tags: List[str] = field(default_factory=list)  # Additional tags
    
    def add_file(self, file_path: str):
        """Add a file to the context."""
        if file_path not in self.files:
            self.files.append(file_path)
    
    def add_tag(self, tag: str):
        """Add a tag to the context."""
        if tag not in self.tags:
            self.tags.append(tag)


@dataclass
class RuleMatch:
    """A rule that matched the current context."""
    rule: SteeringRule
    confidence: float  # 0.0 to 1.0
    matched_by: str  # What triggered the match (e.g., "file_pattern", "keyword")
    matched_value: Optional[str] = None  # What specific value matched
    
    def __lt__(self, other: 'RuleMatch') -> bool:
        """Compare by priority first, then confidence."""
        if self.rule.priority != other.rule.priority:
            priority_order = {
                RulePriority.CRITICAL: 4,
                RulePriority.HIGH: 3,
                RulePriority.MEDIUM: 2,
                RulePriority.LOW: 1
            }
            return priority_order[self.rule.priority] < priority_order[other.rule.priority]
        return self.confidence < other.confidence


@dataclass
class SteeringResult:
    """Result of applying steering rules to a context."""
    matched_rules: List[RuleMatch]
    injected_instructions: str  # Combined instructions to add to prompt
    total_rules_checked: int
    total_rules_matched: int
    execution_time_ms: float


@dataclass
class AgentsMdSection:
    """A section from AGENTS.md file.
    
    AGENTS.md is a special steering format where projects document
    their conventions, patterns, and preferences.
    """
    title: str
    content: str
    level: int  # Heading level (1-6)
    tags: List[str] = field(default_factory=list)
    
    def to_steering_rule(self, rule_id: str) -> SteeringRule:
        """Convert this section to a steering rule."""
        # Try to infer condition from content
        condition = MatchCondition.ALWAYS
        pattern = None
        file_types = []
        keywords = []
        
        content_lower = self.content.lower()
        
        # Detect file-specific rules
        if 'test' in self.title.lower():
            file_types = ['.test.py', '.test.js', '_test.py', '.spec.ts']
            condition = MatchCondition.FILE_TYPE
        elif 'api' in self.title.lower():
            keywords = ['api', 'endpoint', 'route']
            condition = MatchCondition.KEYWORD
        
        return SteeringRule(
            id=rule_id,
            name=self.title,
            description=f"From AGENTS.md: {self.title}",
            instructions=self.content,
            priority=RulePriority.HIGH,  # AGENTS.md rules are important
            condition=condition,
            pattern=pattern,
            keywords=keywords,
            file_types=file_types,
            source_file="AGENTS.md"
        )
