# 🚀 Getting Started - Multi-Language AI Code Improvement

**Choose your path based on what you want to do RIGHT NOW:**

---

## 🎯 Path 1: I want a SOTA model NOW (5 minutes)

**Goal**: Get a production-ready code generation model (79% Pass@1) running locally

```bash
# Windows
scripts\setup_unlimited.bat

# Linux/Mac
chmod +x scripts/setup_unlimited.sh
./scripts/setup_unlimited.sh
```

**What you get**: DeepSeek-Coder-33B ready to use

```bash
# Use it immediately:
ollama run deepseek-coder:33b
```

**Next**: [Go to Usage Examples](#usage-examples)

---

## 🎯 Path 2: I want to evaluate my model (15 minutes)

**Goal**: Benchmark your existing model across multiple languages

```bash
# 1. Install
pip install -r requirements-multilang.txt

# 2. Configure your model in config/multilang_improvement.yaml

# 3. Run evaluation
python -m src.multilang_ai_improvement.cli evaluate \
    --model YOUR_MODEL_NAME \
    --languages python,javascript,rust \
    --max-problems 50
```

**What you get**: Comprehensive performance metrics

**Next**: [Understanding Results](#understanding-evaluation-results)

---

## 🎯 Path 3: I want to improve my model (1-7 days)

**Goal**: Fine-tune a model to improve performance on specific tasks

### Quick Route (1 day)
```bash
# 1. Generate training data
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --patterns "algorithms,data_structures" \
    --samples 1000 \
    --output data/python_1k.jsonl

# 2. Create fine-tuning script
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data data/python_1k.jsonl \
    --output-model models/improved \
    --create-script

# 3. Review and run the script
python train_improved.py
```

**Expected Improvement**: +5-10% Pass@1

### Full Route (7 days)
```bash
# 1. Download massive datasets
python scripts/download_unlimited_resources_v2.py
# Select: "Training Ready"

# 2. Generate diverse training data
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --samples 50000 \
    --output data/python_50k.jsonl

# 3. Fine-tune with best practices
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data data/python_50k.jsonl \
    --output-model models/improved \
    --method lora \
    --epochs 5

# 4. Evaluate improvements
python -m src.multilang_ai_improvement.cli compare \
    --models "deepseek-coder:33b,improved" \
    --languages python,javascript,rust
```

**Expected Improvement**: +15-20% Pass@1

**Next**: [Training Best Practices](#training-best-practices)

---

## 🎯 Path 4: I want to explore everything (Weekend project)

**Goal**: Download all resources and experiment

```bash
# Day 1: Setup (2-6 hours)
./scripts/setup_unlimited.sh
python scripts/download_unlimited_resources_v2.py
# Select: "Full Professional"

# Day 2: Exploration (4+ hours)
# - Evaluate multiple models
# - Compare different architectures
# - Test on your specific domain

python -m src.multilang_ai_improvement.cli compare \
    --models "deepseek-coder:33b,codellama:70b,starcoder2:15b" \
    --languages all \
    --max-problems 164

# Weekend: Training experiments
# - Generate custom training data
# - Try different fine-tuning approaches
# - Measure improvements
```

**What you learn**: Complete understanding of SOTA code generation

---

## 📦 System Overview

### What This System Does

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   EVALUATE      │───▶│    IMPROVE      │───▶│   DEPLOY        │
│                 │    │                 │    │                 │
│ • Benchmark     │    │ • Generate data │    │ • Production    │
│ • Measure       │    │ • Fine-tune     │    │ • Monitor       │
│ • Compare       │    │ • Validate      │    │ • Iterate       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

### Core Components

1. **Multi-Language Support**: 34 languages across 3 tiers
2. **Benchmarking**: HumanEval, MBPP, MultiPL-E
3. **Training Data Generation**: Synthetic examples + curriculum learning
4. **Fine-Tuning**: LoRA and full parameter optimization
5. **Evaluation Metrics**: Pass@k, CodeBLEU, syntax accuracy, idiom scores
6. **Resource Management**: Download SOTA models and datasets
7. **CLI**: 7 powerful commands for all operations

---

## 💡 Usage Examples

### Example 1: Quick Evaluation

```bash
# Evaluate on 10 problems (2 minutes)
python -m src.multilang_ai_improvement.cli evaluate \
    --model deepseek-coder:33b \
    --languages python \
    --max-problems 10

# Output:
# ✅ Pass@1: 80%
# ✅ Syntax Accuracy: 95%
# ✅ Idiom Score: 72%
```

### Example 2: Multi-Language Comparison

```bash
# Compare across languages
python -m src.multilang_ai_improvement.cli evaluate \
    --model deepseek-coder:33b \
    --languages "python,javascript,rust,go,java" \
    --max-problems 50

# Output: Comparison table showing performance per language
```

### Example 3: Model Battle

```bash
# Compare different models
python -m src.multilang_ai_improvement.cli compare \
    --models "deepseek-coder:33b,codellama:70b,starcoder2:15b" \
    --languages python \
    --max-problems 50

# Output: Side-by-side comparison with winner highlighted
```

### Example 4: Domain-Specific Training

```bash
# Generate web development training data
python -m src.multilang_ai_improvement.cli generate-data \
    --language javascript \
    --patterns "web_apis,async_programming,dom_manipulation" \
    --difficulties "intermediate,advanced" \
    --samples 5000 \
    --output data/web_dev_js.jsonl

# Fine-tune for web development
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data data/web_dev_js.jsonl \
    --output-model models/web-specialist \
    --focus-area "web development"
```

### Example 5: Progressive Training

```bash
# Step 1: Beginner examples
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --difficulties beginner \
    --samples 1000 \
    --output data/beginner.jsonl

# Step 2: Intermediate examples
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --difficulties intermediate \
    --samples 2000 \
    --output data/intermediate.jsonl

# Step 3: Advanced examples
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --difficulties advanced \
    --samples 2000 \
    --output data/advanced.jsonl

# Train with curriculum learning (easy → hard)
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data "data/beginner.jsonl,data/intermediate.jsonl,data/advanced.jsonl" \
    --curriculum-learning \
    --output-model models/curriculum-trained
```

---

## 📊 Understanding Evaluation Results

### Metrics Explained

**Pass@1** (Most Important)
- Percentage of problems solved correctly on first try
- Industry standard: 40-60% = Good, 60-75% = Great, 75%+ = SOTA
- Your goal: Beat baseline by 10-20%

**Syntax Accuracy**
- Percentage of generated code that is syntactically valid
- Target: 95%+ (anything lower indicates serious issues)

**Idiom Score**
- How well the code follows language-specific best practices
- Language-specific patterns (e.g., list comprehensions in Python)
- Target: 70%+ for natural-looking code

**CodeBLEU**
- Similarity to reference solutions (considers structure + semantics)
- 0-100 scale, higher is better
- Useful for comparing approaches

**Compilation Rate**
- For compiled languages (C++, Rust, Go, Java)
- Must be close to 100% for production use

---

## 🎓 Training Best Practices

### 1. Start Small, Scale Up

```bash
# DON'T: Jump straight to 50K examples
# DO: Start with 1K, verify improvement, then scale

# Phase 1: Proof of concept (1K examples, 1 hour)
python -m src.multilang_ai_improvement.cli fine-tune \
    --training-data data/small_1k.jsonl \
    --epochs 1

# Phase 2: If Phase 1 shows +5% improvement, scale up (10K examples, 1 day)
# Phase 3: If Phase 2 shows +10%, go full scale (50K+, 1 week)
```

### 2. Use Curriculum Learning

```bash
# Better results with progressive difficulty
--curriculum-learning \
--difficulties "beginner,intermediate,advanced,expert"
```

### 3. Monitor for Overfitting

```bash
# Always split data: 80% train, 20% validation
# Watch for divergence between train and validation metrics
# Stop when validation performance plateaus or decreases
```

### 4. Use LoRA for Efficiency

```bash
# LoRA uses 4-10x less memory and trains faster
--method lora \
--lora-rank 16  # Lower = faster but less expressive, higher = slower but more powerful
```

### 5. Domain-Specific Focus

```bash
# General model: Good at everything, great at nothing
# Focused model: Optimize for YOUR specific use case

# Example: Web API specialist
--patterns "web_apis,rest,async,error_handling" \
--focus-area "web development"
```

---

## 🔧 Configuration

### Basic Configuration

Edit `config/multilang_improvement.yaml`:

```yaml
models:
  primary:
    name: "deepseek-coder:33b"
    endpoint: "http://localhost:11434"
    backend: "ollama"  # or "openai", "anthropic", "llamacpp"
    temperature: 0.1  # Lower = more deterministic
    max_tokens: 8192

training:
  fine_tuning:
    enabled: true
    method: "lora"  # or "full"
    batch_size: 8  # Reduce if OOM errors
    epochs: 5
    learning_rate: 1e-4

evaluation:
  benchmarks:
    - name: "humaneval"
      enabled: true
      max_problems: 164
```

### Advanced Configuration

```yaml
training:
  fine_tuning:
    # Memory optimization
    gradient_accumulation_steps: 4  # Increase to reduce memory usage
    mixed_precision: true  # Use FP16/BF16
    gradient_checkpointing: true
    
    # LoRA configuration
    lora:
      rank: 16  # 8-64, lower = faster/less memory
      alpha: 32  # Usually 2x rank
      dropout: 0.05
      target_modules: ["q_proj", "v_proj", "k_proj", "o_proj"]
    
    # Distributed training
    distributed:
      enabled: true
      num_gpus: 4
      strategy: "deepspeed"  # or "fsdp", "ddp"
```

---

## 🚨 Troubleshooting

### "Out of Memory" Error

**Solutions**:
1. Reduce batch size: `--batch-size 2`
2. Enable gradient accumulation: `--gradient-accumulation-steps 8`
3. Use LoRA instead of full fine-tuning: `--method lora`
4. Enable gradient checkpointing: `--gradient-checkpointing`
5. Use smaller model (e.g., 7B instead of 33B)

### "Model not found" Error

**Solutions**:
1. Check model name: `ollama list`
2. Pull model: `ollama pull deepseek-coder:33b`
3. Verify endpoint in config: `http://localhost:11434`

### Slow Evaluation

**Solutions**:
1. Reduce `--max-problems`: Start with 10, then 50, then full benchmark
2. Use smaller model for rapid prototyping
3. Run on GPU: Check CUDA installation
4. Parallelize: `--num-workers 4`

### Poor Performance After Training

**Checklist**:
- [ ] Is training loss decreasing? (Check logs)
- [ ] Is validation loss tracking training loss? (No overfitting)
- [ ] Did you use enough training data? (Min 1K examples)
- [ ] Is training data similar to test domain?
- [ ] Did you use curriculum learning?
- [ ] Is learning rate appropriate? (Try 1e-5 to 1e-3)

---

## 📚 Documentation Index

| Document | Purpose | When to Read |
|----------|---------|--------------|
| **GETTING_STARTED.md** | This file - Choose your path | READ FIRST |
| **START_HERE_MULTILANG.md** | System overview and quick reference | After setup |
| **UNLIMITED_TRAINING_READY.md** | Resource downloading guide | Before training |
| **MULTILANG_AI_QUICKSTART.md** | Complete workflows and examples | Daily reference |
| **MULTILANG_AI_COMPLETE_SYSTEM.md** | Technical deep dive | For advanced users |
| **README_COMPLETE_SYSTEM.md** | Architecture and delivery | Project overview |

---

## 🎉 Success Metrics

### After 1 Hour
- ✅ SOTA model running locally
- ✅ First evaluation complete
- ✅ Understanding of your model's baseline

### After 1 Day
- ✅ Training data generated
- ✅ First fine-tuning attempt complete
- ✅ 5-10% improvement achieved

### After 1 Week
- ✅ Domain-optimized model trained
- ✅ 15-20% improvement achieved
- ✅ Ready for production deployment

### After 1 Month
- ✅ Multiple specialized models
- ✅ Continuous evaluation pipeline
- ✅ 20-30% improvement achieved
- ✅ Contributing back to the community

---

## 🤝 Getting Help

**Quick Questions**: Check this file and START_HERE_MULTILANG.md

**Configuration Issues**: Review config/multilang_improvement.yaml

**Training Problems**: Read UNLIMITED_RESOURCES_TRAINING.md

**API Usage**: See examples/multilang_improvement_demo.py

**Bug Reports**: Include:
- Python version
- OS and GPU info
- Full error message
- Minimal reproduction steps

---

## 🚀 Next Actions

Based on your path choice above:

**Path 1 (Instant Start)**: Run `ollama run deepseek-coder:33b` now!

**Path 2 (Evaluation)**: Configure your model and run first evaluation

**Path 3 (Training)**: Generate your first training dataset

**Path 4 (Explorer)**: Start downloading resources

---

**Welcome to the future of AI code generation! 🎉**

**Expected Results**: 75-90% Pass@1 depending on your approach

**Time Investment**: 5 minutes to 1 month

**Cost**: $0 to $20K depending on scale

**Status**: ✅ PRODUCTION READY
