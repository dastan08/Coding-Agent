# 🧠 Custom Model Training Guide

This guide shows you how to create your **own personalized coding model** optimized for your hardware and coding style.

## 🎯 What You'll Achieve

By fine-tuning your own model, you'll get:
- **Personalized coding style** matching your preferences
- **Repository-specific knowledge** for your projects
- **Domain expertise** (web dev, ML, systems, etc.)
- **Better instruction following** tuned to your workflow
- **Faster inference** (smaller, optimized model)

## ⚠️ Important Notes

**Hardware Requirements:**
- **Minimum:** 8GB VRAM (your setup)
- **Recommended:** 12GB+ VRAM
- **Training time:** 2-6 hours for 10K examples

**What We're NOT Doing:**
- ❌ Training a model from scratch (requires massive resources)
- ❌ Creating a frontier model like Claude
- ✅ Fine-tuning an existing model with LoRA/QLoRA

---

## 📋 Training Strategy

### Base Model Selection

**Recommended: Qwen2.5-Coder-7B**

Why:
- Excellent coding performance
- 7B parameters = fits in 8GB VRAM with quantization
- Strong fine-tuning results
- Apache 2.0 license

**Alternatives:**
- DeepSeek-Coder-6.7B (good, but slightly weaker)
- CodeLlama-7B (older, weaker)
- Phi-3-Mini (smaller, faster, but less capable)

### Fine-Tuning Method: QLoRA

**QLoRA (Quantized LoRA)** is perfect for your hardware:
- Uses 4-bit quantization
- Adds small trainable adapters
- Requires only ~6GB VRAM
- Fast training
- Minimal quality loss

**How it works:**
```
Original Model (frozen, quantized to 4-bit)
        ↓
    + LoRA adapters (trainable, FP16)
        ↓
Fine-tuned Model (original + adapters)
```

---

## 🗂️ Dataset Preparation

### Option 1: Use Your Own Code

**Best for:** Personalizing to your coding style

```powershell
# Collect your code
python training/prepare_data.py \
    --source-type local \
    --paths d:/git/project1 d:/git/project2 \
    --output training/datasets/my_code.jsonl
```

This will:
- Extract functions and classes
- Generate instruction-response pairs
- Filter by quality
- Format for training

### Option 2: Use Public Datasets

**Best for:** General coding improvement

```powershell
# Download coding datasets
python training/prepare_data.py \
    --source-type huggingface \
    --dataset codeparrot/github-code \
    --languages python javascript typescript \
    --output training/datasets/public_code.jsonl
```

### Option 3: Hybrid Approach (Recommended)

**Best for:** Balance of general and personal knowledge

```powershell
# Combine your code + public datasets
python training/prepare_data.py \
    --source-type hybrid \
    --local-paths d:/git/my-projects \
    --hf-dataset bigcode/the-stack-dedup \
    --languages python javascript \
    --max-samples 10000 \
    --output training/datasets/hybrid.jsonl
```

### Dataset Format

Training data should be in JSONL format:

```json
{
  "instruction": "Write a function to validate email addresses",
  "input": "",
  "output": "import re\n\ndef validate_email(email: str) -> bool:\n    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$'\n    return re.match(pattern, email) is not None"
}
```

---

## 🚀 Training Process

### Step 1: Install Training Dependencies

```powershell
# Activate virtual environment
.\venv\Scripts\activate

# Install training packages
pip install torch transformers datasets peft trl bitsandbytes accelerate

# For AMD GPU (experimental)
# pip install torch --index-url https://download.pytorch.org/whl/rocm5.7
```

### Step 2: Configure Training

Edit `training/config.yaml`:

```yaml
# Base model
base_model: "Qwen/Qwen2.5-Coder-7B-Instruct"

# LoRA configuration (optimized for 8GB VRAM)
lora_r: 16                    # LoRA rank
lora_alpha: 32                # LoRA alpha
lora_dropout: 0.05            # Dropout rate
target_modules:               # Modules to apply LoRA
  - q_proj
  - k_proj
  - v_proj
  - o_proj

# Training hyperparameters
batch_size: 1                 # Per-device batch size
gradient_accumulation: 8      # Effective batch size = 8
learning_rate: 2e-4
num_epochs: 3
warmup_steps: 100
max_seq_length: 2048

# Quantization
load_in_4bit: true
bnb_4bit_compute_dtype: float16
bnb_4bit_quant_type: nf4

# Output
output_dir: "./models/custom/my-coding-model"
save_steps: 500
logging_steps: 10
```

### Step 3: Start Training

```powershell
# Basic training
python training/train.py \
    --config training/config.yaml \
    --dataset training/datasets/hybrid.jsonl

# With custom parameters
python training/train.py \
    --config training/config.yaml \
    --dataset training/datasets/my_code.jsonl \
    --num-epochs 5 \
    --batch-size 1 \
    --learning-rate 3e-4
```

