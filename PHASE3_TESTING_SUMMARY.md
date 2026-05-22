# 🧪 Phase 3 Testing - Complete Guide

## 📋 Testing Checklist

Follow these steps to thoroughly test Phase 3:

---

## Step 1: Verify Setup (2 minutes)

```powershell
python verify_setup.py
```

**This checks:**
- ✅ All required packages installed
- ✅ Project structure complete
- ✅ Agent components initialized
- ✅ Ollama running with models
- ✅ RAG system ready

**Expected output:**
```
✅ PASS - Imports
✅ PASS - Project Structure
✅ PASS - Agent Components
✅ PASS - Ollama
✅ PASS - RAG System

✅ All checks passed!
```

**If any fail:** Follow the suggested fixes in the output.

---

## Step 2: Quick Test (5 minutes)

```powershell
python test_quick.py
```

**This tests:**
- Basic chat functionality
- Component initialization
- Task classification
- Simple autonomous execution

**Expected output:**
```
✅ Response: The CodingAgent class is the main...
✅ Planner: TaskPlanner
✅ Executor: TaskExecutor
✅ Success!
Plan steps: 4
Steps completed: 4
```

---

## Step 3: Comprehensive Test (15-20 minutes)

```powershell
python test_phase3.py
```

**This runs 8 tests:**

1. **Basic Chat with RAG** - Questions with code context
2. **Task Classification** - Automatic task type detection
3. **Task Planning** - Step-by-step plan creation
4. **RAG Retrieval** - Semantic code search
5. **Simple Autonomous Task** - Single-step execution
6. **Complex Autonomous Task** - Multi-step workflow
7. **Model Routing** - Complexity assessment
8. **Error Handling** - Edge cases and failures

**Expected:** All tests should complete without errors.

---

## Step 4: Manual Testing (10 minutes)

### Test A: Chat Mode

```powershell
# Test 1: Simple question
python cli_agent.py "What is the CodingAgent class?"

# Test 2: Code-related question
python cli_agent.py "How does the repository indexer work?"

# Test 3: Without RAG
python cli_agent.py --no-rag "What is Python?"
```

**Expected:**
- Relevant, accurate answers
- Code examples when applicable
- Fast responses (1-3 seconds)

### Test B: Autonomous Mode

```powershell
# Test 1: Simple task
python cli_agent.py -a "Explain what the TaskPlanner does"

# Test 2: Medium complexity
python cli_agent.py -a "Describe how the agent orchestrator works"

# Test 3: Complex task
python cli_agent.py -a "Analyze the complete agent architecture"
```

**Expected:**
- Creates logical plan (3-7 steps)
- Executes all steps
- Provides comprehensive answer
- Shows progress

### Test C: Interactive Mode

```powershell
python cli_agent.py -i
```

**Try these commands:**

```
You: What is the purpose of the executor?
[Should provide detailed explanation]

You: /auto Explain the agent state management
[Should run autonomously with plan]

You: /rag off
[Should disable RAG]

You: What is async/await?
[Should answer without code context]

You: /rag on
[Should re-enable RAG]

You: How does the planner work?
[Should use code context again]

You: /exit
```

---

## Step 5: Performance Testing (5 minutes)

Create `benchmark.py`:

```python
import asyncio
import time
from agent import CodingAgent

async def benchmark():
    agent = CodingAgent()
    
    tests = [
        ("Simple chat", lambda: agent.chat("What is Python?")),
        ("Chat with RAG", lambda: agent.chat("How does the indexer work?")),
        ("Autonomous", lambda: agent.run("Explain the agent state")),
    ]
    
    for name, test_func in tests:
        start = time.time()
        await test_func()
        elapsed = time.time() - start
        print(f"{name}: {elapsed:.2f}s")

asyncio.run(benchmark())
```

Run it:
```powershell
python benchmark.py
```

**Expected times:**
```
Simple chat: 1-2s
Chat with RAG: 2-4s
Autonomous: 10-30s
```

---

## 📊 Success Criteria

### Phase 3 is working if:

#### ✅ Setup Verification
- [ ] All imports successful
- [ ] All files present
- [ ] Agent components initialize
- [ ] Ollama running with models
- [ ] RAG system has indexed code

