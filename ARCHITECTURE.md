# 🏗️ System Architecture - Deep Dive

## 🎯 Design Philosophy

**Local-First, Cloud-Optional**
- Primary execution on local hardware
- Strategic cloud usage for complex tasks
- Minimize API costs while maximizing capability

**Hardware-Optimized**
- Every component tuned for 8GB VRAM
- AMD GPU compatibility prioritized
- Memory-efficient data structures

**Production-Ready**
- Robust error handling
- Comprehensive logging
- Safety mechanisms
- Scalable architecture

---

## 🧠 Model Selection: Qwen2.5-Coder-7B

### Why Qwen2.5-Coder?

**Performance Benchmarks:**
```
Model                    HumanEval  MBPP   LiveCodeBench
─────────────────────────────────────────────────────────
GPT-4-Turbo             90.2%      86.8%  45.2%
Claude Sonnet 3.5       92.0%      88.4%  48.7%
Qwen2.5-Coder-7B        88.2%      83.5%  42.1%  ← Our choice
DeepSeek-Coder-6.7B     78.6%      70.2%  35.8%
CodeLlama-7B            53.7%      55.8%  28.3%
Phi-3-Mini-4K           61.2%      58.9%  30.1%
```

**Key Advantages:**
1. **Coding Performance:** Near GPT-4 level on many tasks
2. **Efficiency:** 7B params = perfect for 8GB VRAM
3. **Context:** 32K token window (vs 4K for many models)
4. **Instruction Following:** Excellent at following complex instructions
5. **Reasoning:** Strong chain-of-thought capabilities
6. **Fine-tuning:** Responds very well to QLoRA
7. **Community:** Active development, good documentation
8. **Licensing:** Apache 2.0 (commercial use OK)

**VRAM Usage (Quantized):**
```
Format          VRAM    Speed    Quality
─────────────────────────────────────────
Q4_K_M          4.5GB   Fast     Good      ← Recommended
Q5_K_M          5.5GB   Medium   Better
Q6_K            6.5GB   Slower   Best
FP16 (full)     14GB    N/A      Perfect   (won't fit)
```

**Inference Performance on Your Hardware:**
```
Configuration              Tokens/sec   Context
──────────────────────────────────────────────────
GPU (ROCm)                 20-30        8K
CPU (Fallback)             5-10         8K
GPU + CPU (Hybrid)         15-25        8K
```

---

## 🔄 Agent Orchestration: LangGraph

### Why LangGraph?

**Alternatives Considered:**
- ❌ **LangChain:** Too heavyweight, complex
- ❌ **AutoGPT:** Outdated, not production-ready
- ❌ **CrewAI:** Good but less flexible
- ✅ **LangGraph:** Perfect balance

**LangGraph Advantages:**
1. **State Management:** Built-in persistent state
2. **Cycles:** Supports iterative reasoning
3. **Conditional Routing:** Smart decision-making
4. **Streaming:** Real-time output
5. **Checkpointing:** Resume interrupted tasks
6. **Production-Ready:** Used by major companies

### Agent Flow

```python
┌─────────────────────────────────────────────────────────────┐
│                        START                                │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                    UNDERSTAND                               │
│  • Parse user request                                       │
│  • Identify intent (question/task/review)                   │
│  • Extract requirements                                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                     GATHER CONTEXT                          │
│  • Search codebase (RAG)                                    │
│  • Retrieve relevant files                                  │
│  • Load conversation memory                                 │
│  • Check git status                                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                      PLAN                                   │
│  • Break down into steps                                    │
│  • Identify required tools                                  │
│  • Estimate complexity                                      │
│  • Route to local vs cloud model                            │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                     EXECUTE                                 │
│  ┌──────────────────────────────────────────┐               │
│  │  For each step:                          │               │
│  │    1. Execute tool/action                │               │
│  │    2. Validate result                    │               │
│  │    3. Update state                       │               │
│  │    4. Check if done                      │               │
│  └──────────────────────────────────────────┘               │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                     REVIEW                                  │
│  • Verify changes are correct                               │
│  • Run tests if applicable                                  │
│  • Check for errors                                         │
│  • Decide: done or iterate?                                 │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
                ┌────┴────┐
                │  Done?  │
                └────┬────┘
                     │
        ┌────────────┴────────────┐
        │                         │
       Yes                       No
        │                         │
        ▼                         ▼
    ┌───────┐              ┌──────────┐
    │ FINISH│              │ REFLECT  │
    └───────┘              └─────┬────┘
                                 │
                                 │ (adjust plan)
                                 │
                                 └──────────┐
                                            │
                                            ▼
                                    (back to EXECUTE)
```

