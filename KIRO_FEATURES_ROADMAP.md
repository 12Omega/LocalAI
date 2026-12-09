# Kiro Features Implementation Roadmap

**Goal**: Build a complete Kiro-like AI development environment

**Current Status**: ✅ Spec Engine Complete (Phase 1 of 15)

---

## Overview

This roadmap implements all major Kiro features systematically. Each phase builds on previous ones.

```
Phase 1: ✅ Spec Engine (COMPLETE)
Phase 2: → Steering System (NEXT)
Phase 3: Hooks & Automation
Phase 4: MCP Integration
Phase 5: Parallel Agents
Phase 6: Permissions System
Phase 7: Checkpoints & Rewind
Phase 8: Image Input
Phase 9: Skills & Powers
Phase 10: Agent Focus Mode
Phase 11: Cloud/Long Sessions
Phase 12: Quick Spec Mode
Phase 13: Bugfix Specs
Phase 14: GUI/IDE Integration
Phase 15: Advanced Features
```

---

## Phase 1: ✅ Spec Engine (COMPLETE)

**Status**: ✅ Done (3,000 lines)

**What We Built**:
- Prompt → Requirements → Design → Tasks → Implementation workflow
- EARS notation requirements
- Parallel task execution
- Spec persistence and resumability
- CLI interface

**Files Created**:
- `src/specs/` (complete module)
- `src/specs_cli.py`
- `docs/spec_engine.md`
- `SPEC_ENGINE_QUICKSTART.md`

**Next**: Steering System

---

## Phase 2: Steering System (NEXT - Week 1)

**Goal**: Give agents persistent project-specific instructions

### What to Build

1. **Steering File Support** (2 days)
   - `.kiro/steering/` directory structure
   - Multiple steering files per project
   - Hierarchical rules (global → project → feature)
   - Rule matching and application

2. **AGENTS.md Support** (1 day)
   - Parse `AGENTS.md` format
   - Extract project conventions
   - Code patterns and preferences
   - Testing standards

3. **Rule Engine** (2 days)
   - Pattern matching (file types, paths, keywords)
   - Context injection into prompts
   - Rule priority and conflict resolution
   - Rule validation

4. **CLI Commands** (1 day)
   - `steering add` - Add new rule
   - `steering list` - List all rules
   - `steering test` - Test rule matching
   - `steering validate` - Validate rules

### Example Usage

```bash
# Add steering rule
python -m src.steering_cli add "Always use Django REST Framework for APIs"

# Add file-specific rule
python -m src.steering_cli add "For test files, use pytest fixtures" --pattern "test_*.py"

# List rules
python -m src.steering_cli list

# Test what rules apply to a file
python -m src.steering_cli test src/api/views.py
```

### Steering File Format

```yaml
# .kiro/steering/api_standards.yaml
name: "API Standards"
description: "Standards for API development"
priority: high

rules:
  - pattern: "*/api/*.py"
    instructions: |
      - Use Django REST Framework
      - Follow RESTful conventions
      - Include authentication on all endpoints
      - Write OpenAPI documentation
  
  - pattern: "*/views.py"
    instructions: |
      - Use class-based views
      - Include docstrings
      - Handle errors gracefully
```

### Implementation Files

```
src/steering/
├── __init__.py
├── models.py              # SteeringRule, RuleMatch
├── parser.py              # Parse steering files
├── matcher.py             # Match rules to context
├── injector.py            # Inject rules into prompts
└── manager.py             # High-level orchestration

src/steering_cli.py        # CLI interface
docs/steering.md           # Documentation
```

**Estimated Time**: 1 week

---

## Phase 3: Hooks & Automation (Week 2)

**Goal**: Event-driven automation

### What to Build

1. **Hook System** (3 days)
   - Event types (file_save, task_complete, etc.)
   - Hook definition format
   - Hook execution engine
   - Hook templates

