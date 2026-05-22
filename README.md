# 🤖 Local AI Coding Agent

**A production-ready autonomous AI coding assistant optimized for consumer hardware**

## 🎯 What This Is

A **local-first AI coding agent** similar to Cursor/Windsurf/Devin that:
- Runs primarily on your local machine (8GB VRAM optimized)
- Understands entire repositories
- Autonomously plans and executes coding tasks
- Edits multiple files intelligently
- Executes terminal commands safely
- Maintains conversation memory and context
- Uses hybrid local + cloud models strategically

## 🖥️ Optimized For

```
CPU: AMD Ryzen 5 5600X
GPU: AMD Radeon RX 9060 XT (8GB VRAM)
RAM: 16GB DDR4
OS:  Windows (WSL2 recommended for best performance)
```

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE                           │
│         FastAPI + WebSocket + CLI + VSCode Extension        │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│              AGENT ORCHESTRATOR (LangGraph)                 │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐     │
│  │ Planner  │→ │ Executor │→ │ Reviewer │→ │ Reflector│     │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘     │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                MODEL ROUTER (Hybrid)                        │
│  ┌─────────────────────────┐  ┌──────────────────────┐      │
│  │ Local (Primary)         │  │ Claude (Fallback)    │      │
│  │ Qwen2.5-Coder-7B-Q4_K_M │  │ Sonnet 3.5 (complex) │      │
│  │ Via Ollama              │  │ Optional BYOK        │      │
│  └─────────────────────────┘  └──────────────────────┘      │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                   TOOLS LAYER                               │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐        │
│  │File Edit │ │ Terminal │ │   Git    │ │  Search  │        │
│  │  (Safe)  │ │  (Safe)  │ │  Ops     │ │  (Grep)  │        │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘        │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│              KNOWLEDGE & MEMORY                             │
│  ┌────────────────────┐  ┌──────────────────────┐           │
│  │ Vector Store       │  │ Conversation Memory  │           │
│  │ ChromaDB           │  │ SQLite + Redis       │           │
│  │ Code Embeddings    │  │ Long-term context    │           │
│  └────────────────────┘  └──────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

## ⚡ Quick Start

### Prerequisites
```bash
# Install Ollama
winget install Ollama.Ollama

# Install Python 3.11+
winget install Python.Python.3.11

# Install Git
winget install Git.Git
```

### Installation
```bash
# Clone repository
git clone <your-repo>
cd codingAgent

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Pull the optimized model
ollama pull qwen2.5-coder:7b-instruct-q4_K_M

# Initialize database
python scripts/init_db.py

# Start the agent
python main.py
```

### First Run
```bash
# CLI mode
python cli.py "Analyze this repository and suggest improvements"

# Server mode
python server.py
# Then open http://localhost:8000
```

## 📁 Project Structure

```
codingAgent/
├── README.md
├── requirements.txt
├── pyproject.toml
├── .env.example
│
├── main.py                 # Main entry point
├── cli.py                  # CLI interface
├── server.py               # FastAPI server
│
├── agent/                  # Core agent logic
│   ├── __init__.py
│   ├── orchestrator.py     # LangGraph orchestration
│   ├── planner.py          # Task planning
│   ├── executor.py         # Task execution
│   ├── reviewer.py         # Code review
│   └── state.py            # Agent state management
│
├── models/                 # Model management
│   ├── __init__.py
│   ├── router.py           # Hybrid model routing
│   ├── local.py            # Ollama integration
│   ├── claude.py           # Claude API (optional)
│   └── embeddings.py       # Embedding models
│
├── tools/                  # Agent tools
│   ├── __init__.py
│   ├── file_ops.py         # File operations
│   ├── terminal.py         # Terminal execution
│   ├── git_ops.py          # Git operations
│   ├── search.py           # Code search
│   └── browser.py          # Web search (optional)
│
├── knowledge/              # RAG and memory
│   ├── __init__.py
│   ├── indexer.py          # Repository indexing
│   ├── retriever.py        # Semantic search
│   ├── embedder.py         # Embedding pipeline
│   └── memory.py           # Conversation memory
│
├── training/               # Model fine-tuning
│   ├── __init__.py
│   ├── prepare_data.py     # Dataset preparation
│   ├── train.py            # QLoRA training
│   ├── evaluate.py         # Model evaluation
│   └── datasets/           # Training data
│
├── api/                    # API layer
│   ├── __init__.py
│   ├── routes.py           # FastAPI routes
│   ├── websocket.py        # Streaming responses
│   └── schemas.py          # Pydantic models
│
├── utils/                  # Utilities
│   ├── __init__.py
│   ├── config.py           # Configuration
│   ├── logger.py           # Logging
│   └── safety.py           # Safety checks
│
├── scripts/                # Setup scripts
│   ├── init_db.py
│   ├── download_model.py
│   └── benchmark.py
│
├── tests/                  # Tests
│   ├── test_agent.py
│   ├── test_tools.py
│   └── test_models.py
│
└── data/                   # Runtime data
    ├── chroma/             # Vector database
    ├── memory/             # Conversation history
    └── cache/              # Model cache
```

## 🎯 Features

