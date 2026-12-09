# Kiro IDE Clone Project

## Project Overview
Building a Kiro IDE clone from scratch based on VS Code (Code-OSS).

**Start Date**: November 4, 2026
**Current Phase**: Phase 1 - VS Code Fork Setup

---

## Phase 1: Fork VS Code and Setup Development Environment

### Objectives
1. Fork and build VS Code (Code-OSS)
2. Set up development environment
3. Create basic project structure
4. Run the forked VS Code locally

### Prerequisites

#### System Requirements
- **OS**: Windows 10/11, macOS, or Linux
- **Node.js**: v18.x or v20.x (LTS)
- **Python**: 3.11+ (for build scripts)
- **Git**: Latest version
- **RAM**: 8GB minimum, 16GB recommended
- **Disk Space**: 10GB free

#### Development Tools Needed
- Node.js and npm
- Git
- C++ build tools (for native modules)
- Visual Studio Code (ironically, for development)

---

## Step-by-Step Setup

### Step 1: Install Prerequisites

#### On Windows:
```powershell
# Install Node.js v20 LTS
# Download from: https://nodejs.org/

# Install Python 3.11+
# Download from: https://www.python.org/

# Install Windows Build Tools (required for native modules)
npm install --global windows-build-tools

# Or install Visual Studio with C++ tools
# Download Visual Studio Community Edition
```

#### Verify installations:
```powershell
node --version  # Should be v18.x or v20.x
npm --version
python --version
git --version
```

---

### Step 2: Clone VS Code Repository

```bash
# Create a directory for the project
cd c:\Users\acer
mkdir kiro-ide-clone
cd kiro-ide-clone

# Clone the official VS Code repository
git clone https://github.com/microsoft/vscode.git
cd vscode

# Checkout a stable release (recommended)
git checkout release/1.95

# Or use the latest main branch (cutting edge)
# git checkout main
```

---

### Step 3: Install Dependencies

```bash
# Install VS Code dependencies (this will take 10-15 minutes)
npm install

# Install Yarn globally (VS Code uses Yarn)
npm install -g yarn

# Run yarn install
yarn install
```

---

### Step 4: Build VS Code

```bash
# Compile TypeScript and prepare the build
yarn watch

# In another terminal, run VS Code from source
yarn run watch  # Keeps watching for changes

# In a new terminal, start the application
.\scripts\code.bat  # On Windows
# OR
./scripts/code.sh  # On macOS/Linux
```

---

### Step 5: Verify the Build

When you run the VS Code build:
- A new VS Code window should open
- Title bar will show "[Extension Development Host]"
- This is YOUR forked version running from source!

---

### Step 6: Rename and Brand Your Fork

Now let's make this YOUR project:

#### 1. Update package.json
```json
{
  "name": "kiro-ide-clone",
  "productName": "Kiro Clone IDE",
  "version": "0.1.0",
  "description": "Kiro IDE Clone - Agentic Development Environment"
}
```

#### 2. Update Application Name
Edit `src/vs/platform/product/common/product.ts`:
```typescript
export const product = {
  nameShort: 'Kiro Clone',
  nameLong: 'Kiro Clone IDE',
  applicationName: 'kiro-clone',
  // ... other properties
};
```

#### 3. Update Window Title
Edit `src/vs/workbench/browser/parts/titlebar/titlebarPart.ts`

---

### Step 7: Create Project Structure

Create your custom extensions directory:

```bash
mkdir extensions/kiro-agent
mkdir extensions/kiro-spec
mkdir extensions/kiro-workflows
```

Create configuration directory:
```bash
mkdir kiro-config
mkdir kiro-config/agents
mkdir kiro-config/specs
mkdir kiro-config/hooks
```

---

## Project File Structure

```
kiro-ide-clone/
├── vscode/                 # Forked VS Code source
│   ├── src/               # VS Code source code
│   ├── extensions/        # Built-in extensions
│   └── build/             # Build output
├── kiro-extensions/       # Custom Kiro extensions
│   ├── kiro-agent/       # Agent system extension
│   ├── kiro-spec/        # Spec-driven development
│   ├── kiro-workflows/   # Workflow orchestration
│   └── kiro-mcp/         # Model Context Protocol
├── kiro-backend/          # Backend services
│   ├── agent-engine/     # Agent orchestration
│   ├── spec-engine/      # Spec processing
│   └── llm-interface/    # LLM integration
├── docs/                  # Documentation
└── tests/                 # Test suites
```

---

## Next Steps After Setup

Once you have VS Code running from source:

1. **Phase 1A**: Add a simple "Hello Kiro" panel
2. **Phase 1B**: Create basic extension structure
3. **Phase 1C**: Set up CI/CD pipeline
4. **Phase 2**: Implement chat interface
5. **Phase 3**: Build spec engine

---

## Common Issues and Solutions

### Issue: "node-gyp" build errors
**Solution**: Install Visual Studio Build Tools or XCode Command Line Tools

### Issue: "ENOSPC" errors on Linux
**Solution**: 
```bash
echo fs.inotify.max_user_watches=524288 | sudo tee -a /etc/sysctl.conf
sudo sysctl -p
```

### Issue: Yarn install fails
**Solution**: Clear cache and retry
```bash
yarn cache clean
npm cache clean --force
yarn install
```

### Issue: Build is too slow
**Solution**: 
- Close other applications
- Increase Node memory: `export NODE_OPTIONS=--max-old-space-size=8192`
- Use faster disk (SSD)

---

## Resources

- [VS Code Contributing Guide](https://github.com/microsoft/vscode/wiki/How-to-Contribute)
- [VS Code Architecture](https://github.com/microsoft/vscode/wiki/Source-Code-Organization)
- [Extension API](https://code.visualstudio.com/api)
- [Monaco Editor](https://microsoft.github.io/monaco-editor/)

---

## Progress Tracking

- [ ] Prerequisites installed
- [ ] VS Code cloned
- [ ] Dependencies installed
- [ ] First successful build
- [ ] Application runs from source
- [ ] Rebranded to "Kiro Clone"
- [ ] Custom extensions directory created
- [ ] Ready for Phase 2

---

## Notes

- Keep the original `vscode` directory clean
- Create feature branches for major changes
- Document every customization
- Regular commits to track progress
- Test on Windows, macOS, and Linux

