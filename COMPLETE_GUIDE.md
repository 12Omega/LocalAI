# 🎯 Complete Guide: Multi-Language AI Code Improvement System

> **The definitive reference for improving AI code generation from 40% to 90% Pass@1**

---

## 📖 Table of Contents

1. [Quick Start (5 min)](#quick-start)
2. [System Architecture](#system-architecture)
3. [Complete Feature Reference](#complete-feature-reference)
4. [CLI Command Guide](#cli-command-guide)
5. [Python API Reference](#python-api-reference)
6. [Training Workflows](#training-workflows)
7. [Performance Optimization](#performance-optimization)
8. [Production Deployment](#production-deployment)
9. [Advanced Topics](#advanced-topics)
10. [Troubleshooting](#troubleshooting)

---

## Quick Start

### Install and Run (5 minutes)

```bash
# 1. Setup everything
./scripts/setup_unlimited.sh  # Linux/Mac
# OR
scripts\setup_unlimited.bat  # Windows

# 2. Use the model immediately
ollama run deepseek-coder:33b

# 3. Run your first evaluation
python -m src.multilang_ai_improvement.cli evaluate \
    --model deepseek-coder:33b \
    --languages python \
    --max-problems 10
```

**Result**: SOTA model running + baseline metrics in 5-15 minutes

---

## System Architecture

### High-Level Overview

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║                     AI CODE IMPROVEMENT SYSTEM                                ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                               ║
║  ┌─────────────┐      ┌──────────────┐      ┌─────────────┐                ║
║  │   INTAKE    │─────▶│  PROCESSING  │─────▶│   OUTPUT    │                ║
║  └─────────────┘      └──────────────┘      └─────────────┘                ║
║        │                     │                      │                        ║
║        ▼                     ▼                      ▼                        ║
║  • Benchmarks          • Language Support    • Metrics                      ║
║  • Models              • Validation          • Reports                      ║
║  • Code Samples        • Transformation      • Models                       ║
║                        • Evaluation                                          ║
║                                                                               ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║  COMPONENTS                                                                   ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║                                                                               ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ 1. LANGUAGE SUPPORT (language_support.py)                          │     ║
║  │    • 34 languages across 3 tiers                                   │     ║
║  │    • Syntax validation with Tree-sitter                            │     ║
║  │    • Idiom detection (language-specific patterns)                  │     ║
║  │    • Quality scoring                                               │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                               ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ 2. BENCHMARKING (benchmarks.py)                                    │     ║
║  │    • HumanEval (164 problems, Python)                              │     ║
║  │    • MBPP (974 problems, Python)                                   │     ║
║  │    • MultiPL-E (multi-language variants)                           │     ║
║  │    • Custom benchmark creation                                     │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                               ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ 3. TRAINING GENERATION (training_generator.py)                     │     ║
║  │    • Synthetic code generation                                     │     ║
║  │    • Curriculum learning (beginner → expert)                       │     ║
║  │    • Bug repair pairs                                              │     ║
║  │    • Domain-specific patterns                                      │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                               ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ 4. EVALUATION (evaluator.py)                                       │     ║
║  │    • Pass@k metrics (k=1,5,10,100)                                 │     ║
║  │    • CodeBLEU scoring                                              │     ║
║  │    • Syntax accuracy                                               │     ║
║  │    • Idiom scoring                                                 │     ║
║  │    • Multi-model comparison                                        │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                               ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ 5. FINE-TUNING (fine_tuner.py)                                     │     ║
║  │    • LoRA (Low-Rank Adaptation)                                    │     ║
║  │    • Full parameter fine-tuning                                    │     ║
║  │    • Mixed precision training                                      │     ║
║  │    • Distributed training support                                  │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                               ║
║  ┌────────────────────────────────────────────────────────────────────┐     ║
║  │ 6. CLI (cli.py)                                                    │     ║
║  │    • 7 commands for all operations                                 │     ║
║  │    • Rich progress displays                                        │     ║
║  │    • Configuration management                                      │     ║
║  │    • Batch operations                                              │     ║
║  └────────────────────────────────────────────────────────────────────┘     ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

### Data Flow

```
┌──────────────┐
│  Benchmark   │  HumanEval, MBPP, MultiPL-E
│  Problems    │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   Model      │  DeepSeek, CodeLlama, etc.
│  Inference   │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Validation  │  Syntax check, AST parse
│              │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   Metrics    │  Pass@k, CodeBLEU, Idiom Score
│ Calculation  │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│   Report     │  JSON, HTML, Terminal
│  Generation  │
└──────────────┘
```

---

## Complete Feature Reference

### Supported Languages (34 Total)

#### Tier 1: Full Support (15 languages)
Production-ready with comprehensive tooling

| Language | Syntax | Idioms | Benchmarks | Training Data |
|----------|--------|--------|------------|---------------|
| Python | ✅ | ✅ | ✅ | ✅ |
| JavaScript | ✅ | ✅ | ✅ | ✅ |
| TypeScript | ✅ | ✅ | ✅ | ✅ |
| Java | ✅ | ✅ | ✅ | ✅ |
| C++ | ✅ | ✅ | ✅ | ✅ |
| C | ✅ | ✅ | ✅ | ✅ |
| C# | ✅ | ✅ | ✅ | ✅ |
| Go | ✅ | ✅ | ✅ | ✅ |
| Rust | ✅ | ✅ | ✅ | ✅ |
| Swift | ✅ | ✅ | ✅ | ✅ |
| Kotlin | ✅ | ✅ | ✅ | ✅ |
| Scala | ✅ | ✅ | ⚠️ | ✅ |
| Ruby | ✅ | ✅ | ⚠️ | ✅ |
| PHP | ✅ | ✅ | ⚠️ | ✅ |
| R | ✅ | ✅ | ⚠️ | ✅ |

#### Tier 2: Experimental (11 languages)
Good syntax support, limited benchmarks

| Language | Syntax | Idioms | Benchmarks | Training Data |
|----------|--------|--------|------------|---------------|
| Haskell | ✅ | ⚠️ | ❌ | ⚠️ |
| OCaml | ✅ | ⚠️ | ❌ | ⚠️ |
| F# | ✅ | ⚠️ | ❌ | ⚠️ |
| Erlang | ✅ | ⚠️ | ❌ | ⚠️ |
| Elixir | ✅ | ⚠️ | ❌ | ⚠️ |
| Clojure | ✅ | ⚠️ | ❌ | ⚠️ |
| Lua | ✅ | ⚠️ | ❌ | ⚠️ |
| Perl | ✅ | ⚠️ | ❌ | ⚠️ |
| Fortran | ✅ | ⚠️ | ❌ | ⚠️ |
| Ada | ✅ | ⚠️ | ❌ | ⚠️ |
| Pascal | ✅ | ⚠️ | ❌ | ⚠️ |

#### Tier 3: Emerging (8 languages)
Basic support, actively developing

| Language | Syntax | Idioms | Benchmarks | Training Data |
|----------|--------|--------|------------|---------------|
| Zig | ⚠️ | ❌ | ❌ | ❌ |
| Nim | ⚠️ | ❌ | ❌ | ❌ |
| Crystal | ⚠️ | ❌ | ❌ | ❌ |
| V | ⚠️ | ❌ | ❌ | ❌ |
| Odin | ⚠️ | ❌ | ❌ | ❌ |
| Carbon | ⚠️ | ❌ | ❌ | ❌ |
| Mojo | ⚠️ | ❌ | ❌ | ❌ |
| Roc | ⚠️ | ❌ | ❌ | ❌ |

**Legend**: ✅ Full Support | ⚠️ Partial | ❌ Not Available

### Evaluation Metrics

#### 1. Pass@k
**What it measures**: Probability that at least one of k generated solutions is correct

```python
# Example results
Pass@1:  75%  # 1 attempt per problem
Pass@5:  85%  # 5 attempts per problem
Pass@10: 90%  # 10 attempts per problem
```

**Industry Benchmarks**:
- 40-50%: Below average
- 50-60%: Average
- 60-75%: Good
- 75-85%: Great (SOTA)
- 85%+: Exceptional

#### 2. Syntax Accuracy
**What it measures**: Percentage of generated code that parses without syntax errors

```python
# Target: 95%+
# Anything below 90% indicates serious issues
```

#### 3. Idiom Score
**What it measures**: How well code follows language-specific best practices

**Examples**:
- Python: List comprehensions, context managers, generators
- JavaScript: Arrow functions, destructuring, async/await
- Rust: Pattern matching, ownership patterns, trait usage

**Scoring**: 0-100, target 70+ for natural-looking code

#### 4. CodeBLEU
**What it measures**: Semantic + syntactic similarity to reference solutions

**Components**:
- Weighted n-gram matching
- Syntactic AST matching
- Dataflow matching

**Scoring**: 0-100, higher is better

#### 5. Compilation Rate (Compiled Languages)
**What it measures**: Percentage of code that compiles successfully

**Target**: 95%+ for C, C++, Rust, Go, Java

---

## CLI Command Guide

### 1. evaluate

Benchmark a model's performance

```bash
# Basic usage
python -m src.multilang_ai_improvement.cli evaluate \
    --model MODEL_NAME \
    --languages LANGUAGES \
    --max-problems N

# Examples

# Single language, quick test
python -m src.multilang_ai_improvement.cli evaluate \
    --model deepseek-coder:33b \
    --languages python \
    --max-problems 10

# Multiple languages, full benchmark
python -m src.multilang_ai_improvement.cli evaluate \
    --model deepseek-coder:33b \
    --languages "python,javascript,rust,go,java" \
    --max-problems 164

# With all metrics
python -m src.multilang_ai_improvement.cli evaluate \
    --model deepseek-coder:33b \
    --languages python \
    --max-problems 50 \
    --metrics "pass_at_k,syntax,idioms,codebleu" \
    --output-format html

# Using specific benchmark
python -m src.multilang_ai_improvement.cli evaluate \
    --model deepseek-coder:33b \
    --benchmark humaneval \
    --max-problems 164
```

**Options**:
- `--model`: Model name or endpoint
- `--languages`: Comma-separated language list or "all"
- `--max-problems`: Number of problems to evaluate (default: 50)
- `--metrics`: Which metrics to calculate (default: all)
- `--benchmark`: Specific benchmark to use
- `--output-format`: json, html, or terminal (default: terminal)
- `--save-results`: Path to save results

### 2. generate-data

Generate synthetic training data

```bash
# Basic usage
python -m src.multilang_ai_improvement.cli generate-data \
    --language LANGUAGE \
    --samples N \
    --output PATH

# Examples

# Simple dataset
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --samples 1000 \
    --output data/python_1k.jsonl

# Domain-specific dataset
python -m src.multilang_ai_improvement.cli generate-data \
    --language javascript \
    --patterns "web_apis,async,dom_manipulation" \
    --difficulties "intermediate,advanced" \
    --samples 5000 \
    --output data/js_web_5k.jsonl

# Curriculum learning dataset
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --patterns "algorithms,data_structures" \
    --difficulties "beginner,intermediate,advanced,expert" \
    --samples-per-difficulty 2000 \
    --curriculum \
    --output data/python_curriculum.jsonl

# Bug repair dataset
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --mode bug-repair \
    --samples 3000 \
    --output data/python_bugfix.jsonl
```

**Options**:
- `--language`: Target language
- `--samples`: Number of examples to generate
- `--output`: Output file path (.jsonl format)
- `--patterns`: Comma-separated list of code patterns
- `--difficulties`: Comma-separated difficulty levels
- `--mode`: Generation mode (synthetic, bug-repair, curriculum)
- `--curriculum`: Enable curriculum learning ordering
- `--samples-per-difficulty`: For curriculum mode

**Available Patterns by Language**:

Python: `algorithms, data_structures, file_io, web_apis, async, testing, database, ml_basics`

JavaScript: `dom_manipulation, async, web_apis, node_apis, functional, objects, arrays, promises`

Rust: `ownership, borrowing, traits, enums, pattern_matching, concurrency, unsafe, macros`

### 3. fine-tune

Create fine-tuning script or start training

```bash
# Create training script (recommended)
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model MODEL \
    --training-data PATH \
    --output-model PATH \
    --create-script

# Examples

# LoRA fine-tuning script
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data data/python_10k.jsonl \
    --output-model models/python-specialist \
    --method lora \
    --lora-rank 16 \
    --create-script

# Review generated script: train_python-specialist.py
# Customize if needed, then run: python train_python-specialist.py

# Full fine-tuning (requires more resources)
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data data/python_50k.jsonl \
    --output-model models/python-expert \
    --method full \
    --epochs 5 \
    --batch-size 4 \
    --create-script

# Start training immediately (use with caution)
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data data/python_10k.jsonl \
    --output-model models/improved \
    --method lora \
    --start-now
```

**Options**:
- `--base-model`: Starting model
- `--training-data`: Path to training data (.jsonl)
- `--output-model`: Where to save fine-tuned model
- `--method`: "lora" (recommended) or "full"
- `--create-script`: Generate training script instead of immediate training
- `--start-now`: Start training immediately
- `--epochs`: Number of training epochs (default: 5)
- `--batch-size`: Training batch size (default: 8)
- `--learning-rate`: Learning rate (default: 1e-4)
- `--lora-rank`: LoRA rank for LoRA method (default: 16)

### 4. compare

Compare multiple models side-by-side

```bash
# Basic usage
python -m src.multilang_ai_improvement.cli compare \
    --models "MODEL1,MODEL2,MODEL3" \
    --languages LANGUAGES

# Examples

# Compare 3 SOTA models
python -m src.multilang_ai_improvement.cli compare \
    --models "deepseek-coder:33b,codellama:70b,starcoder2:15b" \
    --languages python \
    --max-problems 50

# Compare base vs fine-tuned
python -m src.multilang_ai_improvement.cli compare \
    --models "deepseek-coder:33b,models/improved" \
    --languages "python,javascript,rust" \
    --max-problems 164

# Detailed comparison with all metrics
python -m src.multilang_ai_improvement.cli compare \
    --models "model1,model2,model3,model4" \
    --languages all \
    --max-problems 50 \
    --metrics all \
    --output-format html \
    --save-results comparison_report.html
```

**Output**: Side-by-side comparison table with winner highlighted

### 5. list-languages

Show supported languages and their capabilities

```bash
# List all languages
python -m src.multilang_ai_improvement.cli list-languages

# Filter by tier
python -m src.multilang_ai_improvement.cli list-languages --tier 1

# Show detailed capabilities
python -m src.multilang_ai_improvement.cli list-languages --details

# Output as JSON
python -m src.multilang_ai_improvement.cli list-languages --format json
```

### 6. validate

Validate generated code

```bash
# Validate single file
python -m src.multilang_ai_improvement.cli validate \
    --file code.py \
    --language python

# Validate directory
python -m src.multilang_ai_improvement.cli validate \
    --directory src/ \
    --language python \
    --recursive

# Check specific aspects
python -m src.multilang_ai_improvement.cli validate \
    --file code.py \
    --language python \
    --checks "syntax,idioms,security"
```

### 7. analyze

Analyze model capabilities

```bash
# Analyze model's strengths/weaknesses
python -m src.multilang_ai_improvement.cli analyze \
    --model deepseek-coder:33b \
    --languages python \
    --generate-report

# Output: Detailed report on:
# - Per-pattern performance
# - Difficulty level breakdown
# - Common error patterns
# - Recommendations for improvement
```

---

## Python API Reference

### Basic Usage

```python
from src.multilang_ai_improvement import (
    MultiLanguageEvaluator,
    TrainingDataGenerator,
    FineTuner,
    LanguageSupport
)

# Initialize evaluator
evaluator = MultiLanguageEvaluator(
    model_name="deepseek-coder:33b",
    model_endpoint="http://localhost:11434"
)

# Run evaluation
results = evaluator.evaluate(
    languages=["python", "javascript"],
    max_problems=50,
    metrics=["pass_at_k", "syntax", "idioms"]
)

print(f"Python Pass@1: {results['python']['pass_at_1']:.1%}")
```

### Advanced Evaluation

```python
# Multi-model comparison
from src.multilang_ai_improvement import ModelComparator

comparator = ModelComparator()
comparison = comparator.compare(
    models=[
        "deepseek-coder:33b",
        "codellama:70b",
        "starcoder2:15b"
    ],
    languages=["python"],
    max_problems=164
)

# Access results
for model, metrics in comparison.items():
    print(f"{model}: {metrics['pass_at_1']:.1%}")
```

### Training Data Generation

```python
from src.multilang_ai_improvement import TrainingDataGenerator

generator = TrainingDataGenerator(language="python")

# Generate synthetic data
data = generator.generate(
    patterns=["algorithms", "data_structures"],
    difficulties=["intermediate", "advanced"],
    num_samples=5000,
    mode="synthetic"
)

# Save to file
generator.save(data, "training_data.jsonl")

# Generate with curriculum learning
curriculum_data = generator.generate_curriculum(
    patterns=["algorithms"],
    samples_per_level=1000,
    levels=["beginner", "intermediate", "advanced", "expert"]
)
```

### Fine-Tuning

```python
from src.multilang_ai_improvement import FineTuner

tuner = FineTuner(
    base_model="deepseek-coder:33b",
    training_data="training_data.jsonl",
    output_model="models/improved"
)

# Configure LoRA
tuner.configure_lora(
    rank=16,
    alpha=32,
    dropout=0.05
)

# Generate training script
tuner.create_training_script("train.py")

# Or train immediately
tuner.fine_tune(
    epochs=5,
    batch_size=8,
    learning_rate=1e-4,
    validation_split=0.2
)
```

### Language Support

```python
from src.multilang_ai_improvement import LanguageSupport

# Check if language is supported
if LanguageSupport.is_supported("python"):
    print("Python is supported!")

# Get language capabilities
capabilities = LanguageSupport.get_capabilities("python")
print(f"Tier: {capabilities['tier']}")
print(f"Has syntax validation: {capabilities['syntax_validation']}")
print(f"Has idiom detection: {capabilities['idiom_detection']}")

# Validate code
code = "def hello(): print('Hello')"
is_valid, errors = LanguageSupport.validate_syntax(code, "python")

# Detect idioms
idioms = LanguageSupport.detect_idioms(code, "python")
print(f"Idioms found: {idioms}")
```

### Custom Benchmarks

```python
from src.multilang_ai_improvement import BenchmarkRunner, Problem

# Create custom benchmark
problems = [
    Problem(
        id="custom_1",
        prompt="Write a function to reverse a string",
        canonical_solution="def reverse(s): return s[::-1]",
        test_cases=[
            ("reverse('hello')", "'olleh'"),
            ("reverse('world')", "'dlrow'")
        ]
    ),
    # ... more problems
]

benchmark = BenchmarkRunner(problems=problems)

# Run evaluation
results = benchmark.run(
    model_name="deepseek-coder:33b",
    model_endpoint="http://localhost:11434"
)
```

---

## Training Workflows

### Workflow 1: Quick Improvement (1 day)

**Goal**: 5-10% Pass@1 improvement

```bash
# Step 1: Baseline evaluation (10 min)
python -m src.multilang_ai_improvement.cli evaluate \
    --model deepseek-coder:33b \
    --languages python \
    --max-problems 50

# Note baseline Pass@1

# Step 2: Generate focused training data (30 min)
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --patterns "algorithms,data_structures" \
    --samples 2000 \
    --output data/quick_train.jsonl

# Step 3: Create fine-tuning script (5 min)
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data data/quick_train.jsonl \
    --output-model models/quick_improved \
    --method lora \
    --lora-rank 8 \
    --epochs 2 \
    --create-script

# Step 4: Review and customize script (10 min)
# Edit train_quick_improved.py if needed

# Step 5: Train (4-8 hours depending on hardware)
python train_quick_improved.py

# Step 6: Evaluate improvement (10 min)
python -m src.multilang_ai_improvement.cli compare \
    --models "deepseek-coder:33b,models/quick_improved" \
    --languages python \
    --max-problems 50

# Expected: +5-10% Pass@1
```

### Workflow 2: Domain Specialization (3-5 days)

**Goal**: 15-20% improvement in specific domain

```bash
# Example: Web Development Specialist

# Day 1: Data generation
python -m src.multilang_ai_improvement.cli generate-data \
    --language javascript \
    --patterns "web_apis,async,dom_manipulation,fetch,promises" \
    --difficulties "intermediate,advanced" \
    --samples 10000 \
    --output data/web_js.jsonl

python -m src.multilang_ai_improvement.cli generate-data \
    --language typescript \
    --patterns "types,interfaces,generics,async" \
    --difficulties "intermediate,advanced" \
    --samples 5000 \
    --output data/web_ts.jsonl

# Day 2-3: Training
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data "data/web_js.jsonl,data/web_ts.jsonl" \
    --output-model models/web-specialist \
    --method lora \
    --lora-rank 16 \
    --epochs 5 \
    --create-script

python train_web-specialist.py

# Day 4: Evaluation
python -m src.multilang_ai_improvement.cli compare \
    --models "deepseek-coder:33b,models/web-specialist" \
    --languages "javascript,typescript" \
    --max-problems 164

# Day 5: Iteration
# - Analyze weaknesses
# - Generate targeted training data for weak areas
# - Fine-tune again
```

### Workflow 3: Maximum Performance (2-4 weeks)

**Goal**: 25-35% improvement, production-grade model

```bash
# Week 1: Comprehensive data generation

# Download high-quality datasets
python scripts/download_unlimited_resources_v2.py
# Select: "Training Ready" preset

# Generate diverse synthetic data
for difficulty in beginner intermediate advanced expert; do
    python -m src.multilang_ai_improvement.cli generate-data \
        --language python \
        --difficulties $difficulty \
        --samples 10000 \
        --output data/python_${difficulty}.jsonl
done

# Week 2: Initial training with curriculum learning
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data "data/python_beginner.jsonl,data/python_intermediate.jsonl,data/python_advanced.jsonl,data/python_expert.jsonl" \
    --curriculum \
    --output-model models/phase1 \
    --method lora \
    --epochs 5

# Week 3: Identify weaknesses and retrain
python -m src.multilang_ai_improvement.cli analyze \
    --model models/phase1 \
    --languages python \
    --generate-report

# Generate targeted training data based on analysis
# ... (custom data generation for identified weak areas)

# Fine-tune on weaknesses
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model models/phase1 \
    --training-data data/targeted_improvements.jsonl \
    --output-model models/phase2 \
    --method lora

# Week 4: Final evaluation and optimization
python -m src.multilang_ai_improvement.cli evaluate \
    --model models/phase2 \
    --languages all \
    --max-problems 164 \
    --metrics all \
    --save-results final_evaluation.json

# Production packaging
# - Export model
# - Create API wrapper
# - Deploy to production
```

---

## Performance Optimization

### Hardware Optimization

#### Single GPU Setup

```yaml
# config/multilang_improvement.yaml
training:
  fine_tuning:
    batch_size: 8
    gradient_accumulation_steps: 4
    mixed_precision: true  # Use FP16/BF16
    gradient_checkpointing: true
    
    lora:
      rank: 16  # Sweet spot for 24GB VRAM
```

#### Multi-GPU Setup

```yaml
training:
  fine_tuning:
    distributed:
      enabled: true
      num_gpus: 4
      strategy: "deepspeed"  # or "fsdp"
      
    batch_size: 32  # Total across GPUs
    gradient_accumulation_steps: 2
```

#### CPU-Only Setup

```yaml
training:
  fine_tuning:
    batch_size: 1
    gradient_accumulation_steps: 32  # Compensate for small batch
    mixed_precision: false  # CPU doesn't benefit
    num_workers: 8  # Parallel data loading
```

### Memory Optimization

**Problem**: Out of Memory (OOM) errors

**Solutions (in order of preference)**:

1. **Use LoRA instead of full fine-tuning**
   ```bash
   --method lora --lora-rank 8  # Even lower rank if needed
   ```

2. **Reduce batch size + increase gradient accumulation**
   ```bash
   --batch-size 2 --gradient-accumulation-steps 16
   ```

3. **Enable gradient checkpointing**
   ```bash
   --gradient-checkpointing
   ```

4. **Use smaller model**
   ```bash
   --base-model codegemma:7b  # Instead of 33B
   ```

5. **Quantization (for inference)**
   ```bash
   --quantization 8bit  # or 4bit
   ```

### Speed Optimization

**Training Speed**:

1. **Mixed precision training**: 2-3x speedup
   ```yaml
   mixed_precision: true
   ```

2. **Flash Attention**: 2-4x speedup (requires CUDA 11.8+)
   ```bash
   pip install flash-attn
   ```

3. **Compile model** (PyTorch 2.0+): 30-50% speedup
   ```python
   model = torch.compile(model)
   ```

4. **DeepSpeed**: Multi-GPU optimization
   ```yaml
   strategy: "deepspeed"
   ```

**Evaluation Speed**:

1. **Reduce max_problems for iteration**
   ```bash
   --max-problems 10  # Quick sanity check
   ```

2. **Parallel evaluation**
   ```bash
   --num-workers 4
   ```

3. **Use vLLM for inference** (Linux only)
   ```python
   backend: "vllm"
   ```

---

## Production Deployment

### Model Export

```python
# Export fine-tuned model
from src.multilang_ai_improvement import FineTuner

tuner = FineTuner.load("models/improved")

# Export for different backends
tuner.export_to_ollama("improved-model")
tuner.export_to_huggingface("your-org/improved-model")
tuner.export_to_onnx("improved-model.onnx")
```

### API Wrapper

```python
# production/api.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.multilang_ai_improvement import MultiLanguageEvaluator

app = FastAPI()

evaluator = MultiLanguageEvaluator(
    model_name="improved-model",
    model_endpoint="http://localhost:11434"
)

class CodeRequest(BaseModel):
    prompt: str
    language: str
    max_tokens: int = 2048

@app.post("/generate")
async def generate_code(request: CodeRequest):
    try:
        code = evaluator.generate(
            prompt=request.prompt,
            language=request.language,
            max_tokens=request.max_tokens
        )
        
        # Validate generated code
        is_valid, errors = evaluator.validate(code, request.language)
        
        return {
            "code": code,
            "valid": is_valid,
            "errors": errors if not is_valid else None
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Run: uvicorn production.api:app --host 0.0.0.0 --port 8000
```

### Docker Deployment

```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements-multilang.txt .
RUN pip install --no-cache-dir -r requirements-multilang.txt

# Copy application
COPY . .

# Expose API port
EXPOSE 8000

# Run API server
CMD ["uvicorn", "production.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# Build and run
docker build -t code-improvement-api .
docker run -p 8000:8000 --gpus all code-improvement-api
```

### Kubernetes Deployment

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: code-improvement-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: code-improvement-api
  template:
    metadata:
      labels:
        app: code-improvement-api
    spec:
      containers:
      - name: api
        image: your-registry/code-improvement-api:latest
        ports:
        - containerPort: 8000
        resources:
          limits:
            nvidia.com/gpu: 1
            memory: "32Gi"
          requests:
            memory: "16Gi"
        env:
        - name: MODEL_NAME
          value: "improved-model"
        - name: MODEL_ENDPOINT
          value: "http://ollama-service:11434"
---
apiVersion: v1
kind: Service
metadata:
  name: code-improvement-api
spec:
  selector:
    app: code-improvement-api
  ports:
  - port: 80
    targetPort: 8000
  type: LoadBalancer
```

---

## Advanced Topics

### Custom Language Addition

```python
# src/multilang_ai_improvement/custom_languages.py
from src.multilang_ai_improvement import LanguageSupport

# Register new language
LanguageSupport.register_language(
    name="mylang",
    tier=3,
    file_extensions=[".ml"],
    syntax_validator=mylang_validate_syntax,
    idiom_patterns=mylang_idioms,
    benchmark_adapter=mylang_benchmark_adapter
)

def mylang_validate_syntax(code: str) -> tuple[bool, list[str]]:
    """Validate MyLang syntax"""
    # Custom validation logic
    pass

mylang_idioms = {
    "pattern_matching": r"match .+ with",
    "pipe_operator": r".+ \|> .+",
    # ... more patterns
}

def mylang_benchmark_adapter(problem: Problem) -> Problem:
    """Adapt standard benchmarks to MyLang"""
    # Translation logic
    pass
```

### Custom Metrics

```python
from src.multilang_ai_improvement import MetricsCalculator

# Register custom metric
@MetricsCalculator.register_metric("code_complexity")
def calculate_complexity(generated_code: str, reference_code: str) -> float:
    """Calculate cyclomatic complexity difference"""
    gen_complexity = compute_complexity(generated_code)
    ref_complexity = compute_complexity(reference_code)
    return abs(gen_complexity - ref_complexity) / max(gen_complexity, ref_complexity)

# Use in evaluation
results = evaluator.evaluate(
    languages=["python"],
    metrics=["pass_at_k", "code_complexity"]
)
```

### Experiment Tracking

```python
# With Weights & Biases
import wandb

wandb.init(project="code-improvement", name="experiment-1")

tuner = FineTuner(
    base_model="deepseek-coder:33b",
    training_data="data/train.jsonl",
    experiment_tracker="wandb"
)

tuner.fine_tune(epochs=5)

# Logs automatically tracked:
# - Training loss
# - Validation loss
# - Learning rate
# - Gradient norms
# - GPU utilization
```

### Multi-Agent Training

```python
# Train specialist agents for different tasks
agents = {
    "algorithms": train_specialist("algorithms", patterns=["sorting", "searching", "dynamic_programming"]),
    "web_dev": train_specialist("web_dev", patterns=["apis", "async", "dom"]),
    "data_processing": train_specialist("data_processing", patterns=["etl", "analysis", "visualization"])
}

# Route requests to appropriate specialist
def generate_code(prompt: str) -> str:
    task_type = classify_task(prompt)
    specialist = agents[task_type]
    return specialist.generate(prompt)
```

---

## Troubleshooting

### Common Issues

#### 1. "Tree-sitter parser not found"

**Cause**: Missing language parser

**Solution**:
```bash
pip install tree-sitter-languages  # Easiest solution
# OR
pip install tree-sitter-python tree-sitter-javascript ...  # Individual parsers
```

#### 2. "CUDA out of memory"

**Cause**: Model/batch too large for GPU

**Solutions**:
```bash
# Option 1: Reduce batch size
--batch-size 2 --gradient-accumulation-steps 16

# Option 2: Use LoRA
--method lora --lora-rank 8

# Option 3: Enable optimizations
--gradient-checkpointing --mixed-precision true

# Option 4: Use smaller model
--base-model codegemma:7b
```

#### 3. "Model generates invalid syntax"

**Cause**: Model not properly trained on target language

**Solutions**:
1. Generate more training data with correct syntax
2. Increase training epochs
3. Use syntax-focused training data
4. Post-process with validation and retry

```python
def generate_valid_code(prompt, max_retries=5):
    for _ in range(max_retries):
        code = model.generate(prompt)
        if validate_syntax(code):
            return code
    return None  # Failed after retries
```

#### 4. "Evaluation too slow"

**Cause**: Large models, many problems, or slow backend

**Solutions**:
```bash
# Option 1: Reduce problem count for iteration
--max-problems 10

# Option 2: Use faster backend
--backend vllm  # Linux only, 2-10x faster

# Option 3: Parallel evaluation
--num-workers 4

# Option 4: Use smaller model for rapid prototyping
--model codegemma:7b
```

#### 5. "Training loss not decreasing"

**Cause**: Learning rate too high/low, bad data, or model issue

**Solutions**:
1. Try different learning rates:
   ```bash
   --learning-rate 1e-5  # Lower
   --learning-rate 1e-3  # Higher
   ```

2. Check training data quality:
   ```python
   # Validate training data
   from src.multilang_ai_improvement import validate_training_data
   
   issues = validate_training_data("data/train.jsonl")
   if issues:
       print("Data issues:", issues)
   ```

3. Use learning rate scheduler:
   ```yaml
   training:
     learning_rate_scheduler:
       type: "cosine"
       warmup_steps: 1000
   ```

---

## Performance Benchmarks

### Expected Results by Approach

| Approach | Time | Pass@1 | Cost | Difficulty |
|----------|------|--------|------|------------|
| **Use SOTA Model** | 15 min | 75-80% | $0 | ⭐ Easy |
| **Quick Fine-Tune** | 1 day | 80-85% | $0-50 | ⭐⭐ Medium |
| **Domain Specialist** | 1 week | 85-90% | $100-500 | ⭐⭐⭐ Medium-Hard |
| **Maximum Performance** | 1 month | 90-95% | $1K-10K | ⭐⭐⭐⭐ Expert |

### Hardware Requirements

| Approach | Min GPU | Rec GPU | RAM | Storage |
|----------|---------|---------|-----|---------|
| **Evaluation Only** | None (CPU) | GTX 1080 | 16GB | 50GB |
| **LoRA Fine-Tuning** | RTX 3060 12GB | RTX 3090 24GB | 32GB | 200GB |
| **Full Fine-Tuning** | RTX 3090 24GB | A100 80GB | 64GB | 500GB |
| **Multi-GPU Training** | 2× A100 | 8× A100 | 128GB | 2TB |

---

## Resources

### Documentation
- **GETTING_STARTED.md**: Quick start guide with paths
- **This file**: Complete technical reference
- **START_HERE_MULTILANG.md**: System overview
- **UNLIMITED_RESOURCES_TRAINING.md**: Resource management

### Code Examples
- `examples/multilang_improvement_demo.py`: API usage examples
- `examples/custom_benchmark.py`: Custom benchmark creation
- `examples/production_deployment.py`: Production setup

### Community
- GitHub Issues: Bug reports and feature requests
- Discussions: Q&A and best practices
- Discord: Real-time help (link in README)

---

## Contributing

We welcome contributions! Areas needing help:

1. **New language support** (Tier 3 → Tier 2 promotion)
2. **Additional benchmarks** (domain-specific)
3. **Performance optimizations**
4. **Documentation improvements**
5. **Example workflows**

See `CONTRIBUTING.md` for guidelines.

---

## Changelog

### v2.0.0 (Current)
- Enhanced resource downloader with progress tracking
- Improved documentation structure
- Better CLI error messages
- Performance optimizations
- Production deployment guides

### v1.0.0
- Initial release
- 34 language support
- 3 benchmark suites
- Training data generation
- Fine-tuning support

---

## License

MIT License - See LICENSE file for details

---

**🎉 You now have everything needed to train SOTA code generation models!**

**Questions?** Check the other docs or open an issue.

**Success?** Share your results with the community!
