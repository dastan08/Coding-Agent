# 🌐 Phase 4: Advanced Features - Complete!

## ✅ What's New

You now have:
- 🌐 **FastAPI Web Server** - REST API with streaming
- 🔌 **VSCode Extension** - Full IDE integration
- 💡 **IntelliJ IDEA Plugin** - JetBrains support
- 📡 **WebSocket Support** - Real-time communication
- 📝 **Code Review Mode** - Automated reviews
- 📚 **Documentation Generator** - Auto-generate docs

---

## 🎯 Components

### 1. FastAPI Web Server

**Location:** `api/server.py`

**Endpoints:**

```
GET  /                    - API info
GET  /health              - Health check
POST /chat                - Chat with agent
POST /chat/stream         - Stream chat response
POST /autonomous          - Run autonomous task
POST /autonomous/stream   - Stream task execution
POST /search              - Search code
POST /index               - Index repository
GET  /index/stats         - Get index statistics
GET  /model/info          - Get model information
WS   /ws                  - WebSocket connection
```

### 2. VSCode Extension

**Location:** `extensions/vscode/`

**Features:**
- Chat panel
- Autonomous task execution
- Code explanation
- Code refactoring
- Code review
- Documentation generation
- Repository indexing

### 3. IntelliJ IDEA Plugin

**Location:** `extensions/intellij/`

**Features:**
- Tool window for chat
- Editor context menu actions
- Settings panel
- All VSCode features

---

## 🚀 Quick Start

### Start the API Server

```powershell
# Start the server
python -m uvicorn api.server:app --reload --host 0.0.0.0 --port 8000

# Or use the script
python api/server.py
```

**Server will be available at:** `http://localhost:8000`

### Test the API

```powershell
# Health check
curl http://localhost:8000/health

# Chat
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is Python?", "use_rag": false}'

# Search code
curl -X POST http://localhost:8000/search \
  -H "Content-Type: application/json" \
  -d '{"query": "configuration settings", "n_results": 3}'
```

---

## 📦 Install VSCode Extension

### Method 1: From Source

```powershell
# Navigate to extension directory
cd extensions/vscode

# Install dependencies
npm install

# Compile TypeScript
npm run compile

# Package extension
npm install -g vsce
vsce package

# Install .vsix file in VSCode
# Extensions > ... > Install from VSIX
```

### Method 2: Development Mode

```powershell
# Open extension folder in VSCode
code extensions/vscode

# Press F5 to launch Extension Development Host
```

### Configure Extension

1. Open VSCode Settings
2. Search for "AI Coding Agent"
3. Set API URL: `http://localhost:8000`
4. Enable RAG: `true`
5. Enable streaming: `true`

---

## 🔧 Install IntelliJ Plugin

### Build the Plugin

```powershell
# Navigate to plugin directory
cd extensions/intellij

# Build plugin
./gradlew buildPlugin

# Plugin will be in: build/distributions/
```

### Install in IntelliJ

1. Open IntelliJ IDEA
2. Settings > Plugins
3. ⚙️ > Install Plugin from Disk
4. Select the `.zip` file from `build/distributions/`
5. Restart IntelliJ

### Configure Plugin

1. Settings > Tools > AI Coding Agent
2. Set API URL: `http://localhost:8000`
3. Enable RAG
4. Apply settings

---

## 💻 Usage Examples

### VSCode Extension

#### 1. Chat

```
1. Press Ctrl+Shift+P
2. Type "AI Agent: Chat"
3. Chat panel opens
4. Ask questions!
```

#### 2. Explain Code

```
1. Select code
2. Right-click > AI Agent > Explain Code
3. Explanation opens in new tab
```

#### 3. Refactor Code

```
1. Select code
2. Right-click > AI Agent > Refactor Code
3. Review suggestions
4. Apply or reject
```

#### 4. Autonomous Task

```
1. Press Ctrl+Shift+P
2. Type "AI Agent: Run Autonomous Task"
3. Enter task description
4. Watch it execute!
```

### IntelliJ Plugin

#### 1. Open Chat

```
1. View > Tool Windows > AI Coding Agent
2. Chat panel appears on right
3. Start chatting!
```

#### 2. Code Actions

```
1. Select code
2. Right-click > AI Agent > [Action]
3. Choose: Explain, Refactor, Review, or Generate Docs
```

### API Usage

#### Python Client

```python
import requests

# Chat
response = requests.post(
    "http://localhost:8000/chat",
    json={"message": "Explain async/await", "use_rag": True}
)
print(response.json()["response"])

# Autonomous task
response = requests.post(
    "http://localhost:8000/autonomous",
    json={"task": "Add error handling to login function"}
)
result = response.json()
print(f"Plan: {result['plan']}")
print(f"Result: {result['final_answer']}")

# Search code
response = requests.post(
    "http://localhost:8000/search",
    json={"query": "database connection", "n_results": 5}
)
results = response.json()["results"]
for r in results:
    print(f"{r['metadata']['file_path']}:{r['metadata']['start_line']}")
```