### Phase 1: Basic Coding Assistant ✅
- [x] Local model inference (Qwen2.5-Coder)
- [x] File reading and editing
- [x] Code search and navigation
- [x] Basic conversation memory

### Phase 2: Repository-Aware Agent 🚧
- [x] Full repository indexing
- [x] Semantic code search (RAG)
- [x] Multi-file understanding
- [x] Git integration

### Phase 3: Autonomous Workflows 📋
- [ ] Task planning and decomposition
- [ ] Multi-step execution
- [ ] Terminal command execution
- [ ] Self-correction loops

### Phase 4: Advanced Agent 🔮
- [ ] Multi-agent collaboration
- [ ] Advanced reasoning
- [ ] Code review mode
- [ ] Documentation generation

### Phase 5: Custom Model 🧠
- [ ] Fine-tuned personal coding model
- [ ] Optimized for your coding style
- [ ] Repository-specific knowledge

## 🔧 Configuration

Edit `.env`:
```bash
# Model Configuration
PRIMARY_MODEL=qwen2.5-coder:7b-instruct-q4_K_M
FALLBACK_MODEL=claude  # optional
OLLAMA_HOST=http://localhost:11434

# Claude API (optional, for complex tasks)
ANTHROPIC_API_KEY=your_key_here

# Performance
MAX_CONTEXT_LENGTH=8192
TEMPERATURE=0.2
TOP_P=0.95

# Safety
ALLOW_TERMINAL_EXECUTION=true
REQUIRE_CONFIRMATION=true
MAX_FILE_SIZE_MB=10
```

## 📊 Performance Expectations

### Local Model (Qwen2.5-Coder-7B-Q4_K_M)
- **VRAM Usage:** ~4.5GB
- **Inference Speed:** 15-25 tokens/sec (CPU fallback: 5-10 t/s)
- **Context Window:** 32K tokens (use 8K for speed)
- **Quality:** Comparable to GPT-3.5 for coding, better for some tasks

### Hybrid Mode
- **Simple tasks:** Local model (free, fast)
- **Complex architecture:** Claude Sonnet (paid, high quality)
- **Cost savings:** ~80% vs. full Claude usage

## 🧠 Custom Model Training

### Fine-tuning Your Own Model

```bash
# Prepare your coding dataset
python training/prepare_data.py --source ./my_repos

# Start QLoRA fine-tuning (optimized for 8GB VRAM)
python training/train.py \
  --base_model qwen2.5-coder:7b \
  --dataset ./training/datasets/my_data.jsonl \
  --output ./models/my_coding_model \
  --batch_size 1 \
  --gradient_accumulation 8 \
  --lora_r 16 \
  --lora_alpha 32

# Expected training time: 2-6 hours for 10K examples
```

### What You Can Achieve
- **Personalized coding style** matching your preferences
- **Repository-specific knowledge** for your projects
- **Domain expertise** (e.g., web dev, ML, systems)
- **Instruction following** tuned to your workflow

## 🚀 Usage Examples

### CLI Mode
```bash
# Ask a question
python cli.py "Explain the authentication flow in this repo"

# Request a task
python cli.py "Add error handling to all API endpoints"

# Code review
python cli.py "Review the changes in src/api/routes.py"

# Autonomous mode
python cli.py --autonomous "Build a user management system with CRUD operations"
```

### Python API
```python
from agent import CodingAgent

agent = CodingAgent(
    model="qwen2.5-coder:7b-instruct-q4_K_M",
    repo_path="./my_project"
)

# Simple query
response = agent.chat("How does the caching system work?")

# Autonomous task
result = agent.execute_task(
    "Refactor the database layer to use async/await",
    autonomous=True,
    max_steps=10
)

# Code review
review = agent.review_changes("feature-branch")
```

### Web Interface
```bash
python server.py
# Open http://localhost:8000
```

## 🛡️ Safety Features

- **Sandboxed terminal execution** with approval prompts
- **File operation limits** (size, type, location)
- **Git safety** (branch protection, backup before changes)
- **Rollback capability** for all file modifications
- **Audit logging** of all agent actions

## 📈 Roadmap

### Immediate (Week 1-2)
- [x] Core agent framework
- [x] Local model integration
- [x] Basic tools (file, search)
- [ ] Repository indexing

### Short-term (Month 1)
- [ ] Autonomous task execution
- [ ] Terminal integration
- [ ] Memory system
- [ ] Web interface

### Medium-term (Month 2-3)
- [ ] Fine-tuned custom model
- [ ] Multi-agent workflows
- [ ] VSCode extension
- [ ] Advanced RAG

### Long-term (Month 4+)
- [ ] Multi-modal support (images, diagrams)
- [ ] Collaborative coding
- [ ] CI/CD integration
- [ ] Plugin system

## 🤝 Contributing

This is a personal project, but suggestions welcome!

## 📄 License

MIT License - Use freely, build amazing things!

## 🙏 Acknowledgments

Built on top of:
- **Qwen2.5-Coder** by Alibaba Cloud
- **Ollama** for local inference
- **LangGraph** for agent orchestration
- **ChromaDB** for vector storage
- **Unsloth** for efficient fine-tuning

---

**Built with ❤️ for developers who want AI coding assistants without the cloud dependency**
