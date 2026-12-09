# ⚡ Quick Reference Card

**Multi-Language AI Code Improvement System v2.1**

> Print this or keep it handy for daily use!

---

## 🎯 Most Common Commands

### Evaluate a Model
```bash
python -m src.multilang_ai_improvement.cli evaluate \
    --model deepseek-coder:33b \
    --languages python \
    --max-problems 50
```

### Generate Training Data
```bash
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --samples 10000 \
    --output data/train.jsonl
```

### Fine-Tune Model
```bash
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model deepseek-coder:33b \
    --training-data data/train.jsonl \
    --output-model models/improved \
    --create-script
```

### Compare Models
```bash
python -m src.multilang_ai_improvement.cli compare \
    --models "model1,model2,model3" \
    --languages python \
    --max-problems 50
```

---

## 📊 Key Metrics Cheat Sheet

| Metric | Good | Great | SOTA |
|--------|------|-------|------|
| **Pass@1** | 60% | 75% | 85%+ |
| **Syntax** | 90% | 95% | 98%+ |
| **Idiom** | 65% | 75% | 85%+ |
| **CodeBLEU** | 70 | 80 | 85+ |

---

## 🎨 Supported Languages (Quick List)

**Tier 1 (Full Support)**:
Python, JavaScript, TypeScript, Java, C++, C, C#, Go, Rust, Swift, Kotlin, Scala, Ruby, PHP, R

**Tier 2 (Experimental)**:
Haskell, OCaml, F#, Erlang, Elixir, Clojure, Lua, Perl, Fortran, Ada, Pascal

**Tier 3 (Emerging)**:
Zig, Nim, Crystal, V, Odin, Carbon, Mojo, Roc

---

## 🛠️ Configuration Quick Edit

**File**: `config/multilang_improvement.yaml`

```yaml
models:
  primary:
    name: "deepseek-coder:33b"
    endpoint: "http://localhost:11434"
    temperature: 0.1

training:
  fine_tuning:
    method: "lora"  # or "full"
    batch_size: 8
    epochs: 5
    learning_rate: 1e-4
```

---

## 🚨 Troubleshooting (Most Common)

### CUDA Out of Memory
```bash
--batch-size 2 --gradient-accumulation-steps 16
```

### Model Not Found
```bash
ollama list
ollama pull deepseek-coder:33b
```

### Slow Evaluation
```bash
--max-problems 10  # Quick test
```

### Training Not Improving
```bash
# Try different learning rate
--learning-rate 1e-5  # or 1e-3
```

---

## 📈 Expected Improvement Timeline

| Time | Action | Pass@1 |
|------|--------|--------|
| **5 min** | Setup SOTA model | 75-80% |
| **1 day** | Quick fine-tune | +5-10% |
| **1 week** | Domain specialist | +15-20% |
| **1 month** | Maximum performance | +25-35% |

---

## 💾 Hardware Requirements Quick Guide

| Use Case | GPU | RAM | Storage |
|----------|-----|-----|---------|
| **Evaluation** | Optional | 16GB | 50GB |
| **LoRA Fine-tune** | RTX 3090 | 32GB | 200GB |
| **Full Training** | A100 | 128GB | 2TB |

---

## 🔗 Essential Links

- **Start**: [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)
- **Quick Start**: [GETTING_STARTED.md](GETTING_STARTED.md)
- **Full Guide**: [COMPLETE_GUIDE.md](COMPLETE_GUIDE.md)
- **Config**: `config/multilang_improvement.yaml`
- **Examples**: `examples/` directory

---

## 🎓 Learning Path (4 Weeks)

**Week 1**: Setup + Exploration
**Week 2**: Training Basics
**Week 3**: Advanced Usage
**Week 4**: Production Deployment

---

## 🐍 Python API Quick Start

```python
from src.multilang_ai_improvement import MultiLanguageEvaluator

evaluator = MultiLanguageEvaluator(model_name="deepseek-coder:33b")
results = evaluator.evaluate(languages=["python"], max_problems=50)
print(f"Pass@1: {results['python']['pass_at_1']:.1%}")
```

---

## 📦 Installation One-Liner

```bash
pip install -r requirements-multilang.txt && ./scripts/setup_unlimited.sh
```

---

## ⭐ Best Practices

1. **Start Small**: 10 problems → 50 → Full benchmark
2. **Use LoRA**: 4-10x less memory, almost same performance
3. **Curriculum Learning**: Beginner → Expert progression
4. **Monitor Training**: Watch for overfitting
5. **Version Models**: Track all experiments

---

## 🎯 Success Checklist

- [ ] Model downloaded
- [ ] Baseline evaluated
- [ ] Training data generated
- [ ] Model fine-tuned
- [ ] Improvement measured
- [ ] Deployed to production

---

## 💡 Pro Tips

**Tip 1**: Use `--max-problems 10` for rapid iteration

**Tip 2**: Enable `mixed_precision: true` for 2-3x speed

**Tip 3**: Start with LoRA rank 8, increase if needed

**Tip 4**: Use `--create-script` to review before training

**Tip 5**: Compare against baseline after every change

---

## 🎨 CLI Flags Cheat Sheet

### Global Flags
- `--help` - Show help
- `--version` - Show version
- `--verbose` - Detailed output
- `--quiet` - Minimal output

### Evaluate Flags
- `--model` - Model name
- `--languages` - Languages to test
- `--max-problems` - Number of problems
- `--output-format` - json, html, terminal
- `--save-results` - Save path

### Generate-Data Flags
- `--language` - Target language
- `--patterns` - Code patterns
- `--difficulties` - Difficulty levels
- `--samples` - Number of examples
- `--output` - Output file

### Fine-Tune Flags
- `--base-model` - Starting model
- `--training-data` - Training file
- `--output-model` - Output path
- `--method` - lora or full
- `--create-script` - Generate script
- `--epochs` - Training epochs
- `--batch-size` - Batch size

---

## 📊 Metric Formulas

**Pass@1**: % of problems solved correctly on first attempt

**Pass@k**: Probability ≥1 of k attempts solves the problem

**Syntax Accuracy**: Valid AST parses / Total attempts

**Idiom Score**: Detected idioms / Expected idioms

**CodeBLEU**: Weighted(BLEU + AST + DataFlow)

---

## 🚀 Emergency Quick Start

```bash
# Absolute fastest way to get running:
./scripts/setup_unlimited.sh && ollama run deepseek-coder:33b
```

That's it! You're ready to go! 🎉

---

## 📞 Get Help

**Documentation**: [DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)

**Issues**: GitHub Issues

**Community**: Discord (link in README)

---

**Keep this card handy! Print it, bookmark it, or pin it!**

**Version**: 2.1.0 | **Updated**: Dec 2024
