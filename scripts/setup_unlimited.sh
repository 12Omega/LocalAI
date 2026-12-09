#!/bin/bash

# Unlimited Resources Training Setup Script
# This script sets up everything needed for training with unlimited resources

set -e  # Exit on error

echo "╔══════════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                              ║"
echo "║          🚀 UNLIMITED RESOURCES TRAINING SETUP 🚀                            ║"
echo "║                                                                              ║"
echo "╚══════════════════════════════════════════════════════════════════════════════╝"
echo ""

# Check Python version
echo "🐍 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   Python version: $python_version"

# Install dependencies
echo ""
echo "📦 Installing dependencies..."
pip install --upgrade pip
pip install -r requirements-unlimited.txt

# Install Git LFS for large files
echo ""
echo "📁 Setting up Git LFS..."
if ! command -v git-lfs &> /dev/null; then
    echo "   Installing Git LFS..."
    git lfs install
else
    echo "   ✓ Git LFS already installed"
fi

# Check for Ollama
echo ""
echo "🦙 Checking for Ollama..."
if command -v ollama &> /dev/null; then
    echo "   ✓ Ollama is installed"
    ollama_version=$(ollama --version 2>&1)
    echo "   Version: $ollama_version"
else
    echo "   ⚠️  Ollama not found"
    echo "   Install from: https://ollama.ai"
    echo "   Or run: curl https://ollama.ai/install.sh | sh"
fi

# Check for CUDA/GPU
echo ""
echo "🎮 Checking for GPU support..."
if command -v nvidia-smi &> /dev/null; then
    echo "   ✓ NVIDIA GPU detected"
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
else
    echo "   ⚠️  No NVIDIA GPU detected"
    echo "   Training will use CPU (much slower)"
fi

# Create directories
echo ""
echo "📂 Creating directory structure..."
mkdir -p unlimited_resources/{models,datasets,repos}
mkdir -p training_data
mkdir -p models
mkdir -p evaluation_results
echo "   ✓ Directories created"

# Download best model via Ollama
echo ""
echo "🤖 Downloading best model (DeepSeek-Coder-33B)..."
read -p "Download DeepSeek-Coder-33B via Ollama? (y/n): " download_model

if [ "$download_model" = "y" ]; then
    if command -v ollama &> /dev/null; then
        echo "   📥 Pulling deepseek-coder:33b (this may take 10-30 minutes)..."
        ollama pull deepseek-coder:33b
        echo "   ✅ Model downloaded!"
    else
        echo "   ❌ Ollama not installed, skipping model download"
    fi
else
    echo "   Skipping model download"
fi

# Update configuration
echo ""
echo "⚙️  Updating configuration..."
cat > config/multilang_improvement_unlimited.yaml << EOF
# Unlimited Resources Configuration

models:
  primary:
    name: "deepseek-coder:33b"
    endpoint: "http://localhost:11434"
    backend: "ollama"
    temperature: 0.1
    max_tokens: 8192
    context_length: 16384

training:
  use_unlimited_resources: true
  
  fine_tuning:
    enabled: true
    method: "lora"
    batch_size: 8  # Increase if you have more VRAM
    gradient_accumulation_steps: 4
    epochs: 5
    learning_rate: 1e-4
    warmup_steps: 1000
    max_seq_length: 4096
    
    lora:
      rank: 16
      alpha: 32
      dropout: 0.05
  
  distributed:
    enabled: false  # Set to true if you have multiple GPUs
    num_gpus: 1
    
evaluation:
  benchmarks:
    - name: "humaneval"
      enabled: true
      max_problems: 164
    - name: "mbpp"
      enabled: true
      max_problems: 974
    - name: "multipl-e"
      enabled: true

resources:
  gpu:
    enabled: true
    memory_fraction: 0.95
  cpu:
    num_workers: 8
EOF

echo "   ✓ Configuration saved to config/multilang_improvement_unlimited.yaml"

# Run test evaluation
echo ""
echo "🧪 Running test evaluation..."
read -p "Run evaluation on DeepSeek-Coder-33B? (y/n): " run_eval

if [ "$run_eval" = "y" ]; then
    if command -v ollama &> /dev/null; then
        echo "   Running evaluation on 10 problems..."
        python -m src.multilang_ai_improvement.cli evaluate \
            --model deepseek-coder:33b \
            --languages python \
            --max-problems 10
        echo "   ✅ Evaluation complete!"
    else
        echo "   ❌ Ollama not available, skipping evaluation"
    fi
else
    echo "   Skipping evaluation"
fi

# Display next steps
echo ""
echo "╔══════════════════════════════════════════════════════════════════════════════╗"
echo "║                                                                              ║"
echo "║                        ✅ SETUP COMPLETE! ✅                                  ║"
echo "║                                                                              ║"
echo "╚══════════════════════════════════════════════════════════════════════════════╝"
echo ""
echo "📋 Next Steps:"
echo ""
echo "1. Download more resources (optional):"
echo "   python scripts/download_unlimited_resources.py"
echo ""
echo "2. Evaluate the model:"
echo "   python -m src.multilang_ai_improvement.cli evaluate \\"
echo "       --model deepseek-coder:33b \\"
echo "       --languages python,javascript,rust \\"
echo "       --max-problems 50"
echo ""
echo "3. Generate training data:"
echo "   python -m src.multilang_ai_improvement.cli generate-data \\"
echo "       --language python --samples 10000 \\"
echo "       --output training_data/python_10k.jsonl"
echo ""
echo "4. Fine-tune the model:"
echo "   python -m src.multilang_ai_improvement.cli fine-tune \\"
echo "       --base-model deepseek-coder:33b \\"
echo "       --training-data training_data/python_10k.jsonl \\"
echo "       --output-model models/deepseek-improved"
echo ""
echo "5. Use the model directly:"
echo "   ollama run deepseek-coder:33b"
echo ""
echo "📚 Documentation:"
echo "   - Quick Start: MULTILANG_AI_QUICKSTART.md"
echo "   - Unlimited Resources Guide: UNLIMITED_RESOURCES_TRAINING.md"
echo "   - Complete System: MULTILANG_AI_COMPLETE_SYSTEM.md"
echo ""
echo "🎉 Happy training!"
