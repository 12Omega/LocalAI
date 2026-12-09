# Steering System Documentation

## Overview

The Steering System provides persistent project-specific instructions that guide AI behavior across all sessions. Think of it as "project memory" - rules and conventions that the AI automatically follows.

**Key Benefits**:
- ✅ **Consistent AI behavior** across sessions
- ✅ **Project-specific conventions** automatically enforced
- ✅ **No need to repeat** the same instructions every time
- ✅ **Team-wide standards** easily shared
- ✅ **Context-aware** rules apply only when relevant

---

## Quick Start

### 1. Initialize Steering

```bash
# Create example files
python -m src.steering_cli init

# This creates:
# - .kiro/steering/example.yaml
# - AGENTS.md.example
```

### 2. Create Your First Rule

```bash
# Edit .kiro/steering/example.yaml or create a new file
nano .kiro/steering/my_rules.yaml
```

Example rule:
```yaml
name: "My Project Rules"
description: "Custom rules for my project"

rules:
  - id: use-type-hints
    name: "Always Use Type Hints"
    priority: high
    condition: file_type
    file_types: [".py"]
    instructions: |
      - Use type hints for all function parameters
      - Use return type annotations
      - Import types from typing module
```

### 3. Test Your Rules

```bash
# Test which rules match a prompt
python -m src.steering_cli test "Create a Python function to calculate fibonacci"

# List all rules
python -m src.steering_cli list
```

### 4. Use in Code

```python
from src.steering.manager import SteeringManager
from src.steering.models import SteeringContext

# Initialize
manager = SteeringManager(project_root='.')

# Apply steering to a prompt
context = SteeringContext(
    prompt="Add authentication to the API",
    files=["src/api/views.py"],
    task_type="modify"
)

result = manager.apply_steering(context)

# Use injected instructions
enhanced_prompt = result.injected_instructions + "\n\n" + original_prompt
```

---

## Concepts

### Steering Rules

A **steering rule** is a guideline that the AI should follow. It consists of:

- **ID**: Unique identifier (`api-standards`)
- **Name**: Human-readable name ("API Standards")
- **Instructions**: The actual guidance for the AI
- **Priority**: How important this rule is (low/medium/high/critical)
- **Condition**: When this rule applies (always/file-pattern/keyword/etc.)
- **Matching criteria**: Patterns, keywords, file types, etc.

### Steering Context

A **steering context** represents the current situation:

- **Prompt**: What the user asked for
- **Files**: Files being operated on
- **Task type**: create, modify, test, etc.
- **Language**: Programming language
- **Framework**: Framework being used

The matcher evaluates rules against context to determine which apply.

### Rule Matching

Rules can match based on:

1. **Always**: Apply to all tasks
2. **File Pattern**: Regex pattern matching file paths
3. **File Type**: Match file extensions
4. **Keyword**: Match keywords in the prompt
5. **Context**: Match based on task type, language, etc.

---

## Rule Formats

### YAML Format

The primary format for steering files:

```yaml
name: "Project Rules"
description: "Rules for this project"
priority: high  # Default priority for rules in this file

rules:
  - id: rule-id-1
    name: "Rule Name"
    description: "What this rule does"
    priority: high  # Overrides file-level default
    condition: keyword
    keywords: ["api", "endpoint"]
    instructions: |
      - Instruction 1
      - Instruction 2
  
  - id: rule-id-2
    name: "Another Rule"
    condition: file_pattern
    pattern: ".*test.*\\.py$"
    instructions: |
      - Test-specific instructions
```

### AGENTS.md Format

A special Markdown format for project conventions:

```markdown
# Project Conventions

## API Development
- Use Django REST Framework
- Follow RESTful conventions
- Include authentication

## Testing
- Use pytest
- Aim for 80%+ coverage
```

Each section becomes a steering rule automatically.

---

## Rule Conditions

### 1. Always Apply

```yaml
- id: no-secrets
  name: "Never Hardcode Secrets"
  condition: always
  priority: critical
  instructions: |
    - NEVER hardcode API keys or passwords
    - Use environment variables
```

### 2. File Pattern (Regex)

```yaml
- id: test-standards
  name: "Testing Standards"
  condition: file_pattern
  pattern: ".*test.*\\.py$"
  instructions: |
    - Use pytest fixtures
    - Test edge cases
```

### 3. File Type (Extensions)

```yaml
- id: python-style
  name: "Python Style Guide"
  condition: file_type
  file_types: [".py"]
  instructions: |
    - Follow PEP 8
    - Use type hints
```

### 4. Keyword