### Expected Training Time

```
Dataset Size    Hardware              Time
────────────────────────────────────────────────
1K examples     8GB VRAM, Ryzen 5600X  30-60 min
5K examples     8GB VRAM, Ryzen 5600X  2-3 hours
10K examples    8GB VRAM, Ryzen 5600X  4-6 hours
```

### Monitoring Training

```powershell
# Watch training progress
# Training script will show:
# - Loss (should decrease)
# - Learning rate
# - Steps/second
# - Estimated time remaining

# Example output:
# Epoch 1/3 | Step 100/1000 | Loss: 0.45 | LR: 2e-4 | 2.5 it/s
```

---

## 🧪 Evaluation

### Step 4: Test Your Model

```powershell
# Run evaluation
python training/evaluate.py \
    --model models/custom/my-coding-model \
    --test-file training/datasets/test.jsonl

# Interactive testing
python training/test_model.py \
    --model models/custom/my-coding-model \
    --interactive
```

### Benchmarks to Run

```powershell
# HumanEval (coding benchmark)
python training/evaluate.py \
    --model models/custom/my-coding-model \
    --benchmark humaneval

# MBPP (coding benchmark)
python training/evaluate.py \
    --model models/custom/my-coding-model \
    --benchmark mbpp

# Custom test cases
python training/evaluate.py \
    --model models/custom/my-coding-model \
    --test-cases training/test_cases.json
```

### Quality Metrics

**What to look for:**
- **Pass@1:** Percentage of correct solutions on first try
- **Loss:** Should be < 0.5 (lower is better)
- **Perplexity:** Should be < 10 (lower is better)

**Example results:**
```
Metric              Base Model    Fine-tuned
────────────────────────────────────────────
HumanEval Pass@1    88.2%        90.5%  ✅
MBPP Pass@1         83.5%        86.2%  ✅
Avg Loss            0.52         0.38   ✅
Perplexity          8.2          6.5    ✅
```

---

## 📦 Export and Use

### Step 5: Export for Ollama

```powershell
# Merge LoRA adapters with base model
python training/merge_model.py \
    --base Qwen/Qwen2.5-Coder-7B-Instruct \
    --adapter models/custom/my-coding-model \
    --output models/custom/merged

# Quantize for Ollama
python training/quantize.py \
    --model models/custom/merged \
    --output models/custom/quantized \
    --format q4_K_M

# Create Ollama model
ollama create my-coding-model -f models/custom/Modelfile
```

### Modelfile Example

Create `models/custom/Modelfile`:

```dockerfile
FROM models/custom/quantized

TEMPLATE """{{ if .System }}<|im_start|>system
{{ .System }}<|im_end|>
{{ end }}{{ if .Prompt }}<|im_start|>user
{{ .Prompt }}<|im_end|>
{{ end }}<|im_start|>assistant
"""

PARAMETER temperature 0.2
PARAMETER top_p 0.95
PARAMETER stop "<|im_start|>"
PARAMETER stop "<|im_end|>"

SYSTEM """You are an expert coding assistant specialized in [your domain].
You write clean, efficient, and well-documented code following best practices."""
```

### Step 6: Use Your Model

```powershell
# Test with Ollama
ollama run my-coding-model "Write a binary search function in Python"

# Use in the agent
# Edit .env:
# PRIMARY_MODEL=my-coding-model

# Run agent
python cli.py "Your task here"
```

---

## 🎨 Advanced Training Techniques

### Technique 1: Instruction Tuning

Focus on instruction-following:

```python
# Generate instruction datasets
python training/generate_instructions.py \
    --source your_code \
    --num-samples 5000 \
    --output training/datasets/instructions.jsonl
```

### Technique 2: Domain Specialization

Train on specific domains:

```powershell
# Web development
python training/train.py \
    --dataset training/datasets/web_dev.jsonl \
    --domain web

# Machine learning
python training/train.py \
    --dataset training/datasets/ml_code.jsonl \
    --domain ml

# Systems programming
python training/train.py \
    --dataset training/datasets/systems.jsonl \
    --domain systems
```

### Technique 3: Multi-Task Learning

Train on multiple tasks:

```yaml
# training/multitask_config.yaml
tasks:
  - name: code_generation
    weight: 0.4
    dataset: datasets/generation.jsonl
  
  - name: code_review
    weight: 0.3
    dataset: datasets/review.jsonl
  
  - name: debugging
    weight: 0.2
    dataset: datasets/debugging.jsonl
  
  - name: documentation
    weight: 0.1
    dataset: datasets/docs.jsonl
```

---

## 💡 Tips for Best Results

### Data Quality > Quantity

