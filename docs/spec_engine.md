# Spec Engine Documentation

## Overview

The Spec Engine implements Kiro's signature spec-driven development workflow:

```
Prompt → Requirements → Design → Tasks → Implementation → Testing → Verification
```

This structured approach transforms vague ideas into working, tested code with full traceability.

## Why Spec-Driven Development?

Traditional AI coding tools take a prompt and immediately start coding. This works for simple tasks but fails for complex features:

- ❌ Unclear requirements lead to wrong implementations
- ❌ No design means poor architecture decisions
- ❌ Lack of planning causes rework
- ❌ No verification means bugs slip through

Spec-driven development solves these problems:

- ✅ **Requirements** ensure everyone agrees on what to build
- ✅ **Design** makes architecture decisions explicit
- ✅ **Tasks** break work into manageable pieces
- ✅ **Verification** proves the implementation is correct

## Architecture

The Spec Engine consists of several components:

```
┌─────────────────────────────────────────────────────────────┐
│                      SpecManager                             │
│              (Orchestrates the workflow)                     │
└──────────────┬──────────────────────────────────────────────┘
               │
     ┌─────────┼────────────────────┬──────────────┐
     │         │                     │              │
     ▼         ▼                     ▼              ▼
┌──────────┐ ┌──────────┐    ┌──────────┐   ┌──────────┐
│ Requirements│ Design    │    │  Task    │   │   Spec   │
│ Generator   │ Generator │    │ Planner  │   │ Executor │
└──────────┘ └──────────┘    └──────────┘   └──────────┘
     │         │                     │              │
     └─────────┴─────────────────────┴──────────────┘
                         │
                         ▼
                  ┌──────────────┐
                  │   LLM        │
                  │ (Local)      │
                  └──────────────┘
```

### Components

1. **SpecManager**: High-level orchestrator that runs the full workflow
2. **RequirementsGenerator**: Generates structured requirements from prompts using EARS notation
3. **DesignGenerator**: Creates technical designs from requirements
4. **TaskPlanner**: Decomposes designs into executable tasks with dependencies
5. **SpecExecutor**: Executes tasks sequentially or in parallel

## Usage

### Quick Start

```python
from src.specs.spec_manager import SpecManager

# Initialize (normally done in main.py)
spec_manager = initialize_system()

# Create and execute a spec
spec = spec_manager.create_and_execute_spec(
    prompt="Add user authentication with JWT tokens",
    parallel_execution=True
)

print(f"Status: {spec.status}")
print(f"Tasks completed: {spec.get_progress()['completed']}")
```

### CLI Usage

```bash
# Create a spec (planning only)
python -m src.specs_cli create "Add user authentication with JWT tokens"

# Create and execute immediately
python -m src.specs_cli run "Add user authentication with JWT tokens"

# Execute existing spec
python -m src.specs_cli execute SPEC-20241104_143022

# List all specs
python -m src.specs_cli list

# Show spec details
python -m src.specs_cli show SPEC-20241104_143022

# Validate spec quality
python -m src.specs_cli validate SPEC-20241104_143022
```

### Programmatic Usage

```python
# Step-by-step control
spec = spec_manager.create_spec_from_prompt(
    prompt="Add user authentication",
    parallel_execution=True
)

# Review requirements
for req in spec.requirements:
    print(f"{req.id}: {req.description}")

# Review design
print(spec.design.to_markdown())

# Review tasks
for task in spec.tasks:
    print(f"{task.id}: {task.title} ({task.estimated_complexity})")

# Execute when ready
spec = spec_manager.execute_spec(spec.id)
```

## Workflow Details

### Step 1: Requirements Generation

**Input**: Natural language prompt

**Output**: Structured requirements following EARS notation

**EARS Templates**:
- **Ubiquitous**: "The system shall <action>"
- **Event-driven**: "When <trigger> the system shall <action>"
- **State-driven**: "While <state> the system shall <action>"
- **Optional**: "Where <feature> the system shall <action>"
- **Unwanted**: "If <unwanted condition> the system shall <action>"

**Example**:

Prompt:
```
Add user authentication with JWT tokens
```

Generated Requirements:
```
REQ-001: The system shall authenticate users using JWT tokens
  Priority: high
  Acceptance Criteria:
    - Users can log in with username/password
    - System generates JWT token on successful login
    - Token expires after 1 hour
    - Token includes user ID and role

REQ-002: When a user logs in, the system shall validate credentials
  Priority: high
  Acceptance Criteria:
    - Invalid credentials return 401 error
    - Valid credentials return JWT token
    - Failed attempts are logged

REQ-003: The system shall protect endpoints with JWT validation
  Priority: high
  Acceptance Criteria:
    - Requests without token return 401
    - Requests with invalid token return 401
    - Requests with valid token proceed
```

