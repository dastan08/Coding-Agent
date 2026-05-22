# 🚀 Complete Setup Guide

This guide will walk you through setting up your local AI coding agent from scratch.

## Prerequisites

### 1. Install Python 3.11+

```powershell
# Windows (using winget)
winget install Python.Python.3.11

# Verify installation
python --version  # Should show 3.11 or higher
```

### 2. Install Ollama

```powershell
# Windows
winget install Ollama.Ollama

# Verify installation
ollama --version
```

### 3. Install Git

```powershell
# Windows
winget install Git.Git

# Verify
git --version
```

### 4. (Optional) Install Redis

Only needed if you want caching enabled.

```powershell
# Windows - Download from: https://github.com/microsoftarchive/redis/releases
# Or use WSL2 for better Redis support
```

---

## Step 1: Clone and Setup Project

```powershell
# Navigate to your projects directory
cd d:\git

# Clone the repository (or use existing folder)
cd codingAgent

# Create virtual environment
python -m venv venv

# Activate virtual environment
.\venv\Scripts\activate

# Upgrade pip
python -m pip install --upgrade pip
```

---

## Step 2: Install Dependencies

```powershell
# Install core dependencies
pip install -r requirements.txt

# For AMD GPU support (optional, experimental)
# pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm5.7

# For Claude integration (optional)
pip install langchain-anthropic
```

---

## Step 3: Download Models

### Pull Qwen2.5-Coder (Primary Model)

```powershell
# Pull the recommended quantized model (~4.5GB)
ollama pull qwen2.5-coder:7b-instruct-q4_K_M

# Verify it's downloaded
ollama list
```

### Pull Embedding Model

```powershell
# Pull the embedding model (~500MB)
ollama pull nomic-embed-text

# Verify
ollama list
```

**Expected output:**
```
NAME                                    ID              SIZE
qwen2.5-coder:7b-instruct-q4_K_M       abc123def       4.5 GB
nomic-embed-text:latest                xyz789abc       500 MB
```

---

## Step 4: Configure Environment

```powershell
# Copy example environment file
copy .env.example .env

# Edit .env with your preferred editor
notepad .env
```

### Minimal Configuration

Edit `.env`:

```bash
# Required
PRIMARY_MODEL=qwen2.5-coder:7b-instruct-q4_K_M
EMBEDDING_MODEL=nomic-embed-text
WORKSPACE_ROOT=d:/git/codingAgent

# Optional - only if using Claude
# ANTHROPIC_API_KEY=your_key_here
# FALLBACK_MODEL=claude-3-5-sonnet-20241022
```

---

## Step 5: Initialize Database

```powershell
# Create necessary directories and initialize ChromaDB
python scripts/init_db.py
```

This will:
- Create `data/` directory structure
- Initialize ChromaDB vector database
- Create SQLite database for memory
- Set up logging directories

---

## Step 6: Test Installation

### Test Ollama Connection

```powershell
# Test if Ollama is running
ollama list

# Test model inference
ollama run qwen2.5-coder:7b-instruct-q4_K_M "Write a hello world in Python"
```

### Test Python Setup

```powershell
# Run tests
pytest tests/ -v

# Or test individual components
python -c "from models import LocalModel; m = LocalModel(); print(m.check_model_available())"
```

---

## Step 7: First Run

### CLI Mode

```powershell
# Simple question
python cli.py "Explain what this repository does"

# Code generation
python cli.py "Create a simple FastAPI hello world endpoint"

# File analysis
python cli.py "Review the code in utils/config.py"
```

### Server Mode

```powershell
# Start the API server
python server.py

# In another terminal, test the API
curl http://localhost:8000/health
```

Then open http://localhost:8000 in your browser.

---

## Performance Optimization

### For AMD GPUs

1. **Install ROCm** (if not already installed):
   - Download from: https://www.amd.com/en/graphics/servers-solutions-rocm
   - Follow AMD's installation guide

2. **Configure Ollama for GPU**:
   ```powershell
   # Set environment variable
   $env:OLLAMA_NUM_GPU = "1"
   
   # Restart Ollama service
   # (May need to restart from Services or reboot)
   ```

3. **Verify GPU Usage**:
   ```powershell
   # Run model and check GPU utilization
   # Use AMD's monitoring tools or Task Manager
   ```

### Memory Optimization

If you experience memory issues:

1. **Reduce context window** in `.env`:
   ```bash
   OLLAMA_NUM_CTX=4096  # Instead of 8192
   ```

2. **Use smaller quantization**:
   ```powershell
   # Try Q3 or Q4 instead of Q5/Q6
   ollama pull qwen2.5-coder:7b-instruct-q3_K_M
   ```