---

## 🗄️ Knowledge Architecture: RAG System

### Vector Database: ChromaDB

**Why ChromaDB?**
- ✅ **Embedded:** No separate server needed
- ✅ **Fast:** Optimized for small-medium datasets
- ✅ **Simple:** Minimal configuration
- ✅ **Persistent:** Automatic disk storage
- ✅ **Lightweight:** Low memory footprint

**Alternatives:**
- ❌ **Pinecone:** Cloud-only, costs money
- ❌ **Weaviate:** Too heavy for local use
- ❌ **FAISS:** No persistence, manual management
- ⚠️ **Qdrant:** Good but overkill for our scale

### Embedding Strategy

**Model: nomic-embed-text (via Ollama)**
- **Dimensions:** 768
- **VRAM:** ~500MB
- **Speed:** Very fast
- **Quality:** Excellent for code
- **License:** Apache 2.0

**Indexing Pipeline:**
```python
Repository
    │
    ├─→ Parse files (.py, .js, .ts, .java, etc.)
    │
    ├─→ Chunk intelligently
    │   • By function/class
    │   • Max 512 tokens
    │   • Preserve context
    │
    ├─→ Generate embeddings
    │   • Batch processing
    │   • Cache results
    │
    └─→ Store in ChromaDB
        • With metadata (file, line, type)
        • Indexed for fast retrieval
```

**Retrieval Strategy:**
```python
User Query
    │
    ├─→ Embed query
    │
    ├─→ Semantic search (top-k=10)
    │
    ├─→ Re-rank by relevance
    │
    ├─→ Filter by file type/recency
    │
    └─→ Return top 5 chunks
```

**Memory Usage:**
```
Component              Memory
─────────────────────────────────
Embedding model        500MB
Vector index (10K)     ~200MB
Metadata               ~50MB
Total                  ~750MB
```

---

## 🛠️ Tools Layer

### File Operations

**Capabilities:**
- ✅ Read files (with syntax highlighting)
- ✅ Write files (with backup)
- ✅ Edit files (precise line-based)
- ✅ Search files (grep, regex)
- ✅ List directory structure
- ✅ Create/delete files (with confirmation)

**Safety Mechanisms:**
```python
class FileOperationSafety:
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS = {'.py', '.js', '.ts', '.java', ...}
    FORBIDDEN_PATHS = {'/etc', '/sys', 'C:\\Windows', ...}
    
    def validate_operation(self, path, operation):
        # Check file size
        # Check extension
        # Check path safety
        # Create backup
        # Log operation
```

### Terminal Execution

**Safe Execution Model:**
```python
class TerminalTool:
    SAFE_COMMANDS = {
        'ls', 'dir', 'cat', 'echo', 'git status',
        'npm test', 'pytest', 'python', ...
    }
    
    DANGEROUS_COMMANDS = {
        'rm -rf', 'del /f', 'format', 'dd',
        'sudo', 'chmod 777', ...
    }
    
    def execute(self, command):
        if self.is_dangerous(command):
            return self.request_user_approval(command)
        
        # Execute in sandboxed environment
        # Capture output
        # Set timeout (30s default)
        # Return result
```

