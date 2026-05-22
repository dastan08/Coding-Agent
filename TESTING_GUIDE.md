# 🧪 Phase 3 Testing Guide

## Overview

This guide will help you thoroughly test the autonomous agent functionality.

---

## 🚀 Quick Test (5 minutes)

### Run the quick test script:

```powershell
python test_quick.py
```

**What it tests:**
- ✅ Basic chat functionality
- ✅ Component initialization
- ✅ Task classification
- ✅ Simple autonomous execution

**Expected output:**
```
✅ Response: The CodingAgent class is the main orchestrator...
✅ Planner: TaskPlanner
✅ Executor: TaskExecutor
✅ Router: ModelRouter
✅ Retriever: CodeRetriever

✅ Success!
Task type: question
Plan steps: 4
Steps completed: 4
```

---

## 🔬 Comprehensive Test (15-20 minutes)

### Run the full test suite:

```powershell
python test_phase3.py
```

**What it tests:**

### Test 1: Basic Chat with RAG
- Questions about the codebase
- RAG context retrieval
- Response quality

### Test 2: Task Classification
- Question detection
- Code generation detection
- Refactor/debug/review detection

### Test 3: Task Planning
- Plan creation
- Step breakdown
- Complexity estimation

### Test 4: RAG Retrieval
- Semantic search
- Result relevance
- Context assembly

### Test 5: Simple Autonomous Task
- Single-step execution
- Tool usage
- Result synthesis

### Test 6: Complex Autonomous Task
- Multi-step execution
- Planning accuracy
- Iteration handling

### Test 7: Model Routing
- Complexity assessment
- Model selection
- Hybrid routing

### Test 8: Error Handling
- Edge cases
- Invalid inputs
- Graceful degradation

---

## 🎯 Manual Testing

### Test 1: Chat Mode

```powershell
# Simple question
python cli_agent.py "What is the purpose of the TaskPlanner?"

# With code context
python cli_agent.py "How does the repository indexer work?"

# Without RAG
python cli_agent.py --no-rag "What is Python?"
```

**Expected:**
- ✅ Relevant answers
- ✅ Code examples when applicable
- ✅ Clear explanations

### Test 2: Autonomous Mode

```powershell
# Simple task
python cli_agent.py -a "Explain how the agent state management works"

# Medium complexity
python cli_agent.py -a "Describe the workflow of the LangGraph orchestrator"

# Complex task
python cli_agent.py -a "Analyze how all the agent components work together"
```

**Expected:**
- ✅ Creates a plan (3-7 steps)
- ✅ Executes each step
- ✅ Provides comprehensive answer
- ✅ Shows execution progress

### Test 3: Interactive Mode

```powershell
python cli_agent.py -i
```

**Try these:**

```
You: What is the CodingAgent class?
[Should explain with code context]

You: /auto Explain the task executor
[Should run autonomously]

You: /rag off
[Should disable RAG]

You: What is Python?
[Should answer without code context]

You: /rag on
[Should re-enable RAG]

You: /exit
```

---

## 📊 Expected Results

### Chat Mode Performance

```
Metric                  Target      Notes
────────────────────────────────────────────────────
Response time           1-3s        With RAG
Answer relevance        >90%        Uses code context
Code examples           Yes         When applicable
```

### Autonomous Mode Performance

```
Task Complexity    Steps    Time      Success Rate
─────────────────────────────────────────────────────
Simple (1-2)       1-2      10-30s    >95%
Medium (3-5)       3-5      30-90s    >85%
Complex (6-10)     6-10     2-5min    >75%
```

### Planning Accuracy

```
Task Type          Correct Classification
──────────────────────────────────────────
Questions          >95%
Code Generation    >90%
Refactoring        >85%
Debugging          >85%
Review             >90%
```

---

## 🐛 Common Issues & Solutions

### Issue 1: "No collection available"

**Symptom:** RAG searches fail

**Solution:**
```powershell
# Index the repository first
python scripts/index_repo.py
```

### Issue 2: Slow responses

**Symptom:** Takes >5s for simple questions

**Solutions:**
```bash
# In .env, reduce context:
RAG_TOP_K=3
MAX_CONTEXT_TOKENS=4096

# Or disable RAG for simple questions:
python cli_agent.py --no-rag "simple question"
```

### Issue 3: Agent gets stuck

**Symptom:** Repeats the same step

**Solution:**
```bash
# Reduce max iterations in .env:
MAX_ITERATIONS=5
```

### Issue 4: Import errors

**Symptom:** ModuleNotFoundError

**Solution:**
```powershell
# Reinstall dependencies
pip install -r requirements.txt

# Or install missing package
pip install langgraph langchain-core
```

### Issue 5: Model not found