**Good:**
- 5K high-quality examples
- Clean, well-documented code
- Diverse problem types
- Correct solutions

**Bad:**
- 50K low-quality examples
- Messy code
- Repetitive patterns
- Incorrect solutions

### Hyperparameter Tuning

**If model is underfitting (high loss):**
- Increase `num_epochs` (3 → 5)
- Increase `lora_r` (16 → 32)
- Decrease `lora_dropout` (0.05 → 0.02)

**If model is overfitting (memorizing):**
- Decrease `num_epochs` (3 → 2)
- Increase `lora_dropout` (0.05 → 0.1)
- Add more diverse data

**If training is too slow:**
- Decrease `max_seq_length` (2048 → 1024)
- Increase `gradient_accumulation` (8 → 16)
- Use smaller base model (7B → 3B)

**If running out of memory:**
- Decrease `batch_size` (1 → 1, already minimum)
- Decrease `max_seq_length` (2048 → 1024)
- Use more aggressive quantization

---

## 📊 Training Monitoring

### Using TensorBoard

```powershell
# Training automatically logs to tensorboard
tensorboard --logdir models/custom/my-coding-model/runs

# Open http://localhost:6006
```

### Key Metrics to Watch

1. **Training Loss:** Should decrease steadily
2. **Validation Loss:** Should decrease (but slower than training)
3. **Learning Rate:** Should follow schedule
4. **Gradient Norm:** Should be stable (not exploding)

**Healthy training:**
```
Epoch 1: Loss 1.2 → 0.8 → 0.6 → 0.5
Epoch 2: Loss 0.5 → 0.4 → 0.38 → 0.36
Epoch 3: Loss 0.36 → 0.34 → 0.33 → 0.32
```

**Problem signs:**
```
Loss not decreasing:     1.2 → 1.19 → 1.21 → 1.18  ❌
Loss exploding:          0.5 → 2.3 → NaN           ❌
Overfitting:             Train: 0.2, Val: 1.5      ❌
```

---

## 🔄 Iterative Improvement

### Version 1: Baseline

```powershell
# Train on public data
python training/train.py --dataset public_code.jsonl
# Evaluate: HumanEval 89%
```

### Version 2: Add Your Code

```powershell
# Add personal code
python training/train.py --dataset hybrid.jsonl
# Evaluate: HumanEval 90.5%, Better style match
```

### Version 3: Domain Specialization

```powershell
# Focus on your domain
python training/train.py --dataset web_dev_focused.jsonl
# Evaluate: HumanEval 91%, Excellent for web tasks
```

### Version 4: Instruction Tuning

```powershell
# Improve instruction following
python training/train.py --dataset instructions.jsonl
# Evaluate: HumanEval 92%, Better task understanding
```

---

## 🎯 Expected Results

### Performance Comparison

```
Model                           HumanEval  Your Style  Inference Speed
────────────────────────────────────────────────────────────────────────
Qwen2.5-Coder-7B (base)        88.2%      Medium      20 tok/s
Your fine-tuned model          90-92%     Excellent   20 tok/s
Claude Sonnet 3.5              92%        N/A         N/A (cloud)
```

### What You Gain

- ✅ **2-4% better accuracy** on coding tasks
- ✅ **Much better style matching** (your preferences)
- ✅ **Domain expertise** (your specific tech stack)
- ✅ **Better instruction following** (your workflow)
- ✅ **Same inference speed** (no performance loss)
- ✅ **100% local** (no API costs)

---

## 🚨 Troubleshooting

### CUDA/ROCm Errors

```powershell
# If you get CUDA errors on AMD GPU
# Use CPU training (slower but works)
python training/train.py --device cpu --dataset my_data.jsonl
```

### Out of Memory

```powershell
# Reduce memory usage
python training/train.py \
    --batch-size 1 \
    --gradient-accumulation 16 \
    --max-seq-length 1024 \
    --dataset my_data.jsonl
```

### Slow Training

```powershell
# Use smaller model
python training/train.py \
    --base-model Qwen/Qwen2.5-Coder-3B-Instruct \
    --dataset my_data.jsonl
```

---

## 📚 Next Steps

After training your model:

1. **Evaluate thoroughly** - Test on diverse tasks
2. **Compare with base model** - Ensure improvement
3. **Deploy to Ollama** - Make it easy to use
4. **Iterate** - Keep improving with more data
5. **Share** - Help others by sharing your approach

---

## 🎓 Learning Resources

- **LoRA Paper:** https://arxiv.org/abs/2106.09685
- **QLoRA Paper:** https://arxiv.org/abs/2305.14314
- **Unsloth Docs:** https://github.com/unslothai/unsloth
- **HuggingFace PEFT:** https://huggingface.co/docs/peft

---

**You now have the knowledge to create your own personalized coding AI!** 🧠✨