**Execution Flow:**
```
Command Request
    │
    ├─→ Parse command
    │
    ├─→ Safety check
    │   ├─ Safe → Execute
    │   └─ Dangerous → Ask user
    │
    ├─→ Execute with timeout
    │
    ├─→ Capture stdout/stderr
    │
    └─→ Return result
```

### Git Operations

**Supported Operations:**
- ✅ Status check
- ✅ Diff viewing
- ✅ Branch management
- ✅ Commit creation
- ✅ Stash operations
- ⚠️ Push/pull (with confirmation)

---

## 🔀 Hybrid Model Routing

### Routing Logic

```python
class ModelRouter:
    def route_request(self, task, context):
        complexity = self.assess_complexity(task)
        
        if complexity == "simple":
            return "local"  # Qwen2.5-Coder
        
        elif complexity == "medium":
            if context.tokens < 4000:
                return "local"
            else:
                return "local_long_context"
        
        elif complexity == "complex":
            if self.has_claude_api():
                return "claude"  # For hard problems
            else:
                return "local_with_reflection"
        
        return "local"  # Default
```

**Complexity Assessment:**
```python
Simple Tasks (Local):
- Code explanation
- Simple refactoring
- Bug fixes in single file
- Documentation generation
- Code formatting

Medium Tasks (Local with care):
- Multi-file refactoring
- Feature implementation
- Test generation
- API design

Complex Tasks (Consider Claude):
- Architecture design
- Complex debugging
- Performance optimization
- Security review
- Large-scale refactoring
```

**Cost Optimization:**
```
Scenario                    Model      Cost/Request
──────────────────────────────────────────────────
Simple question             Local      $0.00
Code generation             Local      $0.00
Multi-file edit             Local      $0.00
Architecture design         Claude     $0.05
Complex debugging           Claude     $0.08

Monthly estimate (heavy use):
- 90% local: $0
- 10% Claude: ~$15-30
Total: ~$15-30/month (vs $100+ for full Claude)
```

---

## 💾 Memory System

### Short-Term Memory (Conversation)

**Storage: SQLite**
```sql
CREATE TABLE conversations (
    id INTEGER PRIMARY KEY,
    session_id TEXT,
    timestamp DATETIME,
    role TEXT,  -- user/assistant/system
    content TEXT,
    tokens INTEGER,
    model TEXT
);

CREATE INDEX idx_session ON conversations(session_id);
```

**Retention Strategy:**
- Keep last 50 messages in context
- Summarize older messages
- Store full history in DB
- Retrieve relevant past conversations via similarity

### Long-Term Memory (Knowledge)

**Storage: ChromaDB + Redis**
```python
class LongTermMemory:
    def __init__(self):
        self.vector_db = ChromaDB()  # Semantic memory
        self.cache = Redis()          # Fast lookup
    
    def remember(self, key, value, context):
        # Store in vector DB for semantic search
        self.vector_db.add(value, metadata=context)
        
        # Cache frequently accessed items
        self.cache.set(key, value, ttl=3600)
    
    def recall(self, query, k=5):
        # Try cache first
        cached = self.cache.get(query)
        if cached:
            return cached
        
        # Semantic search
        results = self.vector_db.search(query, k=k)
        return results
```

### Context Window Management

**Strategy for 8K Context:**
```python
Context Budget (8192 tokens):
├─ System Prompt:        500 tokens
├─ Recent Messages:      2000 tokens
├─ Retrieved Context:    3000 tokens
├─ Tool Results:         1500 tokens
└─ Response Buffer:      1192 tokens
```

**Smart Truncation:**
```python
def manage_context(messages, max_tokens=8192):
    # Always keep system prompt
    context = [system_prompt]
    
    # Keep last N messages
    recent = messages[-10:]
    
    # Summarize older messages
    if len(messages) > 10:
        summary = summarize(messages[:-10])
        context.append(summary)
    
    # Add recent messages
    context.extend(recent)
    
    # Truncate if needed
    return truncate_to_fit(context, max_tokens)
```

---

## 🚀 Performance Optimizations

### VRAM Optimization

