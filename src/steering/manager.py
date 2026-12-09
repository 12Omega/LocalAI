"""Steering manager - high-level orchestration.

This module provides the main API for the steering system,
coordinating parsing, matching, and injection.
"""

import os
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from .models import SteeringRule, SteeringContext, RuleMatch, SteeringResult
from .parser import SteeringParser
from .matcher import SteeringMatcher
from .injector import SteeringInjector


class SteeringManager:
    """High-level manager for the steering system.
    
    This is the main entry point for using steering. It:
    1. Loads steering rules from files
    2. Matches rules against contexts
    3. Injects rules into prompts
    4. Provides management APIs
    """
    
    def __init__(
        self,
        project_root: str,
        steering_dir: Optional[str] = None,
        logger: Optional[logging.Logger] = None
    ):
        """Initialize steering manager.
        
        Args:
            project_root: Root directory of the project
            steering_dir: Custom steering directory (default: .kiro/steering)
            logger: Optional logger
        """
        self.project_root = Path(project_root)
        self.steering_dir = Path(steering_dir) if steering_dir else self.project_root / '.kiro' / 'steering'
        self.logger = logger or logging.getLogger(__name__)
        
        # Initialize components
        self.parser = SteeringParser(logger=self.logger)
        self.matcher = SteeringMatcher(logger=self.logger)
        self.injector = SteeringInjector(logger=self.logger)
        
        # Cache
        self._rules: Optional[List[SteeringRule]] = None
        self._last_load_time: Optional[datetime] = None
        
        self.logger.info(f"SteeringManager initialized for {project_root}")
    
    def load_rules(self, force_reload: bool = False) -> List[SteeringRule]:
        """Load all steering rules from files.
        
        Args:
            force_reload: Force reload even if cached
            
        Returns:
            List of all steering rules
        """
        # Return cached if available and not forced
        if not force_reload and self._rules is not None:
            return self._rules
        
        self.logger.info("Loading steering rules...")
        rules = []
        
        # Create steering directory if it doesn't exist
        self.steering_dir.mkdir(parents=True, exist_ok=True)
        
        # Load from steering directory
        if self.steering_dir.exists():
            rules.extend(self.parser.parse_steering_directory(str(self.steering_dir)))
        
        # Load from AGENTS.md if it exists
        agents_md_path = self.project_root / 'AGENTS.md'
        if agents_md_path.exists():
            rules.extend(self.parser.parse_agents_md(str(agents_md_path)))
        
        # Load from global steering (optional)
        global_steering = Path.home() / '.kiro' / 'steering'
        if global_steering.exists():
            global_rules = self.parser.parse_steering_directory(str(global_steering))
            # Mark as global
            for rule in global_rules:
                rule.id = f"global-{rule.id}"
            rules.extend(global_rules)
        
        self._rules = rules
        self._last_load_time = datetime.now()
        
        self.logger.info(f"Loaded {len(rules)} total steering rules")
        return rules
    
    def apply_steering(
        self,
        context: SteeringContext,
        min_confidence: float = 0.5,
        group_by_priority: bool = True
    ) -> SteeringResult:
        """Apply steering rules to a context.
        
        This is the main API method. It:
        1. Loads rules (if not cached)
        2. Matches rules against context
        3. Injects matched rules into instructions
        
        Args:
            context: Context to apply steering to
            min_confidence: Minimum confidence for rules
            group_by_priority: Group instructions by priority
            
        Returns:
            SteeringResult with matched rules and injected instructions
        """
        start_time = datetime.now()
        
        # Load rules
        rules = self.load_rules()
        
        # Match rules
        matches = self.matcher.match_rules(rules, context)
        
        # Filter by confidence
        matches = self.matcher.filter_by_confidence(matches, min_confidence)
        
        # Deduplicate
        matches = self.matcher.deduplicate_matches(matches)
        
        # Calculate execution time
        elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
        
        # Create result
        result = self.injector.create_steering_result(
            matches=matches,
            total_rules_checked=len(rules),
            execution_time_ms=elapsed_ms,
            deduplicate=True,
            group_by_priority=group_by_priority
        )
        
        self.logger.info(
            f"Applied steering: {len(matches)} rules matched in {elapsed_ms:.2f}ms"
        )
        
        return result
    
    def apply_to_prompt(
        self,
        prompt: str,
        files: Optional[List[str]] = None,
        task_type: Optional[str] = None,
        language: Optional[str] = None,
        position: str = "prepend"
    ) -> tuple[str, SteeringResult]:
        """Apply steering to a prompt and return enhanced prompt.
        
        Args:
            prompt: Original user prompt
            files: Files being operated on
            task_type: Type of task
            language: Programming language
            position: Where to inject ("prepend" or "append")
            
        Returns:
            Tuple of (enhanced_prompt, steering_result)
        """
        # Build context
        context = SteeringContext(
            prompt=prompt,
            files=files or [],
            task_type=task_type,
            language=language
        )
        
        # Apply steering
        result = self.apply_steering(context)
        
        # Inject into prompt
        if position == "prepend":
            enhanced_prompt = self.injector.format_for_user_prompt(
                result.injected_instructions,
                prompt
            )
        else:
            enhanced_prompt = f"{prompt}\n\n{result.injected_instructions}"
        
        return enhanced_prompt, result
    
    def get_rules_for_file(self, file_path: str) -> List[SteeringRule]:
        """Get all rules that apply to a specific file.
        
        Args:
            file_path: Path to file
            
        Returns:
            List of applicable rules
        """
        rules = self.load_rules()
        return [rule for rule in rules if rule.matches_file(file_path)]
    
    def get_rule_by_id(self, rule_id: str) -> Optional[SteeringRule]:
        """Get a specific rule by ID.
        
        Args:
            rule_id: Rule identifier
            
        Returns:
            Rule if found, None otherwise
        """
        rules = self.load_rules()
        for rule in rules:
            if rule.id == rule_id:
                return rule
        return None
    
    def add_rule(self, rule: SteeringRule, file_name: Optional[str] = None) -> bool:
        """Add a new steering rule.
        
        Args:
            rule: Rule to add
            file_name: Which steering file to add it to
            
        Returns:
            True if successful
        """
        try:
            # Determine target file
            if file_name:
                target_file = self.steering_dir / file_name
            else:
                target_file = self.steering_dir / 'custom_rules.yaml'
            
            # Load existing rules from file if it exists
            import yaml
            
            if target_file.exists():
                with open(target_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f) or {}
            else:
                data = {
                    'name': 'Custom Steering Rules',
                    'description': 'User-defined steering rules',
                    'rules': []
                }
            
            # Add new rule
            rule_dict = {
                'id': rule.id,
                'name': rule.name,
                'description': rule.description,
                'instructions': rule.instructions,
                'priority': rule.priority.value,
                'condition': rule.condition.value,
            }
            
            if rule.pattern:
                rule_dict['pattern'] = rule.pattern
            if rule.keywords:
                rule_dict['keywords'] = rule.keywords
            if rule.file_types:
                rule_dict['file_types'] = rule.file_types
            if rule.task_types:
                rule_dict['task_types'] = rule.task_types
            if rule.exclude_patterns:
                rule_dict['exclude_patterns'] = rule.exclude_patterns
            
            data['rules'].append(rule_dict)
            
            # Write back
            target_file.parent.mkdir(parents=True, exist_ok=True)
            with open(target_file, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, default_flow_style=False, sort_keys=False)
            
            # Invalidate cache
            self._rules = None
            
            self.logger.info(f"Added rule {rule.id} to {target_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to add rule: {e}")
            return False
    
    def remove_rule(self, rule_id: str) -> bool:
        """Remove a steering rule.
        
        Args:
            rule_id: ID of rule to remove
            
        Returns:
            True if successful
        """
        try:
            # Find which file contains this rule
            for yaml_file in self.steering_dir.glob('*.yaml'):
                rules_modified = False
                
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                
                if not data or 'rules' not in data:
                    continue
                
                # Remove rule if found
                original_count = len(data['rules'])
                data['rules'] = [r for r in data['rules'] if r.get('id') != rule_id]
                
                if len(data['rules']) < original_count:
                    rules_modified = True
                    
                    # Write back
                    with open(yaml_file, 'w', encoding='utf-8') as f:
                        yaml.dump(data, f, default_flow_style=False, sort_keys=False)
                    
                    # Invalidate cache
                    self._rules = None
                    
                    self.logger.info(f"Removed rule {rule_id} from {yaml_file}")
                    return True
            
            self.logger.warning(f"Rule {rule_id} not found")
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to remove rule: {e}")
            return False
    
    def disable_rule(self, rule_id: str) -> bool:
        """Disable a steering rule without removing it.
        
        Args:
            rule_id: ID of rule to disable
            
        Returns:
            True if successful
        """
        return self._toggle_rule(rule_id, enabled=False)
    
    def enable_rule(self, rule_id: str) -> bool:
        """Enable a previously disabled rule.
        
        Args:
            rule_id: ID of rule to enable
            
        Returns:
            True if successful
        """
        return self._toggle_rule(rule_id, enabled=True)
    
    def _toggle_rule(self, rule_id: str, enabled: bool) -> bool:
        """Toggle rule enabled state."""
        try:
            import yaml
            
            for yaml_file in self.steering_dir.glob('*.yaml'):
                with open(yaml_file, 'r', encoding='utf-8') as f:
                    data = yaml.safe_load(f)
                
                if not data or 'rules' not in data:
                    continue
                
                # Find and toggle rule
                modified = False
                for rule in data['rules']:
                    if rule.get('id') == rule_id:
                        rule['enabled'] = enabled
                        modified = True
                        break
                
                if modified:
                    with open(yaml_file, 'w', encoding='utf-8') as f:
                        yaml.dump(data, f, default_flow_style=False, sort_keys=False)
                    
                    self._rules = None
                    action = "enabled" if enabled else "disabled"
                    self.logger.info(f"{action.capitalize()} rule {rule_id}")
                    return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to toggle rule: {e}")
            return False
    
    def list_rules(
        self,
        enabled_only: bool = False,
        by_priority: bool = False
    ) -> List[SteeringRule]:
        """List all steering rules.
        
        Args:
            enabled_only: Only return enabled rules
            by_priority: Sort by priority
            
        Returns:
            List of steering rules
        """
        rules = self.load_rules()
        
        if enabled_only:
            rules = [r for r in rules if r.enabled]
        
        if by_priority:
            priority_order = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
            rules.sort(
                key=lambda r: priority_order.get(r.priority.value, 0),
                reverse=True
            )
        
        return rules
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics about steering rules.
        
        Returns:
            Dictionary with statistics
        """
        rules = self.load_rules()
        
        by_priority = {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}
        by_condition = {}
        by_source = {}
        
        for rule in rules:
            by_priority[rule.priority.value] += 1
            
            condition = rule.condition.value
            by_condition[condition] = by_condition.get(condition, 0) + 1
            
            source = rule.source_file or 'unknown'
            source_name = Path(source).name if source != 'unknown' else source
            by_source[source_name] = by_source.get(source_name, 0) + 1
        
        return {
            'total_rules': len(rules),
            'enabled_rules': len([r for r in rules if r.enabled]),
            'disabled_rules': len([r for r in rules if not r.enabled]),
            'by_priority': by_priority,
            'by_condition': by_condition,
            'by_source': by_source,
            'last_load_time': self._last_load_time.isoformat() if self._last_load_time else None
        }
    
    def test_rule_match(
        self,
        prompt: str,
        files: Optional[List[str]] = None
    ) -> List[RuleMatch]:
        """Test which rules would match a given prompt and files.
        
        Useful for debugging and understanding which rules apply.
        
        Args:
            prompt: Test prompt
            files: Test files
            
        Returns:
            List of matched rules
        """
        context = SteeringContext(
            prompt=prompt,
            files=files or []
        )
        
        rules = self.load_rules()
        matches = self.matcher.match_rules(rules, context)
        
        return matches
    
    def create_example_files(self):
        """Create example steering files for reference."""
        # Create example YAML
        example_yaml = self.steering_dir / 'example.yaml'
        self.parser.create_example_steering_file(str(example_yaml))
        
        # Create example AGENTS.md
        example_agents_md = self.project_root / 'AGENTS.md.example'
        with open(example_agents_md, 'w', encoding='utf-8') as f:
            f.write("""# Project Conventions

## API Development
- Use Django REST Framework for all APIs
- Follow RESTful conventions (GET, POST, PUT, DELETE)
- Include authentication on all endpoints
- Write OpenAPI/Swagger documentation

## Testing Standards
- Use pytest for all tests
- Aim for 80%+ code coverage
- Write unit tests for all public functions
- Include integration tests for critical paths

## Code Style
- Follow PEP 8 for Python code
- Use type hints for all function parameters
- Write docstrings for all public APIs
- Keep functions under 50 lines when possible

## Security
- Never hardcode secrets or API keys
- Use environment variables for configuration
- Validate all user input
- Escape output to prevent XSS
""")
        
        self.logger.info(f"Created example files in {self.steering_dir}")