#### JavaScript Client

```javascript
// Chat
const response = await fetch('http://localhost:8000/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({
        message: 'What is Python?',
        use_rag: false
    })
});
const data = await response.json();
console.log(data.response);

// Stream chat
const eventSource = new EventSource('http://localhost:8000/chat/stream');
eventSource.onmessage = (event) => {
    if (event.data === '[DONE]') {
        eventSource.close();
        return;
    }
    console.log(event.data);
};
```

---

## 🎨 Advanced Features

### 1. Code Review Mode

```python
# Via API
response = requests.post(
    "http://localhost:8000/chat",
    json={
        "message": f"Review this code:\n\n```python\n{code}\n```",
        "use_rag": False
    }
)
```

### 2. Documentation Generator

```python
# Via API
response = requests.post(
    "http://localhost:8000/chat",
    json={
        "message": f"Generate documentation:\n\n```python\n{code}\n```",
        "use_rag": False
    }
)
```

### 3. WebSocket Real-Time

```python
import asyncio
import websockets
import json

async def chat():
    uri = "ws://localhost:8000/ws"
    async with websockets.connect(uri) as websocket:
        # Send message
        await websocket.send(json.dumps({
            "type": "chat",
            "message": "Hello!",
            "use_rag": True
        }))
        
        # Receive response
        response = await websocket.recv()
        data = json.dumps(response)
        print(data["content"])

asyncio.run(chat())
```

---

## 📊 API Reference

### Chat Endpoint

```
POST /chat
Content-Type: application/json

Request:
{
    "message": "Your question",
    "use_rag": true,
    "stream": false
}

Response:
{
    "response": "AI response",
    "success": true,
    "error": null
}
```

### Autonomous Endpoint

```
POST /autonomous
Content-Type: application/json

Request:
{
    "task": "Task description",
    "max_iterations": 10
}

Response:
{
    "success": true,
    "task": "Task description",
    "task_type": "code_generation",
    "plan": ["step1", "step2", ...],
    "steps_completed": 5,
    "final_answer": "Result",
    "error": null
}
```

### Search Endpoint

```
POST /search
Content-Type: application/json

Request:
{
    "query": "search query",
    "n_results": 5
}

Response:
{
    "success": true,
    "query": "search query",
    "results": [...],
    "count": 5
}
```

---

## 🔧 Configuration

### API Server Settings

Edit `.env`:

```bash
# API Server
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=false
ENABLE_CORS=true

# Performance
MAX_ITERATIONS=10
MAX_EXECUTION_TIME=300
```

### VSCode Extension Settings

```json
{
    "aiCodingAgent.apiUrl": "http://localhost:8000",
    "aiCodingAgent.useRAG": true,
    "aiCodingAgent.autoIndex": false,
    "aiCodingAgent.streamResponses": true
}
```

### IntelliJ Plugin Settings

Settings > Tools > AI Coding Agent:
- API URL: `http://localhost:8000`
- Use RAG: ✓
- Auto-index on startup: ☐
- Stream responses: ✓

---

## 🐛 Troubleshooting

### API Server Won't Start

```powershell
# Check if port is in use
netstat -ano | findstr :8000

# Kill process if needed
taskkill /PID <PID> /F

# Restart server
python api/server.py
```

### VSCode Extension Not Working

```
1. Check API server is running
2. Verify API URL in settings
3. Check browser console (Help > Toggle Developer Tools)
4. Restart VSCode
```

### IntelliJ Plugin Issues

```
1. Check API server is running
2. Verify settings (Settings > Tools > AI Coding Agent)
3. Check IDE logs (Help > Show Log in Explorer)
4. Restart IntelliJ
```

### CORS Errors

```bash
# In .env
ENABLE_CORS=true

# Restart API server
```

---

## 📈 Performance

### API Response Times

```
Endpoint            Expected Time
──────────────────────────────────
/health             < 100ms
/chat               1-3s
/chat/stream        Real-time
/autonomous         10-60s
/search             50-200ms
/index              2-10min
```

### Concurrent Requests

The API server can handle:
- 10-50 concurrent chat requests
- 5-10 concurrent autonomous tasks
- 100+ search requests

---

## 🚀 Deployment

### Production Server

```powershell
# Install production server
pip install gunicorn

# Run with Gunicorn
gunicorn api.server:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["uvicorn", "api.server:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 🎯 Next Steps

### Phase 5: Custom Model Training

- Fine-tune Qwen2.5-Coder on your code
- Create domain-specific model
- Optimize for your use cases

### Future Enhancements

- Multi-agent collaboration
- Advanced code analysis
- Automated testing
- CI/CD integration
- Team collaboration features

---

**Phase 4 Complete!** 🎉

You now have:
- ✅ Production API server
- ✅ VSCode extension
- ✅ IntelliJ plugin
- ✅ WebSocket support
- ✅ Code review & docs

**Start using it:**

```powershell
# Start API server
python api/server.py

# Install extensions
# Use in your IDE!
```

Happy coding! 🚀
