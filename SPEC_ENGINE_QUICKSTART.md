# Spec Engine Quick Start Guide

**Get started with spec-driven development in 5 minutes.**

---

## What is the Spec Engine?

Instead of throwing a prompt at AI and hoping for the best, the Spec Engine follows a structured workflow:

```
Your Idea → Requirements → Technical Design → Implementation Tasks → Working Code
```

This gives you:
- ✅ **Clear requirements** everyone agrees on
- ✅ **Thoughtful design** before coding
- ✅ **Traceable implementation** from idea to code
- ✅ **Automatic testing** and verification

---

## Installation

The Spec Engine is already integrated. No additional installation needed!

```bash
# Verify it's available
python -m src.specs_cli --help
```

---

## Quick Example

### 1. Create a Spec

```bash
python -m src.specs_cli create "Add user authentication with JWT tokens. 
  Users should log in with username/password and receive a token. 
  Protected endpoints require valid tokens."
```

**Output:**
```
✅ Spec created successfully!
ID: SPEC-20241104_143022
Requirements: 4
Tasks: 7
Status: tasks_planned

To execute: python -m src.specs_cli execute SPEC-20241104_143022
```

### 2. Review the Spec

```bash
python -m src.specs_cli show SPEC-20241104_143022
```

You'll see:
- **Requirements** with acceptance criteria
- **Technical design** with components and APIs
- **Implementation tasks** in dependency order

### 3. Execute the Spec

```bash
python -m src.specs_cli execute SPEC-20241104_143022
```

The engine will:
1. Execute tasks in order
2. Write code
3. Run tests
4. Verify requirements

### 4. Check Results

```bash
python -m src.specs_cli list
```

---

## Common Commands

```bash
# Create and execute immediately
python -m src.specs_cli run "Add API rate limiting"

# Create for review first
python -m src.specs_cli create "Add API rate limiting"

# List all specs
python -m src.specs_cli list

# Show spec details
python -m src.specs_cli show SPEC-20241104_143022

# Validate spec quality
python -m src.specs_cli validate SPEC-20241104_143022

# Execute existing spec
python -m src.specs_cli execute SPEC-20241104_143022
```

---

## Writing Good Prompts

### ❌ Bad Prompt

```
Add auth
```

Too vague - will generate poor requirements.

### ✅ Good Prompt

```
Add user authentication with JWT tokens.

Requirements:
- Users log in with username/password
- System generates JWT token on success
- Token expires after 1 hour
- Protected endpoints require valid token
- Return 401 for invalid/missing tokens
```

**Tips:**
- Be specific about what you want
- Mention key requirements
- Include constraints (timeouts, limits, etc.)
- Describe expected behavior

---

## Example Scenarios

### Scenario 1: New Feature

```bash
python -m src.specs_cli run "Add file upload functionality.
  Support PNG, JPG, PDF files up to 10MB.
  Store files in S3.
  Generate unique filenames.
  Return file URL after upload."
```

### Scenario 2: API Endpoint

```bash
python -m src.specs_cli run "Add GET /api/users endpoint.
  Return paginated list of users.
  Support filtering by role.
  Include user profile data.
  Require authentication."
```

### Scenario 3: Background Task

```bash
python -m src.specs_cli run "Add background job to send welcome emails.
  Trigger when user signs up.
  Use email template.
  Retry on failure up to 3 times.
  Log all send attempts."
```

### Scenario 4: Testing

```bash
python -m src.specs_cli run "Add comprehensive tests for authentication module.
  Include unit tests for token generation.
  Include integration tests for login flow.
  Test error cases (invalid credentials, expired tokens).
  Use pytest fixtures."
```

---

## Workflow Options

### Option 1: Review Before Execute

Create the spec first, review it, then execute:

```bash
# Step 1: Create
python -m src.specs_cli create "Add user authentication"

# Step 2: Review
python -m src.specs_cli show SPEC-20241104_143022
python -m src.specs_cli validate SPEC-20241104_143022

# Step 3: Execute when satisfied
python -m src.specs_cli execute SPEC-20241104_143022
```

