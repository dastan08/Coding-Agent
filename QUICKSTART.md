# ⚡ Quick Start Guide

Get your AI coding agent running in **15 minutes**.

---

## 🎯 What You'll Get

A **local AI coding assistant** that:
- Runs on your PC (no cloud required)
- Answers coding questions
- Reads and writes code
- Understands your codebase
- Costs $0 to run

---

## 📋 Prerequisites (5 minutes)

### 1. Install Ollama

```powershell
winget install Ollama.Ollama
```

### 2. Install Python 3.11+

```powershell
winget install Python.Python.3.11
```

### 3. Verify Installations

```powershell
ollama --version
python --version
```

---

## 🚀 Setup (5 minutes)

### 1. Navigate to Project

```powershell
cd d:\git\codingAgent
```

### 2. Create Virtual Environment

```powershell
python -m venv venv
.\venv\Scripts\activate
```

### 3. Install Dependencies

```powershell
pip install -r requirements.txt
```

---

## 🤖 Download Models (5 minutes)

### Pull Primary Model (~4.5GB)

```powershell
ollama pull qwen2.5-coder:7b-instruct-q4_K_M
```

### Pull Embedding Model (~500MB)

```powershell
ollama pull nomic-embed-text
```

**Wait for downloads to complete...**

---

## ⚙️ Initialize (1 minute)

```powershell
# Copy environment file
copy .env.example .env

# Initialize databases
python scripts/init_db.py
```

---

## ✨ First Run

### Try It Now!

```powershell
# Ask a question
python cli.py "Explain how async/await works in Python"

# Interactive mode
python cli.py -i
```

### Example Session

```
You: Explain how async/await works in Python

Assistant:
Async/await in Python provides a way to write asynchronous code that looks
synchronous. Here's how it works:

1. **async def** - Defines a coroutine function
2. **await** - Pauses execution until the awaited task completes
3. **asyncio** - Event loop that manages coroutines

Example:
```python
import asyncio

async def fetch_data():
    await asyncio.sleep(1)  # Simulates I/O operation
    return "Data fetched"

async def main():
    result = await fetch_data()
    print(result)

asyncio.run(main())
```

Benefits:
- Non-blocking I/O operations
- Better performance for I/O-bound tasks
- Cleaner code than callbacks
```

---

## 🎨 What Can You Do?

### Code Explanation
```powershell
python cli.py "Explain the code in utils/config.py"
```

### Code Generation
```powershell
python cli.py "Create a FastAPI endpoint for user authentication"
```

### Code Review
```powershell
python cli.py "Review this function and suggest improvements: [paste code]"
```

### Debugging Help
```powershell
python cli.py "Why am I getting a KeyError in this code?"
```

### Architecture Questions
```powershell
python cli.py "What's the best way to structure a microservices project?"
```

---

## 📊 Performance Check

### Verify Everything Works

```powershell
# Check model info
python cli.py --model-info
```

**Expected output:**
```
╭─────────── Model Information ───────────╮
│ Active Models                           │
│                                         │
│ Local Model:                            │
│   Name: qwen2.5-coder:7b-instruct-...  │
│   Context: 8192 tokens                  │
│                                         │
│ Claude Available: False                 │
╰─────────────────────────────────────────╯
```

### Performance Expectations

**On your hardware (Ryzen 5 5600X, 16GB RAM, RX 9060 XT 8GB):**

```
Metric                  Expected
─────────────────────────────────────
Response time           1-2 seconds
Token generation        15-25 tok/s
VRAM usage              4-5 GB
RAM usage               2-3 GB
```

---

## 🔧 Troubleshooting

### Model Not Found

```powershell
# List available models
ollama list

# Pull if missing
ollama pull qwen2.5-coder:7b-instruct-q4_K_M
```

### Ollama Not Running

```powershell
# Check service
Get-Service Ollama

# Start service
Start-Service Ollama
```

### Slow Performance

**If getting < 10 tokens/sec:**

1. Check GPU usage in Task Manager
2. Try smaller model: `ollama pull qwen2.5-coder:3b-instruct-q4_K_M`
3. Reduce context in `.env`: `OLLAMA_NUM_CTX=4096`

### Import Errors

```powershell
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

---

## 🎯 Next Steps

### 1. Explore Features

```powershell
# Try interactive mode
python cli.py -i

# Ask about this project
python cli.py "What does this coding agent do?"

# Get coding help
python cli.py "Write a binary search algorithm in Python"
```

### 2. Index Your Repository

```powershell
# Index current repo (coming in Phase 2)
python scripts/index_repo.py --path .
```

### 3. Read Documentation

- **`README.md`** - Project overview
- **`SETUP.md`** - Detailed setup guide
- **`ARCHITECTURE.md`** - Technical architecture
- **`TRAINING.md`** - Train your own model
- **`ROADMAP.md`** - Development roadmap

### 4. Optional: Add Claude Fallback

For complex tasks, you can add Claude as a fallback:

```powershell
# Edit .env
notepad .env

# Add:
# ANTHROPIC_API_KEY=your_key_here
# FALLBACK_MODEL=claude-3-5-sonnet-20241022

# Install Claude integration
pip install langchain-anthropic
```

### 5. Train Your Own Model

See `TRAINING.md` for creating a personalized coding model.

---

## 💡 Tips

### Get Better Results

1. **Be specific** - "Add error handling to the login function" vs "improve code"
2. **Provide context** - Include relevant code snippets
3. **Iterate** - Use interactive mode for back-and-forth
4. **Use examples** - "Like this: [example]"

### Save Money

```
Task Type              Use
────────────────────────────────────────
Simple questions       Local (free)
Code generation        Local (free)
Refactoring            Local (free)
Complex architecture   Claude ($0.05)
Deep debugging         Claude ($0.08)

Monthly cost: $0-30 (vs $150+ for full Claude)
```

### Optimize Performance

1. **Close other apps** - Free up VRAM
2. **Use smaller context** - Faster responses
3. **Batch questions** - Interactive mode is faster
4. **Cache results** - Enable Redis for repeated queries

---

## 🎉 You're Ready!

Your AI coding agent is now running locally!

**What you have:**
- ✅ Local AI coding assistant
- ✅ Zero ongoing costs
- ✅ Privacy (all local)
- ✅ Fast responses (15-25 tok/s)
- ✅ Production-ready architecture

**What's next:**
- 🚧 Repository indexing (Phase 2)
- 🚧 Autonomous workflows (Phase 3)
- 🚧 Web interface (Phase 4)
- 🚧 Custom model (Phase 5)

---

## 📞 Need Help?

### Check Logs
```powershell
type logs\agent.log
```

### Enable Debug Mode
```bash
# In .env
LOG_LEVEL=DEBUG
```

### Common Issues
See `TROUBLESHOOTING.md` for detailed solutions.

---

## 🚀 Start Coding!

```powershell
# Interactive mode - best for exploration
python cli.py -i

# Single question
python cli.py "Your question here"

# Get help
python cli.py --help
```

**Happy coding with your AI assistant!** 🤖✨