```yaml
- id: api-rules
  name: "API Rules"
  condition: keyword
  keywords: ["api", "endpoint", "route"]
  instructions: |
    - Use REST conventions
    - Add authentication
```

### 5. Context

```yaml
- id: test-task-rules
  name: "Rules for Test Tasks"
  condition: context
  task_types: ["test"]
  instructions: |
    - Write comprehensive tests
    - Include edge cases
```

---

## Priority Levels

### Critical

**Use for**: Absolute requirements, security rules

```yaml
priority: critical
```

Examples:
- Never hardcode secrets
- Always validate user input
- Required security measures

### High

**Use for**: Important standards, architectural decisions

```yaml
priority: high
```

Examples:
- Use specific framework (Django REST Framework)
- Follow architectural patterns
- Required code review items

### Medium (Default)

**Use for**: Standard conventions, style guides

```yaml
priority: medium
```

Examples:
- Code style preferences
- Documentation standards
- Testing conventions

### Low

**Use for**: Suggestions, nice-to-haves

```yaml
priority: low
```

Examples:
- Optimization suggestions
- Alternative approaches
- Nice-to-have improvements

---

## CLI Commands

### List Rules

```bash
# List all rules
python -m src.steering_cli list

# Only enabled rules
python -m src.steering_cli list --enabled-only

# Sort by priority
python -m src.steering_cli list --by-priority

# Verbose output
python -m src.steering_cli list -v
```

### Test Rules

```bash
# Test which rules match a prompt
python -m src.steering_cli test "Add authentication to API"

# Test with files
python -m src.steering_cli test "Fix bug in login" --files src/auth.py tests/test_auth.py

# Show what would be injected
python -m src.steering_cli test "Create API endpoint" --show-injection
```

### Add Rules

```bash
# Interactive rule creation
python -m src.steering_cli add

# Follow the prompts to create a new rule
```

### Manage Rules

```bash
# Show rule details
python -m src.steering_cli show rule-id

# Disable a rule
python -m src.steering_cli disable rule-id

# Enable a rule
python -m src.steering_cli enable rule-id

# Remove a rule
python -m src.steering_cli remove rule-id
```

### Validate

```bash
# Validate all steering files
python -m src.steering_cli validate

# Check for:
# - Syntax errors
# - Duplicate IDs
# - Invalid patterns
# - Empty instructions
```

---

## Integration

### With Spec Engine

```python
from src.specs.spec_manager import SpecManager
from src.steering.manager import SteeringManager

# Initialize both
spec_manager = SpecManager(...)
steering_manager = SteeringManager(project_root='.')

# When generating requirements
prompt = "Add user authentication"

# Apply steering
enhanced_prompt, steering_result = steering_manager.apply_to_prompt(
    prompt=prompt,
    task_type="create",
    language="python"
)

# Use enhanced prompt
spec = spec_manager.create_spec_from_prompt(enhanced_prompt)
```

### With Task Executor

```python
from src.core.task_executor import TaskExecutor
from src.steering.manager import SteeringManager

steering_manager = SteeringManager(project_root='.')

# Before executing task
original_task = "Create API endpoint for user registration"

# Apply steering
enhanced_task, result = steering_manager.apply_to_prompt(
    prompt=original_task,
    files=["src/api/views.py"],
    task_type="create"
)

# Execute with enhanced prompt
task_executor.execute_task(enhanced_task)
```

---

## Best Practices

### 1. Start with AGENTS.md

Create an `AGENTS.md` file at your project root:

```markdown
# Project Conventions

## Overview
Brief description of your project

## Code Style
- Language-specific style guides
- Naming conventions

## Architecture
- Key architectural decisions
- Patterns to follow

## Testing
- Testing standards
- Coverage requirements
```

### 2. Use Hierarchical Priority

- **Critical**: Security, data integrity
- **High**: Architecture, frameworks
- **Medium**: Style, conventions
- **Low**: Suggestions

### 3. Be Specific in Instructions

❌ Bad:
```yaml
instructions: "Write good tests"
```

✅ Good:
```yaml
instructions: |
  - Use pytest fixtures for test data
  - Test happy path and edge cases
  - Aim for 80%+ coverage
  - Include docstrings explaining what's tested
```

### 4. Use File Patterns for Specificity

```yaml
# Apply only to test files
pattern: ".*test.*\\.py$"

# Apply only to API files
pattern: ".*/api/.*\\.py$"

# Apply to all Python files
file_types: [".py"]
```

### 5. Test Your Rules

Always test rules before committing:

```bash
python -m src.steering_cli test "Your test prompt" --show-injection
```

### 6. Keep Rules Organized

Organize rules by domain:

```
.kiro/steering/
├── api_standards.yaml
├── testing_standards.yaml
├── security_rules.yaml
└── code_style.yaml
```

### 7. Document Why

Include rationale in descriptions:

```yaml
description: "Use JWT for stateless authentication (decided 2024-01)"
```

---

## Examples

### Example 1: API Standards

```yaml
name: "API Standards"
priority: high

rules:
  - id: rest-framework
    name: "Use Django REST Framework"
    condition: keyword
    keywords: ["api", "endpoint", "view"]
    instructions: |
      - Use Django REST Framework for all APIs
      - Use ViewSets for CRUD operations
      - Use Serializers for validation
      - Follow RESTful conventions:
        * GET for retrieving
        * POST for creating
        * PUT/PATCH for updating
        * DELETE for deleting
      - Include authentication on all endpoints
      - Write OpenAPI documentation
```

### Example 2: Testing Requirements

```yaml
name: "Testing Standards"
priority: high

rules:
  - id: pytest-standards
    name: "Pytest Standards"
    condition: file_pattern
    pattern: ".*test.*\\.py$"
    instructions: |
      - Use pytest, not unittest
      - Use fixtures for setup/teardown
      - Organize tests:
        * test_happy_path: Normal cases
        * test_edge_cases: Boundary conditions
        * test_errors: Error handling
      - Use parametrize for similar tests
      - Aim for 80%+ code coverage
      - Mock external dependencies
```

### Example 3: Security Rules

```yaml
name: "Security Rules"
priority: critical

rules:
  - id: no-secrets
    name: "No Hardcoded Secrets"
    condition: always
    instructions: |
      - NEVER hardcode secrets, API keys, or passwords
      - Use environment variables
      - Document required env vars in README
      - Use .env.example for reference
      
  - id: input-validation
    name: "Always Validate Input"
    condition: keyword
    keywords: ["input", "user", "request", "form"]
    instructions: |
      - Validate all user input
      - Use whitelist validation, not blacklist
      - Sanitize for SQL injection
      - Escape output for XSS
      - Use framework validators when available
```

---

## Troubleshooting

### Rules Not Matching

**Problem**: Rules don't match when you expect them to

**Solutions**:
1. Test explicitly: `python -m src.steering_cli test "your prompt"`
2. Check condition type matches your use case
3. Verify file patterns are correct regex
4. Check if rule is enabled
5. Verify priority threshold

### Too Many Rules Applied

**Problem**: Too many rules injected, prompt too long

**Solutions**:
1. Increase specificity of conditions
2. Use file patterns instead of "always"
3. Lower priority of less important rules
4. Set `max_instructions_length` in injector
5. Use `min_confidence` parameter

### Rule Conflicts

**Problem**: Two rules give contradictory instructions

**Solutions**:
1. Use priority to resolve (higher priority wins)
2. Make conditions more specific
3. Use `deduplicate` in injector
4. Disable one of the conflicting rules

### File Patterns Not Working

**Problem**: File pattern doesn't match expected files

**Solutions**:
1. Test regex pattern: `python -m src.steering_cli test "prompt" --files yourfile.py`
2. Use online regex tester
3. Remember to escape special characters
4. Use `.*` for any characters
5. Test with actual file paths from your project

---

## Advanced Usage

### Custom Confidence Scoring

Modify `matcher.py` to adjust confidence scores:

```python
def _calculate_confidence(self, rule, context):
    # Custom logic for your project
    if rule.id == 'critical-rule' and context.task_type == 'production':
        return (1.0, "critical_production", None)
    # ...
```

### Dynamic Rule Loading

Load rules from external sources:

```python
class CustomSteeringManager(SteeringManager):
    def load_rules(self, force_reload=False):
        rules = super().load_rules(force_reload)
        
        # Load from API
        api_rules = fetch_rules_from_api()
        rules.extend(api_rules)
        
        return rules
```

### Context Enrichment

Add custom context information:

```python
context = SteeringContext(
    prompt=prompt,
    files=files,
    task_type="create"
)

# Add custom tags
context.add_tag("urgent")
context.add_tag("customer-facing")

# Custom context fields
context.metadata = {"team": "backend", "sprint": 42}
```

---

## API Reference

See inline documentation in:
- `src/steering/models.py` - Data models
- `src/steering/parser.py` - File parsing
- `src/steering/matcher.py` - Rule matching
- `src/steering/injector.py` - Prompt injection
- `src/steering/manager.py` - High-level API

---

## Related Documentation

- **Spec Engine**: `docs/spec_engine.md`
- **Quick Start**: `SPEC_ENGINE_QUICKSTART.md`
- **Roadmap**: `KIRO_FEATURES_ROADMAP.md`
