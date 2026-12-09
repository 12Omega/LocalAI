# Spec Engine Architecture

**Visual guide to how the Spec Engine works**

---

## High-Level Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER PROMPT                              │
│  "Add user authentication with JWT tokens"                      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌────────────────┐
                    │  SpecManager   │
                    │ (Orchestrator) │
                    └────────┬───────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        │ STEP 1             │ STEP 2            │ STEP 3
        ▼                    ▼                    ▼
┌───────────────┐    ┌───────────────┐    ┌──────────────┐
│Requirements   │    │   Design      │    │    Task      │
│  Generator    │───▶│  Generator    │───▶│   Planner    │
└───────────────┘    └───────────────┘    └──────┬───────┘
        │                    │                    │
        ▼                    ▼                    ▼
┌───────────────┐    ┌───────────────┐    ┌──────────────┐
│5 Requirements │    │Technical      │    │8 Tasks with  │
│with EARS      │    │Design with    │    │Dependencies  │
│notation       │    │Architecture   │    │& Complexity  │
└───────────────┘    └───────────────┘    └──────┬───────┘
                                                   │
                                                   │ STEP 4
                                                   ▼
                                          ┌────────────────┐
                                          │  SpecExecutor  │
                                          └────────┬───────┘
                                                   │
                               ┌───────────────────┼──────────────────┐
                               │                   │                  │
                               ▼                   ▼                  ▼
                        ┌──────────┐       ┌──────────┐      ┌──────────┐
                        │ Agent 1  │       │ Agent 2  │      │ Agent 3  │
                        │(Task 1-3)│       │(Task 4-5)│      │(Task 6-8)│
                        └────┬─────┘       └────┬─────┘      └────┬─────┘
                             │                  │                  │
                             └──────────────────┼──────────────────┘
                                                │
                                                ▼
                                       ┌────────────────┐
                                       │  VERIFICATION  │
                                       │  All tests     │
                                       │  pass ✅        │
                                       └────────────────┘