#### ✅ Functionality Tests
- [ ] Chat mode provides relevant answers
- [ ] Task classification works correctly
- [ ] Plans are logical and actionable
- [ ] RAG retrieves relevant code
- [ ] Autonomous mode completes tasks
- [ ] Error handling is graceful

#### ✅ Performance
- [ ] Chat responses < 3s
- [ ] Autonomous tasks complete in reasonable time
- [ ] No crashes or hangs
- [ ] Memory usage reasonable

#### ✅ User Experience
- [ ] CLI is responsive
- [ ] Progress is shown
- [ ] Errors are clear
- [ ] Results are useful

---

## 🐛 Troubleshooting

### Common Issues

#### 1. "No collection available"

**Fix:**
```powershell
python scripts/index_repo.py
```

#### 2. Import errors

**Fix:**
```powershell
pip install -r requirements.txt
```

#### 3. Ollama not running

**Fix:**
```powershell
# Check service
Get-Service Ollama

# Or run manually
ollama serve
```

#### 4. Models not found

**Fix:**
```powershell
ollama pull qwen2.5-coder:7b-instruct-q4_K_M
ollama pull nomic-embed-text
```

#### 5. Slow performance

**Fix:**
```bash
# In .env
RAG_TOP_K=3
MAX_CONTEXT_TOKENS=4096
```

---

## 📝 Test Results Template

Use this to track your testing:

```
Date: ___________
Tester: ___________

SETUP VERIFICATION
[ ] Imports: PASS / FAIL
[ ] Structure: PASS / FAIL
[ ] Components: PASS / FAIL
[ ] Ollama: PASS / FAIL
[ ] RAG: PASS / FAIL

QUICK TEST
[ ] Chat: PASS / FAIL
[ ] Classification: PASS / FAIL
[ ] Autonomous: PASS / FAIL

COMPREHENSIVE TESTS
[ ] Test 1 (Chat): PASS / FAIL
[ ] Test 2 (Classification): PASS / FAIL
[ ] Test 3 (Planning): PASS / FAIL
[ ] Test 4 (RAG): PASS / FAIL
[ ] Test 5 (Simple Auto): PASS / FAIL
[ ] Test 6 (Complex Auto): PASS / FAIL
[ ] Test 7 (Routing): PASS / FAIL
[ ] Test 8 (Errors): PASS / FAIL

MANUAL TESTING
[ ] Chat mode: PASS / FAIL
[ ] Autonomous mode: PASS / FAIL
[ ] Interactive mode: PASS / FAIL

PERFORMANCE
[ ] Chat < 3s: YES / NO
[ ] Autonomous reasonable: YES / NO
[ ] No crashes: YES / NO

OVERALL: PASS / FAIL

Notes:
_________________________________
_________________________________
_________________________________
```

---

## 🎯 Next Steps

### If All Tests Pass ✅

Congratulations! Phase 3 is complete. You can:

1. **Use the agent** for real coding tasks
2. **Move to Phase 4** - Web UI, Multi-agent
3. **Train custom model** - Phase 5
4. **Share feedback** - What works well? What could improve?

### If Tests Fail ❌

1. **Check logs:** `type logs\agent.log`
2. **Enable debug:** Set `LOG_LEVEL=DEBUG` in `.env`
3. **Review errors:** Look for specific error messages
4. **Fix issues:** Follow troubleshooting guide
5. **Re-test:** Run tests again

---

## 📞 Getting Help

### Check Logs

```powershell
# View recent logs
type logs\agent.log | Select-Object -Last 100

# Search for errors
type logs\agent.log | Select-String "ERROR"
```

### Enable Debug Mode

```bash
# In .env
LOG_LEVEL=DEBUG
```

### Verify Configuration

```powershell
# Check .env file
type .env

# Verify models
ollama list

# Check Python packages
pip list | Select-String "langchain|ollama|chroma"
```

---

## 📚 Documentation

- **PHASE3_GUIDE.md** - Feature documentation
- **TESTING_GUIDE.md** - Detailed testing instructions
- **README.md** - Project overview
- **ARCHITECTURE.md** - Technical details

---

## ✅ Testing Complete!

Once all tests pass, you have a **fully functional autonomous AI coding agent**!

**Start using it:**

```powershell
# Interactive mode
python cli_agent.py -i

# Autonomous task
python cli_agent.py -a "Your task here"

# Simple question
python cli_agent.py "Your question here"
```

**Happy coding with your AI assistant!** 🤖✨