3. **Disable Redis caching** in `.env`:
   ```bash
   ENABLE_REDIS_CACHE=false
   ```

---

## Troubleshooting

### Ollama Not Running

```powershell
# Check if Ollama service is running
Get-Service Ollama

# Start Ollama service
Start-Service Ollama

# Or run Ollama manually
ollama serve
```

### Model Not Found

```powershell
# List available models
ollama list

# Pull missing model
ollama pull qwen2.5-coder:7b-instruct-q4_K_M
```

### Import Errors

```powershell
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Or install specific package
pip install langchain langgraph ollama
```

### Slow Inference

**Symptoms:** Very slow token generation (< 5 tokens/sec)

**Solutions:**
1. Check if GPU is being used:
   ```powershell
   # Check Ollama logs
   ollama ps
   ```

2. Reduce context window:
   ```bash
   OLLAMA_NUM_CTX=4096
   ```

3. Use smaller model:
   ```powershell
   ollama pull qwen2.5-coder:3b-instruct-q4_K_M
   ```

### Out of Memory

**Symptoms:** Crashes or "out of memory" errors

**Solutions:**
1. Use smaller quantization (Q3 or Q4)
2. Reduce batch size in `.env`
3. Close other applications
4. Reduce context window

---

## Next Steps

### 1. Index Your Repository

```powershell
# Index the current repository
python scripts/index_repo.py --path .

# Index another repository
python scripts/index_repo.py --path d:/git/my-project
```

### 2. Try Advanced Features

```powershell
# Autonomous task execution
python cli.py --autonomous "Add error handling to all API endpoints"

# Code review mode
python cli.py --review "feature-branch"

# Multi-file refactoring
python cli.py "Refactor the database layer to use async/await"
```

### 3. Fine-tune Your Own Model

See `TRAINING.md` for detailed instructions on creating your custom coding model.

---

## Performance Benchmarks

Expected performance on your hardware (Ryzen 5 5600X, 16GB RAM, RX 9060 XT 8GB):

### Inference Speed
```
Model                           Tokens/sec   VRAM Usage
─────────────────────────────────────────────────────────
Qwen2.5-Coder-7B-Q4_K_M        15-25        4.5 GB
Qwen2.5-Coder-7B-Q5_K_M        12-20        5.5 GB
Qwen2.5-Coder-3B-Q4_K_M        30-45        2.5 GB
```

### Embedding Speed
```
Operation                       Speed
────────────────────────────────────────
Single document embedding       50-100 ms
Batch (32 documents)            500-800 ms
Repository indexing (1000 files) 2-5 min
```

### RAG Retrieval
```
Operation                       Speed
────────────────────────────────────────
Semantic search (top-5)         50-150 ms
Full repo search                100-300 ms
```

---

## Recommended Workflow

### For Daily Coding

1. **Start server in background:**
   ```powershell
   python server.py &
   ```

2. **Use CLI for quick tasks:**
   ```powershell
   python cli.py "Explain this function"
   ```

3. **Use web interface for complex tasks:**
   - Open http://localhost:8000
   - Better for multi-turn conversations

### For Large Refactoring

1. **Index repository first:**
   ```powershell
   python scripts/index_repo.py
   ```

2. **Use autonomous mode:**
   ```powershell
   python cli.py --autonomous "Your complex task"
   ```

3. **Review changes before committing:**
   ```powershell
   git diff
   ```

---

## Cost Comparison

### Monthly Usage Estimate (Heavy Use)

```
Scenario                        Cost
─────────────────────────────────────────────
100% Local (Qwen)              $0.00
90% Local + 10% Claude         $15-30
50% Local + 50% Claude         $75-100
100% Claude                    $150-200
```

**Recommendation:** Use local model for 90% of tasks, Claude for complex architecture/debugging.

---

## Support

### Getting Help

1. **Check logs:**
   ```powershell
   type logs\agent.log
   ```

2. **Enable debug logging:**
   ```bash
   # In .env
   LOG_LEVEL=DEBUG
   ```

3. **Run diagnostics:**
   ```powershell
   python scripts/diagnostics.py
   ```

### Common Issues

See `TROUBLESHOOTING.md` for detailed solutions to common problems.

---

## What's Next?

- ✅ Basic setup complete
- ⏭️ Read `TRAINING.md` to create your custom model
- ⏭️ Read `USAGE.md` for advanced features
- ⏭️ Read `API.md` for API documentation
- ⏭️ Check `examples/` for code samples

**You're ready to start coding with your AI assistant!** 🎉