```

---

## Component Details

### 1. SpecManager (Orchestrator)

```
┌──────────────────────────────────────────────────────┐
│                   SpecManager                         │
├──────────────────────────────────────────────────────┤
│                                                       │
│  create_spec_from_prompt(prompt)                     │
│    ├─▶ Generate Requirements                         │
│    ├─▶ Generate Design                              │
│    ├─▶ Plan Tasks                                   │
│    └─▶ Save Spec                                    │
│                                                       │
│  execute_spec(spec_id)                               │
│    ├─▶ Load Spec                                    │
│    ├─▶ Execute Tasks (parallel or sequential)      │
│    ├─▶ Verify Requirements                          │
│    └─▶ Save Results                                 │
│                                                       │
│  Manages:                                            │
│    • Spec persistence (.specs/*.json + *.md)        │
│    • Workflow coordination                          │
│    • Progress tracking                               │
│    • Error recovery                                  │
│                                                       │
└──────────────────────────────────────────────────────┘
```

### 2. Requirements Generator

```
┌──────────────────────────────────────────────────────┐
│            RequirementsGenerator                      │
├──────────────────────────────────────────────────────┤
│                                                       │
│  Input: User prompt + project context                │
│                                                       │
│  Process:                                            │
│    1. Analyze prompt for key requirements           │
│    2. Apply EARS templates                          │
│    3. Generate acceptance criteria                   │
│    4. Assign priorities                             │
│    5. Identify dependencies                         │
│                                                       │
│  Output: List[Requirement]                           │
│                                                       │
│  EARS Templates:                                     │
│    • Ubiquitous:    "System shall <action>"         │
│    • Event-driven:  "When <trigger> system shall"   │
│    • State-driven:  "While <state> system shall"    │
│    • Optional:      "Where <feature> system shall"  │
│    • Unwanted:      "If <unwanted> system shall"    │
│                                                       │
│  Example Output:                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │ REQ-001: Authenticate users with JWT        │   │
│  │   Type: functional                          │   │
│  │   Priority: high                            │   │
│  │   Acceptance:                               │   │
│  │     - Login returns valid JWT token         │   │
│  │     - Token expires after 1 hour            │   │
│  │     - Invalid credentials return 401        │   │
│  └─────────────────────────────────────────────┘   │
│                                                       │
└──────────────────────────────────────────────────────┘
```

### 3. Design Generator

```
┌──────────────────────────────────────────────────────┐
│              DesignGenerator                          │
├──────────────────────────────────────────────────────┤
│                                                       │
│  Input: List[Requirement] + project context          │
│                                                       │
│  Process:                                            │
│    1. Analyze requirements                           │
│    2. Choose architecture patterns                   │
│    3. Break down into components                    │
│    4. Define data models                            │
│    5. Design APIs/interfaces                        │
│    6. Document design decisions                     │
│                                                       │
│  Output: DesignDocument                              │
│                                                       │
│  Includes:                                           │
│    • Architecture overview                          │
│    • Component breakdown                            │
│    • Data models & schemas                          │
│    • API definitions                                │
│    • Technology choices                             │
│    • Design decisions with rationale                │
│                                                       │
│  Example Output:                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │ Components:                                  │   │
│  │   • AuthService - Credential validation     │   │
│  │   • JWTService - Token management           │   │
│  │   • AuthMiddleware - Request protection     │   │
│  │                                              │   │
│  │ Data Models:                                 │   │
│  │   • User(id, username, password_hash)       │   │
│  │   • Token(access_token, expires_in)         │   │
│  │                                              │   │
│  │ APIs:                                        │   │
│  │   • POST /auth/login                        │   │
│  │   • POST /auth/refresh                      │   │
│  └─────────────────────────────────────────────┘   │
│                                                       │
└──────────────────────────────────────────────────────┘
```

### 4. Task Planner

```
┌──────────────────────────────────────────────────────┐
│                 TaskPlanner                           │
├──────────────────────────────────────────────────────┤
│                                                       │
│  Input: DesignDocument + Requirements                │
│                                                       │
│  Process:                                            │
│    1. Break design into implementation tasks        │
│    2. Map tasks to files                            │
│    3. Analyze dependencies                          │
│    4. Topological sort (dependency order)           │
│    5. Identify parallel execution groups            │
│    6. Estimate complexity & time                    │
│                                                       │
│  Output: List[ImplementationTask]                    │
│                                                       │
│  Task Properties:                                    │
│    • ID, title, description                         │
│    • Type (create/modify/test/refactor)            │
│    • Files to modify                                │
│    • Dependencies on other tasks                    │
│    • Estimated complexity                           │
│    • Acceptance criteria                            │
│                                                       │
│  Dependency Analysis:                                │
│  ┌─────────────────────────────────────────────┐   │
│  │  TASK-001 (no deps)  ┐                      │   │
│  │  TASK-002 (no deps)  ├─▶ Parallel Group 1   │   │
│  │  TASK-003 (no deps)  ┘                      │   │
│  │                                              │   │
│  │  TASK-004 (needs 001,002) ─▶ Group 2       │   │
│  │                                              │   │
│  │  TASK-005 (needs 004) ┐                     │   │
│  │  TASK-006 (needs 003) ├─▶ Parallel Group 3  │   │
│  │  TASK-007 (needs 004) ┘                     │   │
│  └─────────────────────────────────────────────┘   │
│                                                       │
└──────────────────────────────────────────────────────┘
```

### 5. Spec Executor

```
┌──────────────────────────────────────────────────────┐
│                SpecExecutor                           │
├──────────────────────────────────────────────────────┤
│                                                       │
│  Execution Modes:                                    │
│                                                       │
│  Sequential Mode:                                    │
│    Task 1 ──▶ Task 2 ──▶ Task 3 ──▶ Task 4         │
│    (slower but simpler)                             │
│                                                       │
│  Parallel Mode:                                      │
│    Group 1: Task 1 ┐                                │
│            Task 2 ├─▶ Wait ──▶ Group 2: Task 4     │
│            Task 3 ┘                    ⬇            │
│                                      Group 3: ...    │
│    (50-70% faster for large specs)                  │
│                                                       │
│  For Each Task:                                      │
│    1. Check dependencies met                        │
│    2. Build task description                        │
│    3. Execute via TaskExecutor                      │
│    4. Collect results & logs                        │
│    5. Update task status                            │
│                                                       │
│  Status Tracking:                                    │
│    • pending    ⏳                                   │
│    • in_progress 🔄                                  │
│    • completed  ✅                                   │
│    • failed     ❌                                   │
│    • blocked    🚫                                   │
│                                                       │
│  After All Tasks:                                    │
│    1. Run verification                              │
│    2. Check acceptance criteria                     │
│    3. Generate summary report                       │
│                                                       │
└──────────────────────────────────────────────────────┘
```

---

## Data Flow

### Creating a Spec

```
User Input
   ↓
"Add authentication"
   ↓
┌─────────────────────┐
│ SpecManager         │
└──────────┬──────────┘
           │
           ├─▶ RequirementsGenerator
           │      ↓
           │   [REQ-001, REQ-002, ...]
           │      ↓
           ├─▶ DesignGenerator
           │      ↓
           │   DesignDocument {
           │     architecture,
           │     components,
           │     apis
           │   }
           │      ↓
           ├─▶ TaskPlanner
           │      ↓
           │   [TASK-001, TASK-002, ...]
           │      ↓
           └─▶ Save Spec
                  ↓
           .specs/SPEC-*.json
           .specs/SPEC-*.md
```

### Executing a Spec

```
Load Spec
   ↓
.specs/SPEC-*.json
   ↓
┌─────────────────────┐
│ SpecExecutor        │
└──────────┬──────────┘
           │
  Parallel Groups
           │
     ┌─────┼─────┐
     ▼     ▼     ▼
  Agent1 Agent2 Agent3
     │     │     │
  Task1  Task4  Task6
  Task2  Task5  Task7
  Task3         Task8
     │     │     │
     └─────┼─────┘
           │
      All Complete
           │
           ▼
    ┌─────────────┐
    │Verification │
    └──────┬──────┘
           │
           ▼
    Update Spec Status
           │
           ▼
    Save Results
```

---

## Integration with Existing System

```
┌─────────────────────────────────────────────────────┐
│              Existing System                         │
│                                                      │
│  ┌────────────┐  ┌──────────────┐  ┌────────────┐ │
│  │   LLM      │  │   Task       │  │  Context   │ │
│  │ Interface  │  │  Executor    │  │  Manager   │ │
│  └────────────┘  └──────────────┘  └────────────┘ │
│        ▲               ▲                  ▲         │
│        │               │                  │         │
└────────┼───────────────┼──────────────────┼─────────┘
         │               │                  │
         │               │                  │
┌────────┴───────────────┴──────────────────┴─────────┐
│              NEW: Spec Engine                        │
│                                                      │
│  ┌────────────────────────────────────────────────┐ │
│  │            SpecManager                         │ │
│  └────┬───────────────────────────────────────────┘ │
│       │                                              │
│  ┌────┴────┬────────────┬────────────┬──────────┐  │
│  │         │            │            │          │  │
│  ▼         ▼            ▼            ▼          ▼  │
│ Req     Design       Task        Spec              │
│ Gen     Gen          Planner     Executor           │
│                                                      │
└──────────────────────────────────────────────────────┘

Legend:
  ───▶  Uses (dependency)
  ════▶  New connection
```

---

## Persistence Format

### JSON (Machine-Readable)

```json
{
  "id": "SPEC-20241104_143022",
  "name": "User Authentication",
  "description": "Add JWT authentication...",
  "status": "completed",
  "requirements": [
    {
      "id": "REQ-001",
      "type": "functional",
      "description": "Authenticate users with JWT",
      "acceptance_criteria": [...]
    }
  ],
  "design": {
    "components": [...],
    "apis": [...]
  },
  "tasks": [
    {
      "id": "TASK-001",
      "status": "completed",
      "files_modified": ["src/auth.py"]
    }
  ],
  "progress": {
    "completed": 8,
    "total": 8,
    "progress": 100
  }
}
```

### Markdown (Human-Readable)

```markdown
# Spec: User Authentication

**Status:** completed
**Created:** 2024-11-04 14:30

## Requirements

### REQ-001: Authenticate users with JWT
**Type:** functional
**Priority:** high
**Acceptance Criteria:**
- Users can log in
- Token is generated
- Token expires

## Design

### Architecture
JWT-based stateless authentication

### Components
- AuthService: Validation
- JWTService: Tokens
- Middleware: Protection

## Tasks

✅ TASK-001: Create User model
✅ TASK-002: Create JWT service
...

## Progress
- Total tasks: 8
- Completed: 8
- Progress: 100%
```

---

## Error Handling

```
┌────────────────────────────────────────┐
│         Error Recovery Flow            │
└────────────────────────────────────────┘

Task Execution
     ↓
   Error?
     ├─No─▶ Continue
     │
     ├─Yes
     ↓
  Log Error
     ↓
  Mark Task Failed
     ↓
  Continue Other Tasks
  (don't stop entire spec)
     ↓
  At End:
     ↓
  Retry Failed Tasks?
     ├─Yes─▶ Retry with fresh context
     └─No──▶ Report failures
```

---

## Parallel Execution Detail

```
┌──────────────────────────────────────────────┐
│        Parallel Execution Strategy            │
└──────────────────────────────────────────────┘

Step 1: Build Dependency Graph
  TASK-001 → []
  TASK-002 → []
  TASK-003 → [TASK-001, TASK-002]
  TASK-004 → [TASK-003]
  TASK-005 → [TASK-003]

Step 2: Topological Sort
  Level 0: TASK-001, TASK-002
  Level 1: TASK-003
  Level 2: TASK-004, TASK-005

Step 3: Create Parallel Groups
  Group 1: [TASK-001, TASK-002]  ← Run in parallel
  Group 2: [TASK-003]             ← Wait for Group 1
  Group 3: [TASK-004, TASK-005]  ← Run in parallel

Step 4: Execute with ThreadPoolExecutor
  with ThreadPoolExecutor(max_workers=3):
      for group in groups:
          futures = [
              executor.submit(execute_task, task)
              for task in group
          ]
          wait(futures)  # Wait for all in group

Time Saved:
  Sequential: T1 + T2 + T3 + T4 + T5
  Parallel:   max(T1,T2) + T3 + max(T4,T5)
  
  Example:
  Sequential: 20+20+30+30+30 = 130 min
  Parallel:   max(20,20)+30+max(30,30) = 80 min
  Savings: 38%
```

---

## Summary

The Spec Engine provides a **structured, traceable** workflow from idea to implementation:

1. **Requirements** ensure clarity
2. **Design** ensures good architecture
3. **Tasks** ensure manageability
4. **Execution** ensures completion
5. **Verification** ensures correctness

All orchestrated through clean, modular components that integrate seamlessly with the existing system.
