# VSCode Extension Setup

## Quick Start (Development Mode)

### Step 1: Compile the Extension

```powershell
cd d:\git\codingAgent\extensions\vscode
npm run compile
```

### Step 2: Open Extension in VSCode

```powershell
# Open the extension folder in a NEW VSCode window
code d:\git\codingAgent\extensions\vscode
```

### Step 3: Launch Extension Development Host

In the NEW VSCode window:
1. Press **F5** (or Run > Start Debugging)
2. This opens a new "Extension Development Host" window
3. The extension is now active in that window!

### Step 4: Test the Extension

In the Extension Development Host window:
1. Press **Ctrl+Shift+P**
2. Type "AI Agent: Chat"
3. The command should now work!

---

## Alternative: Install as VSIX

### Step 1: Package the Extension

```powershell
cd d:\git\codingAgent\extensions\vscode

# Install vsce
npm install -g @vscode/vsce

# Package
vsce package
```

This creates: `ai-coding-agent-1.0.0.vsix`

### Step 2: Install in VSCode

1. Open VSCode
2. Go to Extensions (Ctrl+Shift+X)
3. Click the `...` menu (top right)
4. Select "Install from VSIX..."
5. Choose `ai-coding-agent-1.0.0.vsix`
6. Reload VSCode

### Step 3: Configure

1. Open Settings (Ctrl+,)
2. Search for "AI Coding Agent"
3. Set API URL: `http://localhost:8000`
4. Enable RAG: ✓

---

## Troubleshooting

### "Command not found" error

**Cause:** Extension not activated

**Solution:**
- Use F5 to launch Extension Development Host
- OR install the VSIX file
- The extension only works in the Development Host window or after VSIX installation

### Compilation errors

```powershell
# Reinstall dependencies
npm install

# Recompile
npm run compile
```

### API connection errors

1. Make sure API server is running:
   ```powershell
   cd d:\git\codingAgent
   python api/server.py
   ```

2. Check API URL in settings matches server address

---

## Development Workflow

### Watch Mode (Auto-compile)

```powershell
npm run watch
```

This automatically recompiles when you change TypeScript files.

### Debugging

1. Set breakpoints in `src/extension.ts`
2. Press F5
3. Breakpoints will hit in the Extension Development Host

### Reload Extension

After making changes:
1. In Extension Development Host window
2. Press **Ctrl+R** (or Cmd+R on Mac)
3. This reloads the extension with your changes

---

## Testing Commands

Once the extension is running:

### Chat
- Ctrl+Shift+P → "AI Agent: Chat"

### Explain Code
1. Select some code
2. Right-click → AI Agent → Explain Code

### Autonomous Task
- Ctrl+Shift+P → "AI Agent: Run Autonomous Task"

### Index Repository
- Ctrl+Shift+P → "AI Agent: Index Repository"

---

## Current Status

✅ Extension compiled
✅ Commands registered
✅ API integration ready
⚠️ Needs to run in Development Host (F5) or be installed as VSIX

**Next step:** Press F5 to test!
