# AI Coding Agent - VSCode Extension

Local AI coding assistant with autonomous capabilities.

## Features

- **Chat with AI** - Ask questions about your code with repository context
- **Autonomous Tasks** - Let the AI execute multi-step coding tasks
- **Code Explanation** - Understand any code snippet
- **Code Refactoring** - Get intelligent refactoring suggestions
- **Code Review** - Automated code review with improvements
- **Documentation** - Auto-generate documentation
- **Repository Indexing** - Index your codebase for context-aware responses

## Requirements

- AI Coding Agent API server running (default: `http://localhost:8000`)
- Ollama with `qwen2.5-coder:7b-instruct-q4_K_M` model

## Setup

1. Start the API server:
   ```bash
   python api/server.py
   ```

2. Configure the extension:
   - Open Settings (Ctrl+,)
   - Search for "AI Coding Agent"
   - Set API URL: `http://localhost:8000`

3. Index your repository (optional):
   - Command Palette (Ctrl+Shift+P)
   - Run: "AI Agent: Index Repository"

## Usage

### Chat
- Press `Ctrl+Shift+P`
- Type: "AI Agent: Chat"
- Ask questions!

### Explain Code
1. Select code
2. Right-click → AI Agent → Explain Code

### Refactor Code
1. Select code
2. Right-click → AI Agent → Refactor Code
3. Review and apply suggestions

### Autonomous Task
- Press `Ctrl+Shift+P`
- Type: "AI Agent: Run Autonomous Task"
- Enter task description

## Settings

- `aiCodingAgent.apiUrl` - API server URL (default: `http://localhost:8000`)
- `aiCodingAgent.useRAG` - Use repository context (default: `true`)
- `aiCodingAgent.autoIndex` - Auto-index on startup (default: `false`)
- `aiCodingAgent.streamResponses` - Stream responses (default: `true`)

## License

MIT