### Option 2: Immediate Execution

Trust the engine and execute immediately:

```bash
python -m src.specs_cli run "Add user authentication"
```

### Option 3: Python API

Full control in your code:

```python
from src.specs.spec_manager import SpecManager

# Initialize
spec_manager = initialize_system()

# Create spec
spec = spec_manager.create_spec_from_prompt(
    prompt="Add user authentication",
    parallel_execution=True
)

# Review
print(spec.to_markdown())

# Execute when ready
spec = spec_manager.execute_spec(spec.id)
```

---

## Understanding the Output

### Requirements

```
REQ-001: The system shall authenticate users using JWT tokens
  Type: functional
  Priority: high
  Acceptance Criteria:
    - Users can log in with username/password
    - System generates JWT token on success
    - Token expires after 1 hour
```

Each requirement has:
- **ID** - Unique identifier
- **Description** - What the system must do
- **Type** - Functional, non-functional, etc.
- **Priority** - Critical, high, medium, low
- **Acceptance Criteria** - How to verify it works

### Design

```
# Design: User Authentication System

## Architecture
JWT-based stateless authentication.

## Components
- AuthenticationService: Credential validation, token generation
- JWTService: Token creation and validation
- AuthMiddleware: Request interception

## APIs
- POST /auth/login: { username, password } → { token }
- POST /auth/refresh: { refresh_token } → { token }
```

The design includes:
- **Architecture** - High-level approach
- **Components** - What to build
- **Data Models** - Structures needed
- **APIs** - Endpoints/interfaces

### Tasks

```
TASK-001: Create User data model
  Type: create
  Files: src/models/user.py
  Complexity: simple

TASK-002: Create JWT service
  Type: create
  Files: src/services/jwt_service.py
  Complexity: medium
  Dependencies: none

TASK-003: Create AuthenticationService
  Type: create
  Files: src/services/auth_service.py
  Dependencies: TASK-001, TASK-002
```

Each task has:
- **ID** - Unique identifier
- **Title** - Brief description
- **Type** - Create, modify, test, refactor
- **Files** - What files to touch
- **Complexity** - Simple, medium, complex
- **Dependencies** - What must complete first

---

## Parallel Execution

For large features, enable parallel execution:

```bash
python -m src.specs_cli run "Add user authentication" --parallel
```

The engine will:
1. Identify independent tasks
2. Group them for parallel execution
3. Run multiple tasks simultaneously
4. Respect dependencies

**Example:**
```
Group 1 (parallel):  TASK-001, TASK-002  ← Run together
Group 2:             TASK-003            ← Waits for Group 1
Group 3 (parallel):  TASK-004, TASK-005  ← Run together
```

This can **reduce execution time by 50-70%** for large features.

---

## Troubleshooting

### "Failed to generate requirements"

**Problem**: LLM couldn't understand the prompt

**Solution**: 
- Make prompt more specific
- Add more context
- Check LLM is running: `curl http://localhost:11434/api/tags`

### "Task execution failed"

**Problem**: Individual task failed

**Solution**:
1. Check logs: `python -m src.specs_cli show SPEC-ID`
2. Look at execution_log in the JSON
3. Fix the issue manually
4. Resume execution

### "Circular dependency detected"

**Problem**: Task A depends on B, B depends on A

**Solution**:
- This is rare (topological sort prevents it)
- If it happens, the LLM generated bad dependencies
- Regenerate the spec with clearer prompt

### Requirements too vague

**Problem**: Generated requirements lack detail

**Solution**: Provide more specific prompt:
```bash
# Bad
python -m src.specs_cli run "Add auth"

# Good
python -m src.specs_cli run "Add JWT authentication.
  Users log in with username/password.
  Token expires after 1 hour.
  Include refresh token support."
```

---

## Best Practices

### 1. Start Small

Don't try to build everything at once:

```bash
# ❌ Too big
python -m src.specs_cli run "Build a complete e-commerce platform"

# ✅ Right size
python -m src.specs_cli run "Add shopping cart API endpoints"
```