**Symptom:** "Model not available"

**Solution:**
```powershell
# Check models
ollama list

# Pull if missing
ollama pull qwen2.5-coder:7b-instruct-q4_K_M
ollama pull nomic-embed-text
```

---

## ✅ Test Checklist

### Phase 3 Functionality

- [ ] **Basic Chat**
  - [ ] Answers questions correctly
  - [ ] Uses RAG context when available
  - [ ] Provides code examples
  - [ ] Handles edge cases

- [ ] **Task Classification**
  - [ ] Correctly identifies questions
  - [ ] Correctly identifies code generation
  - [ ] Correctly identifies refactoring
  - [ ] Correctly identifies debugging

- [ ] **Task Planning**
  - [ ] Creates logical plans
  - [ ] Appropriate number of steps
  - [ ] Steps are actionable
  - [ ] Complexity estimation works

- [ ] **Autonomous Execution**
  - [ ] Executes simple tasks (1-2 steps)
  - [ ] Executes medium tasks (3-5 steps)
  - [ ] Executes complex tasks (6-10 steps)
  - [ ] Handles errors gracefully

- [ ] **RAG Integration**
  - [ ] Searches indexed code
  - [ ] Returns relevant results
  - [ ] Assembles context correctly
  - [ ] Improves answer quality

- [ ] **Model Routing**
  - [ ] Uses local model by default
  - [ ] Assesses complexity correctly
  - [ ] Routes to Claude when appropriate (if configured)

- [ ] **CLI Interface**
  - [ ] Chat mode works
  - [ ] Autonomous mode works
  - [ ] Interactive mode works
  - [ ] Commands work (/auto, /rag, /exit)

---

## 📈 Performance Benchmarks

### Run benchmarks:

```python
# Create benchmark.py
import asyncio
import time
from agent import CodingAgent

async def benchmark():
    agent = CodingAgent()
    
    # Test 1: Simple chat
    start = time.time()
    await agent.chat("What is Python?")
    print(f"Simple chat: {time.time() - start:.2f}s")
    
    # Test 2: Chat with RAG
    start = time.time()
    await agent.chat("How does the indexer work?")
    print(f"Chat with RAG: {time.time() - start:.2f}s")
    
    # Test 3: Autonomous task
    start = time.time()
    await agent.run("Explain the agent state")
    print(f"Autonomous task: {time.time() - start:.2f}s")

asyncio.run(benchmark())
```

**Expected times:**
```
Simple chat: 1-2s
Chat with RAG: 2-4s
Autonomous task: 10-30s
```

---

## 🎯 Success Criteria

### Phase 3 is working correctly if:

1. ✅ **All tests pass** in `test_phase3.py`
2. ✅ **Chat mode** provides relevant answers
3. ✅ **Autonomous mode** completes tasks successfully
4. ✅ **Planning** creates logical step-by-step plans
5. ✅ **RAG** improves answer quality with code context
6. ✅ **Error handling** gracefully handles edge cases
7. ✅ **Performance** meets expected benchmarks

---

## 🚀 Next Steps After Testing

### If all tests pass:

1. **Use the agent** for real coding tasks
2. **Report any issues** you find
3. **Move to Phase 4** (Web UI, Multi-agent)
4. **Train custom model** (Phase 5)

### If tests fail:

1. **Check logs** in `logs/agent.log`
2. **Enable debug mode** (`LOG_LEVEL=DEBUG` in `.env`)
3. **Review error messages**
4. **Check dependencies** (`pip list`)
5. **Verify models** (`ollama list`)

---

## 📞 Troubleshooting

### Enable detailed logging:

```bash
# In .env
LOG_LEVEL=DEBUG
```

### Check logs:

```powershell
# View recent logs
type logs\agent.log | Select-Object -Last 50

# Search for errors
type logs\agent.log | Select-String "ERROR"
```

### Verify setup:

```python
# Create verify.py
from agent import CodingAgent
from knowledge.retriever import CodeRetriever

# Check agent
agent = CodingAgent()
print(f"✅ Agent initialized")
print(f"✅ Planner: {agent.planner}")
print(f"✅ Executor: {agent.executor}")

# Check RAG
retriever = CodeRetriever()
stats = retriever.get_stats()
print(f"✅ RAG status: {stats['status']}")
print(f"✅ Indexed chunks: {stats['total_chunks']}")

# Check models
info = agent.router.get_active_model_info()
print(f"✅ Local model: {info['local_model']['name']}")
print(f"✅ Claude available: {info['claude_available']}")
```

---

**Start testing now!**

```powershell
# Quick test (5 min)
python test_quick.py

# Full test suite (15-20 min)
python test_phase3.py

# Manual testing
python cli_agent.py -i
```

Good luck! 🚀