2. **Built-in Hooks** (2 days)
   - `on_save:test` - Generate/update tests on save
   - `on_save:docs` - Update docs on save
   - `on_task_complete:notify` - Send notifications
   - `on_error:analyze` - Auto-analyze errors

### Example Usage

```yaml
# .kiro/hooks/auto_test.yaml
name: "Auto-generate tests"
event: file_save
pattern: "src/**/*.py"
exclude: "tests/**"

action:
  type: agent
  prompt: |
    A file was just modified: {file_path}
    Generate or update corresponding unit tests.
```

**Estimated Time**: 1 week

---

## Phase 4: MCP Integration (Weeks 3-4)

**Goal**: Connect to external tools and services

### What to Build

1. **MCP Client** (1 week)
   - Protocol implementation
   - Server connection management
   - Tool discovery and registration
   - Request/response handling

2. **Built-in MCP Servers** (1 week)
   - Database (PostgreSQL, MySQL, MongoDB)
   - Git operations
   - File system (beyond basic ops)
   - HTTP/REST APIs
   - Documentation sources

### Example Usage

```python
# Connect to database
mcp_manager.connect("postgresql://localhost/mydb")

# Agent can now query database
"Show me all users created in the last week"

# Agent uses MCP to execute SQL query
```

**Estimated Time**: 2 weeks

---

## Phase 5: Parallel Agents (Week 5)

**Goal**: Split large tasks across multiple agent instances

### What to Build

1. **Agent Pool** (3 days)
   - Spawn multiple agent instances
   - Task distribution
   - Load balancing
   - Resource management

2. **Inter-Agent Communication** (2 days)
   - Shared context
   - Progress synchronization
   - Result aggregation
   - Conflict resolution

### Example Usage

```python
# Large refactoring task
spec = spec_manager.create_spec_from_prompt(
    "Refactor entire authentication system",
    max_parallel_agents=5  # Use 5 agents
)

# Agents work on different components simultaneously
```

**Estimated Time**: 1 week

---

## Phase 6: Permissions System (Week 6)

**Goal**: Safety controls for autonomous agents

### What to Build

1. **Permission Rules** (2 days)
   - Allow/Ask/Deny rules
   - Rule matching (commands, files, tools)
   - Rule persistence

2. **Approval Workflow** (2 days)
   - Request approval from user
   - Approval UI (CLI and GUI)
   - Remember decisions
   - Auto-approval for safe actions

3. **Kiroignore** (1 day)
   - `.kiroignore` file support
   - Pattern matching
   - Respect `.gitignore`

### Example Usage

```yaml
# .kiro/permissions.yaml
commands:
  - pattern: "rm -rf *"
    action: deny
    reason: "Dangerous recursive delete"
  
  - pattern: "git push"
    action: ask
    reason: "Pushing to remote"
  
  - pattern: "pytest"
    action: allow
    reason: "Running tests is safe"

files:
  - pattern: ".env"
    action: deny
    reason: "Contains secrets"
```

**Estimated Time**: 1 week

---

## Phase 7: Checkpoints & Rewind (Week 7)

**Goal**: Version control for agent actions

### What to Build

1. **Checkpoint System** (2 days)
   - Auto-checkpoint before major changes
   - Manual checkpoints
   - Checkpoint metadata

2. **Rewind System** (2 days)
   - Revert to checkpoint
   - Diff between checkpoints
   - Selective rewind (specific files)

3. **Change Review** (1 day)
   - View all changes since checkpoint
   - Accept/reject individual changes
   - Branch from checkpoint

### Example Usage

```bash
# Create checkpoint
kiro checkpoint create "Before refactoring auth"

# Make changes...

# Rewind if needed
kiro checkpoint rewind "Before refactoring auth"

# Or review changes
kiro checkpoint diff "Before refactoring auth"
```

**Estimated Time**: 1 week

---

## Phase 8: Image Input (Week 8)

**Goal**: Accept UI designs, diagrams, architecture sketches

### What to Build