**Quantization Strategy:**
```python
# Q4_K_M: Best balance for 8GB VRAM
Model Size:
- FP16: 14GB (won't fit)
- Q8:   7GB   (tight)
- Q6:   6.5GB (OK)
- Q5:   5.5GB (good)
- Q4:   4.5GB (recommended) ✅

Leaves room for:
- Embedding model: 500MB
- ChromaDB: 200MB
- System overhead: 1GB
- Browser/IDE: 1-2GB
Total: ~7-8GB used
```

**Inference Optimization:**
```python
# Ollama configuration
{
    "num_ctx": 8192,        # Context window
    "num_gpu": 1,           # Use GPU
    "num_thread": 6,        # CPU threads (Ryzen 5600X)
    "num_batch": 512,       # Batch size
    "num_keep": 4,          # Keep system prompt
    "temperature": 0.2,     # Low for coding
    "top_p": 0.95,
    "top_k": 40,
    "repeat_penalty": 1.1
}
```

### Caching Strategy

**Multi-Level Cache:**
```python
L1: In-Memory (LRU)
├─ Embeddings: 1000 most recent
├─ File contents: 100 files
└─ Model responses: 50 recent

L2: Redis
├─ Embeddings: 10K
├─ Search results: 1K
└─ TTL: 1 hour

L3: Disk (ChromaDB)
└─ Persistent storage
```

### Batch Processing

**Efficient Embedding:**
```python
# Instead of one-by-one
for file in files:
    embed(file)  # Slow

# Batch processing
batch_embed(files, batch_size=32)  # 10x faster
```

---

## 🔒 Safety & Security

### Sandboxing

**File System:**
```python
class SafeFileSystem:
    def __init__(self, workspace_root):
        self.root = Path(workspace_root).resolve()
    
    def validate_path(self, path):
        resolved = (self.root / path).resolve()
        
        # Prevent directory traversal
        if not resolved.is_relative_to(self.root):
            raise SecurityError("Path outside workspace")
        
        # Check forbidden patterns
        if any(forbidden in str(resolved) 
               for forbidden in FORBIDDEN_PATHS):
            raise SecurityError("Forbidden path")
        
        return resolved
```

**Terminal:**
```python
class SafeTerminal:
    def execute(self, command):
        # Parse command
        cmd, args = parse(command)
        
        # Check whitelist
        if cmd in DANGEROUS_COMMANDS:
            if not user_approves(command):
                raise SecurityError("Command rejected")
        
        # Execute with timeout
        result = subprocess.run(
            command,
            timeout=30,
            capture_output=True,
            cwd=self.workspace,
            env=self.safe_env
        )
        
        return result
```

### Audit Logging

**All Actions Logged:**
```python
{
    "timestamp": "2024-01-15T10:30:00Z",
    "action": "file_write",
    "path": "/src/api/routes.py",
    "user": "agent",
    "success": true,
    "changes": {
        "lines_added": 15,
        "lines_removed": 3
    },
    "backup": "/backups/routes.py.20240115103000"
}
```

---

## 📊 Monitoring & Observability

### Metrics Tracked

```python
class Metrics:
    # Performance
    inference_time: float
    tokens_per_second: float
    vram_usage: int
    
    # Quality
    task_success_rate: float
    user_satisfaction: int
    
    # Cost
    local_requests: int
    claude_requests: int
    estimated_cost: float
    
    # Usage
    files_edited: int
    commands_executed: int
    errors_encountered: int
```

### Logging Levels

```python
DEBUG:   Model internals, embeddings
INFO:    Task execution, tool usage
WARNING: Retries, fallbacks
ERROR:   Failures, exceptions
```

---

## 🎯 Next: Implementation

This architecture is designed to be:
- ✅ **Practical:** Works on your hardware
- ✅ **Scalable:** Can grow with better hardware
- ✅ **Cost-effective:** Minimal cloud dependency
- ✅ **Production-ready:** Robust and safe

Let's start building the actual code! 🚀
