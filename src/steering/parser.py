"""Parser for steering files and AGENTS.md."""

import os
import re
import yaml
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional

from .models import (
    SteeringRule,
    RulePriority,
    MatchCondition,
    AgentsMdSection
)


class SteeringParser:
    """Parses steering files from various formats.
    
    Supports:
    - YAML steering files (.yaml, .yml)
    - AGENTS.md files (Markdown format)
    - JSON steering files (.json)
    """
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize parser.
        
        Args:
            logger: Optional logger
        """
        self.logger = logger or logging.getLogger(__name__)
    
    def parse_steering_directory(self, directory: str) -> List[SteeringRule]:
        """Parse all steering files in a directory.
        
        Args:
            directory: Path to .kiro/steering/ directory
            
        Returns:
            List of parsed steering rules
        """
        rules = []
        directory_path = Path(directory)
        
        if not directory_path.exists():
            self.logger.debug(f"Steering directory does not exist: {directory}")
            return rules
        
        # Parse YAML files
        for yaml_file in directory_path.glob('*.yaml'):
            try:
                rules.extend(self.parse_yaml_file(str(yaml_file)))
            except Exception as e:
                self.logger.error(f"Failed to parse {yaml_file}: {e}")
        
        for yml_file in directory_path.glob('*.yml'):
            try:
                rules.extend(self.parse_yaml_file(str(yml_file)))
            except Exception as e:
                self.logger.error(f"Failed to parse {yml_file}: {e}")
        
        self.logger.info(f"Loaded {len(rules)} steering rules from {directory}")
        return rules
    
    def parse_yaml_file(self, file_path: str) -> List[SteeringRule]:
        """Parse a YAML steering file.
        
        YAML format:
        ```yaml
        name: "API Standards"
        description: "Standards for API development"
        priority: high
        
        rules:
          - id: api-rest-framework
            name: "Use REST Framework"
            condition: keyword
            keywords: ["api", "endpoint"]
            instructions: |
              - Use Django REST Framework for all APIs
              - Follow RESTful conventions
              - Include authentication on all endpoints
        
          - id: api-documentation
            name: "API Documentation"
            condition: file_pattern
            pattern: "*/api/*.py"
            instructions: |
              - Write OpenAPI/Swagger documentation
              - Include request/response examples
        ```
        """
        rules = []
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        if not data or 'rules' not in data:
            self.logger.warning(f"No rules found in {file_path}")
            return rules
        
        # Get file-level metadata
        file_name = data.get('name', Path(file_path).stem)
        file_description = data.get('description', '')
        default_priority = data.get('priority', 'medium')
        
        for rule_data in data.get('rules', []):
            try:
                rule = self._parse_rule_dict(
                    rule_data,
                    source_file=file_path,
                    default_priority=default_priority
                )
                rules.append(rule)
            except Exception as e:
                self.logger.error(f"Failed to parse rule in {file_path}: {e}")
        
        return rules
    
    def _parse_rule_dict(
        self,
        data: Dict[str, Any],
        source_file: str,
        default_priority: str = 'medium'
    ) -> SteeringRule:
        """Parse a single rule from a dictionary."""
        # Required fields
        rule_id = data.get('id')
        if not rule_id:
            raise ValueError("Rule must have an 'id' field")
        
        name = data.get('name', rule_id)
        instructions = data.get('instructions', '')
        
        if not instructions:
            raise ValueError(f"Rule {rule_id} must have 'instructions'")
        
        # Parse condition
        condition_str = data.get('condition', 'always')
        condition = MatchCondition[condition_str.upper()] if condition_str.upper() in MatchCondition.__members__ else MatchCondition.ALWAYS
        
        # Parse priority
        priority_str = data.get('priority', default_priority)
        priority = RulePriority[priority_str.upper()] if priority_str.upper() in RulePriority.__members__ else RulePriority.MEDIUM
        
        return SteeringRule(
            id=rule_id,
            name=name,
            description=data.get('description', ''),
            instructions=instructions,
            priority=priority,
            condition=condition,
            pattern=data.get('pattern'),
            keywords=data.get('keywords', []),
            file_types=data.get('file_types', []),
            task_types=data.get('task_types', []),
            exclude_patterns=data.get('exclude_patterns', []),
            source_file=source_file,
            enabled=data.get('enabled', True)
        )
    
    def parse_agents_md(self, file_path: str) -> List[SteeringRule]:
        """Parse AGENTS.md file into steering rules.
        
        AGENTS.md format is a Markdown file with sections describing
        project conventions. Each heading becomes a potential rule.
        
        Example:
        ```markdown
        # Project Conventions
        
        ## API Development
        - Use Django REST Framework
        - All endpoints require authentication
        
        ## Testing
        - Use pytest for all tests
        - Aim for 80%+ coverage
        ```
        """
        if not os.path.exists(file_path):
            self.logger.debug(f"AGENTS.md not found: {file_path}")
            return []
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        sections = self._parse_markdown_sections(content)
        
        rules = []
        for i, section in enumerate(sections):
            rule_id = f"agents-md-{i+1:03d}"
            rule = section.to_steering_rule(rule_id)
            rules.append(rule)
        
        self.logger.info(f"Loaded {len(rules)} rules from AGENTS.md")
        return rules
    
    def _parse_markdown_sections(self, content: str) -> List[AgentsMdSection]:
        """Parse Markdown content into sections."""
        sections = []
        lines = content.split('\n')
        
        current_section = None
        current_content_lines = []
        
        for line in lines:
            # Check if this is a heading
            heading_match = re.match(r'^(#{1,6})\s+(.+)$', line)
            
            if heading_match:
                # Save previous section
                if current_section:
                    current_section.content = '\n'.join(current_content_lines).strip()
                    if current_section.content:  # Only add non-empty sections
                        sections.append(current_section)
                
                # Start new section
                level = len(heading_match.group(1))
                title = heading_match.group(2).strip()
                current_section = AgentsMdSection(
                    title=title,
                    content='',
                    level=level
                )
                current_content_lines = []
            elif current_section:
                # Add line to current section
                current_content_lines.append(line)
        
        # Add last section
        if current_section:
            current_section.content = '\n'.join(current_content_lines).strip()
            if current_section.content:
                sections.append(current_section)
        
        return sections
    
    def create_example_steering_file(self, output_path: str):
        """Create an example steering file for reference.
        
        Args:
            output_path: Where to write the example file
        """
        example = {
            'name': 'Example Steering Rules',
            'description': 'Template showing steering rule formats',
            'priority': 'medium',
            'rules': [
                {
                    'id': 'always-use-typing',
                    'name': 'Use Type Hints',
                    'description': 'Enforce Python type hints',
                    'condition': 'file_type',
                    'file_types': ['.py'],
                    'priority': 'high',
                    'instructions': '''
- Always use type hints for function parameters and return values
- Use from typing import List, Dict, Optional as needed
- Document complex types with TypedDict or dataclasses
                    '''.strip()
                },
                {
                    'id': 'api-rest-standards',
                    'name': 'REST API Standards',
                    'description': 'Standards for API development',
                    'condition': 'keyword',
                    'keywords': ['api', 'endpoint', 'route'],
                    'priority': 'high',
                    'instructions': '''
- Use Django REST Framework for all APIs
- Follow RESTful conventions (GET, POST, PUT, DELETE)
- Include authentication on all endpoints
- Write OpenAPI documentation
- Return appropriate HTTP status codes
                    '''.strip()
                },
                {
                    'id': 'test-coverage',
                    'name': 'Test Coverage Requirements',
                    'description': 'Testing standards',
                    'condition': 'file_pattern',
                    'pattern': '.*test.*\\.py$',
                    'priority': 'medium',
                    'instructions': '''
- Use pytest for all tests
- Aim for 80%+ code coverage
- Write unit tests for all public functions
- Include integration tests for critical paths
- Use fixtures for common test data
                    '''.strip()
                },
                {
                    'id': 'no-production-secrets',
                    'name': 'Never Hardcode Secrets',
                    'description': 'Security rule for production code',
                    'condition': 'always',
                    'priority': 'critical',
                    'instructions': '''
- NEVER hardcode API keys, passwords, or secrets
- Use environment variables for all secrets
- Document required environment variables in README
- Use .env.example for reference
                    '''.strip()
                }
            ]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            yaml.dump(example, f, default_flow_style=False, sort_keys=False)
        
        self.logger.info(f"Created example steering file: {output_path}")