### Step 2: Design Generation

**Input**: Requirements

**Output**: Technical design document

**Includes**:
- Architecture overview
- Component breakdown
- Data models
- API definitions
- Technology choices
- Design decisions with rationale

**Example**:

```markdown
# Design: User Authentication System

## Architecture
JWT-based authentication using industry-standard patterns.

## Components

### AuthenticationService
- Responsibilities: Credential validation, token generation
- Dependencies: UserRepository, JWTService

### JWTService
- Responsibilities: Token creation, validation, refresh
- Dependencies: Cryptography library

### AuthenticationMiddleware
- Responsibilities: Request interception, token validation
- Dependencies: JWTService

## Data Models

```python
class User:
    id: int
    username: str
    password_hash: str
    role: str
    created_at: datetime

class Token:
    access_token: str
    token_type: str
    expires_in: int
```

## APIs

### POST /auth/login
Request: { username: str, password: str }
Response: { access_token: str, token_type: "Bearer", expires_in: 3600 }

### POST /auth/refresh
Request: { refresh_token: str }
Response: { access_token: str, ... }

## Design Decisions

1. **Use JWT instead of session tokens**
   - Rationale: Stateless, scalable, works across services
   - Tradeoff: Cannot revoke individual tokens easily

2. **1-hour token expiration**
   - Rationale: Balance security and user convenience
   - Tradeoff: Users need to refresh more often
```

### Step 3: Task Planning

**Input**: Design document, requirements

**Output**: Ordered list of implementation tasks

**Task Properties**:
- Clear description
- Files to modify
- Dependencies on other tasks
- Complexity estimate
- Acceptance criteria
- Type (create, modify, test, refactor, document)

**Example**:

```
TASK-001: Create User data model
  Type: create
  Files: src/models/user.py
  Complexity: simple
  Dependencies: none

TASK-002: Create JWT service
  Type: create
  Files: src/services/jwt_service.py
  Complexity: medium
  Dependencies: none

TASK-003: Create AuthenticationService
  Type: create
  Files: src/services/auth_service.py
  Complexity: medium
  Dependencies: TASK-001, TASK-002

TASK-004: Create /auth/login endpoint
  Type: create
  Files: src/routes/auth.py
  Complexity: medium
  Dependencies: TASK-003

TASK-005: Create authentication middleware
  Type: create
  Files: src/middleware/auth.py
  Complexity: medium
  Dependencies: TASK-002

TASK-006: Write unit tests
  Type: test
  Files: tests/test_auth.py
  Complexity: medium
  Dependencies: TASK-003, TASK-004, TASK-005

TASK-007: Write integration tests
  Type: test
  Files: tests/integration/test_auth_flow.py
  Complexity: complex
  Dependencies: TASK-004, TASK-005
```

### Step 4: Execution

**Sequential Mode**: Tasks execute in order, one at a time

**Parallel Mode**: Independent tasks execute simultaneously

The executor identifies "parallel groups" - sets of tasks with no dependencies on each other:

```
Group 1 (parallel):  TASK-001, TASK-002
Group 2 (parallel):  TASK-003
Group 3 (parallel):  TASK-004, TASK-005
Group 4 (parallel):  TASK-006, TASK-007
```

**Execution Flow**:
1. Check task dependencies
2. Execute task via TaskExecutor
3. Collect results and logs
4. Update task status
5. Move to next task/group

### Step 5: Verification

**After all tasks complete**:
1. Run all tests
2. Verify each requirement's acceptance criteria
3. Generate verification report
4. Set spec status (completed/failed)

## Data Models

### Spec

The top-level container for the entire workflow:

```python
@dataclass
class Spec:
    id: str
    name: str
    description: str
    
    requirements: List[Requirement]
    design: Optional[DesignDocument]
    tasks: List[ImplementationTask]
    verification_results: List[VerificationResult]
    
    status: SpecStatus
    files_modified: List[str]
    execution_log: List[str]
    
    parallel_execution: bool
```

### Requirement

A single requirement following EARS notation:

```python
@dataclass
class Requirement:
    id: str
    type: RequirementType
    description: str
    rationale: str
    acceptance_criteria: List[str]
    priority: str
    dependencies: List[str]
```

### DesignDocument

Technical design with architecture and components:

```python
@dataclass
class DesignDocument:
    title: str
    overview: str
    architecture: str
    components: List[Dict]
    data_models: List[Dict]
    apis: List[Dict]
    technologies: List[str]
    design_decisions: List[Dict]
```

### ImplementationTask

An executable implementation task:

```python
@dataclass
class ImplementationTask:
    id: str
    title: str
    description: str
    type: str  # create, modify, test, refactor
    files_to_modify: List[str]
    estimated_complexity: str
    dependencies: List[str]
    requirements: List[str]
    acceptance_criteria: List[str]
    status: TaskStatus
```