### 2. Be Specific

Include key details in your prompt:

```bash
python -m src.specs_cli run "Add user registration.
  Require email, password (min 8 chars).
  Send verification email.
  Store hashed password (bcrypt).
  Return 201 on success."
```

### 3. Review Before Executing

For critical features, review first:

```bash
# Create
python -m src.specs_cli create "Add payment processing"

# Review
python -m src.specs_cli show SPEC-ID
python -m src.specs_cli validate SPEC-ID

# Execute when satisfied
python -m src.specs_cli execute SPEC-ID
```

### 4. Use Parallel for Large Features

Enable parallel execution for features with many tasks:

```bash
python -m src.specs_cli run "Add complete user management" --parallel
```

### 5. Check Validation

Validate spec quality before executing:

```bash
python -m src.specs_cli validate SPEC-ID
```

This catches:
- Missing acceptance criteria
- Vague requirements
- Incomplete designs
- Circular dependencies

---

## Next Steps

### Learn More

- Read the full documentation: `docs/spec_engine.md`
- See the implementation report: `SPEC_ENGINE_IMPLEMENTATION.md`
- Check examples: `examples/spec_example.py`

### Try It Out

```bash
# Simple feature
python -m src.specs_cli run "Add health check endpoint at /health that returns {status: ok}"

# Medium feature
python -m src.specs_cli run "Add API rate limiting. 
  Limit to 100 requests per minute per IP.
  Return 429 when exceeded.
  Use Redis for storage."

# Complex feature (review first)
python -m src.specs_cli create "Add real-time notifications.
  WebSocket support.
  User subscriptions.
  Push notifications.
  Notification history."
```

### Integrate with Your Workflow

Add specs to your development process:

1. **Planning**: Create specs for upcoming features
2. **Review**: Team reviews requirements and design
3. **Implementation**: Execute the spec
4. **Verification**: Check acceptance criteria met

---

## Keyboard Reference

```bash
# Quick creation + execution
Ctrl+C then: python -m src.specs_cli run "PROMPT"

# Review workflow
Ctrl+C then: 
  python -m src.specs_cli create "PROMPT"
  python -m src.specs_cli show SPEC-ID
  python -m src.specs_cli execute SPEC-ID
```

---

## Example Session

Here's a complete example session:

```bash
$ python -m src.specs_cli run "Add todo list API with CRUD operations"

Creating spec from prompt...
[Generating requirements...]
✅ Generated 6 requirements

[Generating design...]
✅ Generated design with 4 components

[Planning tasks...]
✅ Planned 9 implementation tasks

Executing spec: Todo List API
========================================

[1/9] Creating Todo data model... ✅
[2/9] Creating TodoRepository... ✅
[3/9] Creating POST /todos endpoint... ✅
[4/9] Creating GET /todos endpoint... ✅
[5/9] Creating PUT /todos/:id endpoint... ✅
[6/9] Creating DELETE /todos/:id endpoint... ✅
[7/9] Writing unit tests... ✅
[8/9] Writing integration tests... ✅
[9/9] Running all tests... ✅

========================================
✅ Spec completed!
========================================
Status: completed
Progress: 100.0%
Completed: 9/9 tasks
Time: 12.4 minutes

Files modified:
  - src/models/todo.py
  - src/repositories/todo_repository.py
  - src/routes/todos.py
  - tests/unit/test_todo.py
  - tests/integration/test_todos_api.py
```

---

## Summary

The Spec Engine transforms how you build features:

**Before:**
1. Write prompt
2. Hope AI understands
3. Get code (maybe correct?)
4. Debug and fix

**After:**
1. Write clear prompt
2. Review requirements and design
3. Execute planned tasks
4. Get verified, tested code

**Get Started:**

```bash
python -m src.specs_cli run "YOUR FEATURE HERE"
```

---

**Questions?** Check the full docs at `docs/spec_engine.md`

**Issues?** See troubleshooting section above

**Ready?** Try the example:
```bash
python examples/spec_example.py
```
