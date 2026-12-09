#!/bin/bash
# System Design & Architecture Training Script

set -e

echo "=================================="
echo "System Design Training"
echo "=================================="
echo ""
echo "Total Topics: 18"
echo "Estimated Data: 238.0 GB"
echo ""

# Phase 1: Foundation (Weeks 1-2)
echo "[Phase 1] Foundation Topics..."

echo "  Collecting SOLID Principles data..."
python scripts/collect_system_design_data.py \
    --topic "SOLID Principles" \
    --size-gb 5 \
    --output data/system_design/solid_principles

echo "  Collecting Design Patterns (GoF) data..."
python scripts/collect_system_design_data.py \
    --topic "Design Patterns (GoF)" \
    --size-gb 8 \
    --output data/system_design/design_patterns_(gof)

echo "  Collecting Architectural Patterns data..."
python scripts/collect_system_design_data.py \
    --topic "Architectural Patterns" \
    --size-gb 10 \
    --output data/system_design/architectural_patterns

echo "  Collecting Data Structures & Algorithms data..."
python scripts/collect_system_design_data.py \
    --topic "Data Structures & Algorithms" \
    --size-gb 12 \
    --output data/system_design/data_structures_&_algorithms

# Phase 2: Training
echo "[Phase 2] Training on system design patterns..."
python train_system_design_model.py \
    --data-dir data/system_design \
    --output-model models/system-design-expert \
    --epochs 10

# Phase 3: Evaluation
echo "[Phase 3] Evaluating system design knowledge..."
python evaluate_system_design.py \
    --model models/system-design-expert \
    --test-cases data/system_design/test_cases

echo ""
echo "=================================="
echo "Training Complete!"
echo "=================================="