## Storage

Specs are saved in `.specs/` directory:

```
.specs/
├── SPEC-20241104_143022.json    # Machine-readable
├── SPEC-20241104_143022.md      # Human-readable
├── SPEC-20241104_150315.json
└── SPEC-20241104_150315.md
```

**JSON format**: Complete spec data for loading/resuming

**Markdown format**: Human-readable report for review

## Best Practices

### 1. Write Clear Prompts

Good:
```
Add user authentication with JWT tokens. Users should be able to log in
with username/password and receive a token. Protected endpoints should
require valid tokens.
```

Bad:
```
Add auth
```

### 2. Review Before Executing

```python
# Create spec but don't execute yet
spec = spec_manager.create_spec_from_prompt(prompt)

# Review requirements
print(spec.to_markdown())

# Execute when satisfied
spec = spec_manager.execute_spec(spec.id)
```

### 3. Use Parallel Execution for Large Features

```python
spec = spec_manager.create_and_execute_spec(
    prompt="...",
    parallel_execution=True  # Enable parallel tasks
)
```

### 4. Validate Spec Quality

```bash
python -m src.specs_cli validate SPEC-20241104_143022
```

### 5. Provide Project Context

The spec engine automatically uses:
- Existing file structure
- Project languages/frameworks
- Code patterns

Ensure your project has:
- Clear file organization
- Consistent naming
- Existing code to follow

## Troubleshooting

### Requirements too vague

**Problem**: Generated requirements lack detail

**Solution**: Provide more context in prompt:
```
Add user authentication with JWT tokens. Requirements:
- Support username/password login
- Token expiration: 1 hour
- Include user role in token
- Protect all /api/* endpoints
```

### Design doesn't match project

**Problem**: Design uses different patterns than existing code

**Solution**: Ensure ContextManager is analyzing your project correctly. Check logs for project detection.

### Tasks in wrong order

**Problem**: Task dependencies cause incorrect ordering

**Solution**: The planner uses topological sort. If tasks are out of order, the LLM may have generated incorrect dependencies. Try regenerating the spec.

### Execution fails

**Problem**: Task execution errors

**Solution**: 
1. Check execution logs in spec JSON
2. Run validation: `python -m src.specs_cli validate SPEC-ID`
3. Execute individual tasks for debugging
4. Check LLM configuration and connectivity

## Limitations

Current implementation:

- **No human-in-the-loop**: Requirements and design are auto-generated without approval steps
- **Simplified verification**: Runs tests but doesn't deeply verify acceptance criteria
- **No spec refinement UI**: Must edit JSON manually to refine
- **Limited design patterns**: Relies on LLM knowledge of patterns

Future enhancements:

- **Interactive approval**: Review and approve requirements/design before implementation
- **Quick Spec mode**: Lighter-weight version for simple features
- **Bugfix Specs**: Specialized workflow for bugs
- **Design templates**: Reusable design patterns
- **Better verification**: Property-based testing, formal verification

## Examples

See `examples/specs/` for complete examples:

- `user_authentication.md`: Authentication system
- `api_rate_limiting.md`: Rate limiting middleware
- `database_migrations.md`: Migration system
- `websocket_chat.md`: Real-time chat

## API Reference

### SpecManager

**Methods**:

- `create_spec_from_prompt(prompt, name, parallel_execution)` - Create spec from prompt
- `execute_spec(spec_id, auto_execute)` - Execute spec tasks
- `create_and_execute_spec(prompt, name, parallel_execution, auto_execute)` - Full workflow
- `save_spec(spec)` - Save spec to disk
- `load_spec(spec_id)` - Load spec from disk
- `list_specs()` - List all specs

### RequirementsGenerator

**Methods**:

- `generate_requirements(feature_description, project_context, existing_requirements)` - Generate requirements
- `refine_requirements(requirements, feedback)` - Refine based on feedback
- `validate_requirements(requirements)` - Validate quality

### DesignGenerator

**Methods**:

- `generate_design(requirements, project_context, constraints)` - Generate design
- `refine_design(design, feedback, requirements)` - Refine based on feedback
- `validate_design(design, requirements)` - Validate quality

### TaskPlanner

**Methods**:

- `plan_tasks(design, requirements, existing_files)` - Plan implementation tasks
- `identify_parallel_groups(tasks)` - Find parallelizable task groups
- `estimate_total_time(tasks, parallel)` - Estimate execution time

### SpecExecutor

**Methods**:

- `execute_spec(spec, parallel)` - Execute all tasks
- `execute_single_task(spec, task_id)` - Execute one task
- `retry_failed_tasks(spec)` - Retry failed tasks
- `get_execution_summary(spec)` - Get execution summary
