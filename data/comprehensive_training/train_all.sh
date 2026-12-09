#!/bin/bash
# Comprehensive Multi-Language AI Training Script
# Generated automatically - trains on 60 languages

set -e

echo "=================================="
echo "Multi-Language AI Training"
echo "=================================="
echo ""
echo "Total Languages: 60"
echo "Estimated Data: 269.0 GB"
echo ""

# Phase 1: Setup
echo "[Phase 1] Setting up environment..."
python -m pip install -r requirements-unlimited.txt

# Phase 2: Data Collection
echo "[Phase 2] Collecting training data..."

echo "  Collecting python data..."
python scripts/collect_language_data.py \
    --language python \
    --size 10 \
    --output data/raw/python

echo "  Collecting javascript data..."
python scripts/collect_language_data.py \
    --language javascript \
    --size 10 \
    --output data/raw/javascript

echo "  Collecting typescript data..."
python scripts/collect_language_data.py \
    --language typescript \
    --size 10 \
    --output data/raw/typescript

echo "  Collecting java data..."
python scripts/collect_language_data.py \
    --language java \
    --size 10 \
    --output data/raw/java

echo "  Collecting cpp data..."
python scripts/collect_language_data.py \
    --language cpp \
    --size 10 \
    --output data/raw/cpp

echo "  Collecting c data..."
python scripts/collect_language_data.py \
    --language c \
    --size 10 \
    --output data/raw/c

echo "  Collecting csharp data..."
python scripts/collect_language_data.py \
    --language csharp \
    --size 10 \
    --output data/raw/csharp

echo "  Collecting go data..."
python scripts/collect_language_data.py \
    --language go \
    --size 10 \
    --output data/raw/go

echo "  Collecting rust data..."
python scripts/collect_language_data.py \
    --language rust \
    --size 10 \
    --output data/raw/rust

echo "  Collecting dart data..."
python scripts/collect_language_data.py \
    --language dart \
    --size 3 \
    --output data/raw/dart

echo "  Collecting html data..."
python scripts/collect_language_data.py \
    --language html \
    --size 2 \
    --output data/raw/html

echo "  Collecting css data..."
python scripts/collect_language_data.py \
    --language css \
    --size 2 \
    --output data/raw/css

echo "  Collecting bash data..."
python scripts/collect_language_data.py \
    --language bash \
    --size 2 \
    --output data/raw/bash

echo "  Collecting powershell data..."
python scripts/collect_language_data.py \
    --language powershell \
    --size 2 \
    --output data/raw/powershell

echo "  Collecting sql data..."
python scripts/collect_language_data.py \
    --language sql \
    --size 3 \
    --output data/raw/sql

echo "  Collecting julia data..."
python scripts/collect_language_data.py \
    --language julia \
    --size 3 \
    --output data/raw/julia

echo "  Collecting solidity data..."
python scripts/collect_language_data.py \
    --language solidity \
    --size 2 \
    --output data/raw/solidity

echo "  Collecting swift data..."
python scripts/collect_language_data.py \
    --language swift \
    --size 10 \
    --output data/raw/swift

echo "  Collecting kotlin data..."
python scripts/collect_language_data.py \
    --language kotlin \
    --size 10 \
    --output data/raw/kotlin

echo "  Collecting scala data..."
python scripts/collect_language_data.py \
    --language scala \
    --size 10 \
    --output data/raw/scala

echo "  Collecting ruby data..."
python scripts/collect_language_data.py \
    --language ruby \
    --size 10 \
    --output data/raw/ruby

echo "  Collecting php data..."
python scripts/collect_language_data.py \
    --language php \
    --size 10 \
    --output data/raw/php

echo "  Collecting r data..."
python scripts/collect_language_data.py \
    --language r \
    --size 10 \
    --output data/raw/r

# Phase 3: Synthetic Generation
echo "[Phase 3] Generating synthetic data..."

echo "  Generating python synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language python \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/python.jsonl

echo "  Generating javascript synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language javascript \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/javascript.jsonl

echo "  Generating typescript synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language typescript \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/typescript.jsonl

echo "  Generating java synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language java \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/java.jsonl

echo "  Generating cpp synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language cpp \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/cpp.jsonl

echo "  Generating c synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language c \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/c.jsonl

echo "  Generating csharp synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language csharp \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/csharp.jsonl

echo "  Generating go synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language go \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/go.jsonl

echo "  Generating rust synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language rust \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/rust.jsonl

echo "  Generating dart synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \
    --language dart \
    --patterns "algorithms,data_structures,web,databases" \
    --samples 10000 \
    --output data/synthetic/dart.jsonl

# Phase 4: Fine-Tuning
echo "[Phase 4] Fine-tuning models..."
python -m src.multilang_ai_improvement.cli fine-tune \
    --base-model codellama:7b \
    --training-data data/synthetic/*.jsonl \
    --output-model models/multilang-specialist \
    --method lora \
    --epochs 5

# Phase 5: Evaluation
echo "[Phase 5] Evaluating model..."
python -m src.multilang_ai_improvement.cli evaluate \
    --model models/multilang-specialist \
    --languages python,javascript,java,cpp,go,rust \
    --max-problems 50 \
    --output-format html

echo ""
echo "=================================="
echo "Training Complete!"
echo "=================================="