1. **Image Processing** (2 days)
   - Image upload and storage
   - Format support (PNG, JPG, PDF)
   - Image preprocessing

2. **Vision Model Integration** (2 days)
   - Connect to vision model (GPT-4V, LLaVa, etc.)
   - Extract design elements
   - Generate implementation requirements

3. **UI-to-Code** (1 day)
   - Detect UI components
   - Generate HTML/CSS/React
   - Match design system

### Example Usage

```bash
# Generate from UI mockup
python -m src.specs_cli run --image mockup.png "Implement this user dashboard"

# Generate from architecture diagram
python -m src.specs_cli run --image architecture.png "Build this microservices system"
```

**Estimated Time**: 1 week

---

## Phase 9: Skills & Powers (Weeks 9-10)

**Goal**: Reusable knowledge packages and specialized tools

### What to Build

1. **Skills System** (1 week)
   - Skill definition format
   - Skill loading and injection
   - Skill marketplace/library
   - Custom skill creation

2. **Powers System** (1 week)
   - Power definition format
   - Tool/domain integration
   - Power activation
   - Popular powers (Postman, AWS, Stripe, etc.)

### Example Skills

```yaml
# django_best_practices.yaml
name: "Django Best Practices"
type: skill
content: |
  When working with Django:
  - Use class-based views for CRUD
  - Always use Django ORM, never raw SQL
  - Include migrations for all model changes
  - Use Django REST Framework for APIs
  - Write tests with Django TestCase
```

### Example Powers

```yaml
# postman_power.yaml
name: "Postman API Testing"
type: power
tools:
  - postman_create_collection
  - postman_add_request
  - postman_run_tests

knowledge: |
  Postman best practices and patterns
```

**Estimated Time**: 2 weeks

---

## Phase 10: Agent Focus Mode (Week 11)

**Goal**: Manage multiple agents/tasks simultaneously

### What to Build

1. **Focus Manager** (2 days)
   - Multiple concurrent sessions
   - Session switching
   - Session persistence

2. **Task Dashboard** (2 days)
   - View all active tasks
   - Switch between tasks
   - Task priorities

3. **Resource Management** (1 day)
   - Limit resources per task
   - Fair scheduling
   - Background tasks

**Estimated Time**: 1 week

---

## Phase 11: Cloud/Long Sessions (Week 12)

**Goal**: Work continues when you leave

### What to Build

1. **Session Persistence** (2 days)
   - Save/restore session state
   - Resume interrupted work
   - Session history

2. **Cloud Sync** (Optional) (2 days)
   - Upload session state
   - Download on different machine
   - Encryption

3. **Background Execution** (1 day)
   - Detached sessions
   - Progress notifications
   - Email/webhook notifications

**Estimated Time**: 1 week

---

## Phase 12: Quick Spec Mode (Week 13)

**Goal**: Lighter workflow for simple features

### What to Build

Streamlined version of Spec Engine:
- Skip detailed design
- Minimal requirements
- Faster execution
- Good for small features

```bash
# Quick spec
python -m src.specs_cli quick "Add health check endpoint"

# vs full spec
python -m src.specs_cli run "Add health check endpoint"
```

**Estimated Time**: 3 days

---

## Phase 13: Bugfix Specs (Week 13-14)

**Goal**: Specialized workflow for bugs

### What to Build

1. **Bug Analysis** (2 days)
   - Root cause analysis
   - Reproduce bug
   - Identify affected code

2. **Bugfix Workflow** (2 days)
   - Minimal planning
   - Focus on fix + regression test
   - Verification

```bash
python -m src.specs_cli bugfix "Users can't log in after password reset"
```

**Estimated Time**: 4 days

---

## Phase 14: GUI/IDE Integration (Weeks 15-18)

**Goal**: Rich graphical interface

### Option A: Enhance Current Eel GUI (2 weeks)

Add to existing GUI:
- Spec creation view
- Task progress tree
- Steering management
- Hooks management
- Checkpoint browser

