# Kiro IDE Clone - Quick Start Guide

## What We're Building

A complete Kiro IDE clone with these features:
- VS Code-based IDE
- AI Agent system
- Spec-driven development
- Workflow orchestration
- Multi-modal input support

## Step 1: Manual Setup (Do This Now)

### 1.1 Install Prerequisites

Download and install if you haven't already:
- **Node.js v20 LTS**: https://nodejs.org/
- **Python 3.11+**: https://www.python.org/
- **Git**: https://git-scm.com/

### 1.2 Clone VS Code

Open PowerShell and run:

```powershell
# Create project directory
cd C:\Users\acer
mkdir kiro-ide-clone
cd kiro-ide-clone

# Clone VS Code
git clone https://github.com/microsoft/vscode.git
cd vscode

# Checkout stable release
git checkout release/1.95
```

### 1.3 Install Dependencies

```powershell
# Install Yarn globally
npm install -g yarn

# Install VS Code dependencies (takes 10-15 minutes)
yarn install
```

### 1.4 Build and Run

**Terminal 1 - Start the watcher:**
```powershell
cd C:\Users\acer\kiro-ide-clone\vscode
yarn watch
```

**Terminal 2 - Run VS Code:**
```powershell
cd C:\Users\acer\kiro-ide-clone\vscode
.\scripts\code.bat
```

A new VS Code window will open - this is YOUR fork running!

---

## Step 2: Add First Custom Feature

Once VS Code is running, let's add a "Hello Kiro" extension:

### 2.1 Create Extension Directory

```powershell
cd C:\Users\acer\kiro-ide-clone\vscode
mkdir extensions\kiro-hello
cd extensions\kiro-hello
```

### 2.2 Create package.json

Create `extensions\kiro-hello\package.json`:

```json
{
  "name": "kiro-hello",
  "displayName": "Kiro Hello",
  "version": "0.0.1",
  "engines": {
    "vscode": "^1.95.0"
  },
  "activationEvents": ["onStartupFinished"],
  "main": "./extension.js",
  "contributes": {
    "commands": [{
      "command": "kiro.hello",
      "title": "Kiro: Say Hello"
    }]
  }
}
```

### 2.3 Create extension.js

Create `extensions\kiro-hello\extension.js`:

```javascript
const vscode = require('vscode');

function activate(context) {
    let disposable = vscode.commands.registerCommand('kiro.hello', function () {
        vscode.window.showInformationMessage('Hello from Kiro IDE Clone! 🚀');
    });
    
    context.subscriptions.push(disposable);
    vscode.window.showInformationMessage('Welcome to Kiro IDE Clone!');
}

module.exports = { activate };
```

### 2.4 Rebuild and Test

1. Stop the running VS Code instance
2. The watcher will automatically recompile
3. Run `.\scripts\code.bat` again
4. Press `Ctrl+Shift+P`
5. Type "Kiro: Say Hello"
6. You should see the welcome message!

---

## Step 3: Next Features to Build

Now that you have VS Code running, we'll build:

### Phase 1 (Weeks 1-2): Chat Interface
- Add a chat panel (like the one you have now)
- Connect to your Local AI Dev backend
- Basic message handling

### Phase 2 (Weeks 3-4): Agent System
- Create agent orchestrator
- Implement task execution
- Add progress tracking

### Phase 3 (Weeks 5-8): Spec Engine
- EARS notation parser
- Requirements validation
- Design generation

### Phase 4 (Weeks 9-12): Workflow System
- Workflow definition format
- Parallel execution
- State management

---

## Project Structure

```
C:\Users\acer\kiro-ide-clone\
├── vscode\                    # VS Code fork
│   ├── extensions\
│   │   └── kiro-hello\       # Your first extension
│   └── src\
├── kiro-extensions\          # Custom extensions
│   ├── kiro-agent\          # Agent system
│   ├── kiro-spec\           # Spec engine  
│   └── kiro-workflow\       # Workflows
└── kiro-backend\            # Backend services
    ├── agent-engine\
    ├── spec-engine\
    └── llm-interface\
```

---

## Troubleshooting

### "yarn command not found"
```powershell
npm install -g yarn
```

### Build is slow
```powershell
# Increase Node memory
$env:NODE_OPTIONS="--max-old-space-size=8192"
yarn install
```

### "EPERM" or permission errors
Run PowerShell as Administrator

---

## Resources

- VS Code Extension API: https://code.visualstudio.com/api
- Monaco Editor: https://microsoft.github.io/monaco-editor/
- VS Code Architecture: https://github.com/microsoft/vscode/wiki/Source-Code-Organization

---

## Need Help?

Check these files:
- `KIRO_CLONE_PROJECT.md` - Full project documentation
- `Kiro IDE Clone - Complete Implementation Roadmap.md` - 30-month plan

---

## Current Status

- [ ] VS Code cloned
- [ ] Dependencies installed  
- [ ] First build successful
- [ ] Running from source
- [ ] Hello extension works
- [ ] Ready for chat interface

**You're on Phase 1 - VS Code Fork Setup!**

Good luck! 🚀