### Option B: Build Electron/Tauri App (3 weeks)

New standalone app:
- Modern UI framework (React/Vue)
- Better performance
- Native OS integration
- Extension marketplace

### Option C: VS Code Extension (4 weeks)

Build VS Code extension:
- Sidebar integration
- Editor integration
- Command palette
- Debug integration

**Estimated Time**: 2-4 weeks depending on option

---

## Phase 15: Advanced Features (Weeks 19-24)

**Polish and advanced capabilities**

1. **Multi-Model Support** (1 week)
   - Model selection per task
   - Auto model routing
   - Cost tracking

2. **Templates & Patterns** (1 week)
   - Reusable design templates
   - Code patterns library
   - Project templates

3. **Collaboration** (2 weeks)
   - Shared specs
   - Team workflows
   - Review process

4. **Analytics** (1 week)
   - Task success rates
   - Time tracking
   - Quality metrics

5. **Testing Enhancements** (1 week)
   - Property-based testing
   - Mutation testing
   - Coverage tracking

**Estimated Time**: 6 weeks

---

## Timeline Summary

| Phase | Feature | Duration | Cumulative |
|-------|---------|----------|------------|
| 1 | ✅ Spec Engine | 1 week | 1 week |
| 2 | Steering System | 1 week | 2 weeks |
| 3 | Hooks & Automation | 1 week | 3 weeks |
| 4 | MCP Integration | 2 weeks | 5 weeks |
| 5 | Parallel Agents | 1 week | 6 weeks |
| 6 | Permissions | 1 week | 7 weeks |
| 7 | Checkpoints & Rewind | 1 week | 8 weeks |
| 8 | Image Input | 1 week | 9 weeks |
| 9 | Skills & Powers | 2 weeks | 11 weeks |
| 10 | Agent Focus Mode | 1 week | 12 weeks |
| 11 | Cloud/Long Sessions | 1 week | 13 weeks |
| 12 | Quick Spec Mode | 3 days | ~13.5 weeks |
| 13 | Bugfix Specs | 4 days | ~14 weeks |
| 14 | GUI/IDE Integration | 2-4 weeks | 16-18 weeks |
| 15 | Advanced Features | 6 weeks | 22-24 weeks |

**Total Estimated Time**: 22-24 weeks (~6 months full-time)

---

## Prioritization Strategy

### Must Have (Core Features)
1. ✅ Spec Engine
2. Steering System
3. Permissions
4. Checkpoints
5. Basic GUI

### Should Have (High Value)
6. Hooks
7. MCP Integration
8. Parallel Agents
9. Skills & Powers
10. Quick Spec

### Nice to Have (Enhancement)
11. Image Input
12. Agent Focus Mode
13. Cloud Sessions
14. Bugfix Specs
15. Advanced Features

---

## Next Immediate Steps

**This Week**: Build Steering System

1. **Day 1-2**: Steering file parser and models
2. **Day 3-4**: Rule matching engine
3. **Day 5**: CLI interface
4. **Day 6-7**: Integration with Spec Engine

**Next Week**: Build Hooks System

**Month 1 Goal**: Steering + Hooks + MCP working

---

## Success Criteria

Each phase is complete when:
- ✅ Feature works end-to-end
- ✅ CLI interface available
- ✅ Documentation written
- ✅ Examples provided
- ✅ Tests passing
- ✅ Integrated with existing features

---

## Current Status

**Phase 1**: ✅ Complete
- Spec Engine: 100%
- Documentation: 100%
- CLI: 100%
- Examples: 100%

**Phase 2**: 🔜 Starting
- Steering System: 0%
- Target: Complete by Week 2

**Overall Progress**: 6.7% (1 of 15 phases)

---

## Questions?

Ready to start **Phase 2: Steering System**?

Or would you prefer to:
1. Add tests for Spec Engine first
2. Enhance the GUI with Spec Engine integration
3. Jump to a different phase
4. Something else

Let me know what you want to tackle next!
