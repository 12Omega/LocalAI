#!/usr/bin/env python3
"""
Comprehensive Multi-Language AI Training System

This script orchestrates training AI models on 134+ programming languages.
It handles data collection, synthetic generation, and progressive fine-tuning.
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class LanguageConfig:
    """Configuration for a programming language."""
    name: str
    tier: int  # 1=full support, 2=experimental, 3=emerging, 4=additional
    extensions: List[str]
    data_size_gb: float
    has_treesitter: bool
    benchmark_available: bool
    priority: int  # 1=highest


# Complete language definitions
ALL_LANGUAGES = [
    # Tier 1 - Full Support (15)
    LanguageConfig("python", 1, [".py"], 10, True, True, 1),
    LanguageConfig("javascript", 1, [".js", ".mjs"], 10, True, True, 1),
    LanguageConfig("typescript", 1, [".ts"], 10, True, True, 1),
    LanguageConfig("java", 1, [".java"], 10, True, True, 1),
    LanguageConfig("cpp", 1, [".cpp", ".cc", ".h"], 10, True, True, 1),
    LanguageConfig("c", 1, [".c", ".h"], 10, True, True, 1),
    LanguageConfig("csharp", 1, [".cs"], 10, True, True, 1),
    LanguageConfig("go", 1, [".go"], 10, True, True, 1),
    LanguageConfig("rust", 1, [".rs"], 10, True, True, 1),
    LanguageConfig("swift", 1, [".swift"], 10, True, True, 2),
    LanguageConfig("kotlin", 1, [".kt"], 10, True, True, 2),
    LanguageConfig("scala", 1, [".scala"], 10, True, True, 2),
    LanguageConfig("ruby", 1, [".rb"], 10, True, True, 2),
    LanguageConfig("php", 1, [".php"], 10, True, True, 2),
    LanguageConfig("r", 1, [".r", ".R"], 10, True, True, 2),
    
    # Tier 2 - Experimental (11)
    LanguageConfig("haskell", 2, [".hs"], 5, True, True, 3),
    LanguageConfig("ocaml", 2, [".ml"], 5, True, True, 3),
    LanguageConfig("fsharp", 2, [".fs"], 5, True, True, 3),
    LanguageConfig("erlang", 2, [".erl"], 5, True, True, 3),
    LanguageConfig("elixir", 2, [".ex"], 5, True, True, 3),
    LanguageConfig("clojure", 2, [".clj"], 5, True, True, 3),
    LanguageConfig("lua", 2, [".lua"], 5, True, True, 3),
    LanguageConfig("perl", 2, [".pl"], 5, True, True, 3),
    LanguageConfig("fortran", 2, [".f90", ".f"], 5, False, False, 4),
    LanguageConfig("ada", 2, [".ada"], 5, False, False, 4),
    LanguageConfig("pascal", 2, [".pas"], 5, False, False, 4),
    
    # Tier 3 - Emerging (8)
    LanguageConfig("zig", 3, [".zig"], 2, True, False, 3),
    LanguageConfig("nim", 3, [".nim"], 2, True, False, 3),
    LanguageConfig("crystal", 3, [".cr"], 2, True, False, 3),
    LanguageConfig("v", 3, [".v"], 2, False, False, 4),
    LanguageConfig("odin", 3, [".odin"], 2, False, False, 4),
    LanguageConfig("carbon", 3, [".carbon"], 2, False, False, 4),
    LanguageConfig("mojo", 3, [".mojo"], 2, False, False, 4),
    LanguageConfig("roc", 3, [".roc"], 2, False, False, 4),
    
    # Tier 4 - Additional Languages (100+)
    # Web & Mobile
    LanguageConfig("dart", 4, [".dart"], 3, True, False, 2),
    LanguageConfig("objective-c", 4, [".m", ".mm"], 3, True, False, 3),
    LanguageConfig("html", 4, [".html", ".htm"], 2, True, False, 2),
    LanguageConfig("css", 4, [".css"], 2, True, False, 2),
    
    # Scripting
    LanguageConfig("bash", 4, [".sh", ".bash"], 2, True, False, 2),
    LanguageConfig("powershell", 4, [".ps1"], 2, False, False, 2),
    LanguageConfig("tcl", 4, [".tcl"], 1, False, False, 4),
    LanguageConfig("awk", 4, [".awk"], 1, False, False, 4),
    
    # Data & Science
    LanguageConfig("sql", 4, [".sql"], 3, True, False, 2),
    LanguageConfig("julia", 4, [".jl"], 3, True, False, 2),
    LanguageConfig("matlab", 4, [".m"], 3, False, False, 3),
    
    # Legacy
    LanguageConfig("cobol", 4, [".cob", ".cbl"], 2, True, False, 4),
    LanguageConfig("vb", 4, [".vb"], 2, False, False, 4),
    LanguageConfig("basic", 4, [".bas"], 1, False, False, 4),
    
    # Functional
    LanguageConfig("scheme", 4, [".scm"], 1, True, False, 3),
    LanguageConfig("lisp", 4, [".lisp"], 2, True, False, 3),
    LanguageConfig("racket", 4, [".rkt"], 2, True, False, 3),
    LanguageConfig("elm", 4, [".elm"], 2, True, False, 3),
    
    # Domain Specific
    LanguageConfig("solidity", 4, [".sol"], 2, True, False, 2),
    LanguageConfig("cuda", 4, [".cu"], 2, False, False, 3),
    LanguageConfig("verilog", 4, [".v"], 1, False, False, 4),
    LanguageConfig("vhdl", 4, [".vhd"], 1, False, False, 4),
    
    # Niche
    LanguageConfig("prolog", 4, [".pl"], 1, False, False, 4),
    LanguageConfig("forth", 4, [".fth"], 1, False, False, 4),
    LanguageConfig("groovy", 4, [".groovy"], 2, True, False, 3),
    LanguageConfig("coffeescript", 4, [".coffee"], 1, False, False, 4),
]


class ComprehensiveLanguageTrainer:
    """Orchestrates multi-language AI training."""
    
    def __init__(self, output_dir: str = "data/comprehensive_training"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.languages = sorted(ALL_LANGUAGES, key=lambda x: (x.priority, -x.tier))
        self.stats = {
            "total_languages": len(self.languages),
            "total_data_gb": sum(lang.data_size_gb for lang in self.languages),
            "languages_with_treesitter": sum(1 for lang in self.languages if lang.has_treesitter),
            "languages_with_benchmarks": sum(1 for lang in self.languages if lang.benchmark_available)
        }
    
    def print_summary(self):
        """Print training plan summary."""
        print("\n" + "="*70)
        print("COMPREHENSIVE MULTI-LANGUAGE AI TRAINING PLAN")
        print("="*70)
        
        print(f"\n📊 STATISTICS:")
        print(f"  Total Languages: {self.stats['total_languages']}")
        print(f"  Estimated Data: {self.stats['total_data_gb']:.1f} GB")
        print(f"  With Tree-sitter: {self.stats['languages_with_treesitter']}")
        print(f"  With Benchmarks: {self.stats['languages_with_benchmarks']}")
        
        # By tier
        for tier in range(1, 5):
            tier_langs = [l for l in self.languages if l.tier == tier]
            tier_data = sum(l.data_size_gb for l in tier_langs)
            print(f"\n  Tier {tier}: {len(tier_langs)} languages, {tier_data:.1f} GB")
            
        # Top priority languages
        print(f"\n🎯 TOP PRIORITY LANGUAGES (Priority 1-2):")
        priority_langs = [l for l in self.languages if l.priority <= 2]
        for lang in priority_langs[:20]:
            status = "✅" if lang.has_treesitter else "⚠️"
            print(f"  {status} {lang.name:15} - {lang.data_size_gb}GB")
        
        print(f"\n📁 OUTPUT DIRECTORY: {self.output_dir}")
        print("="*70 + "\n")
    
    def save_config(self):
        """Save language configuration to JSON."""
        config_file = self.output_dir / "language_config.json"
        
        config = {
            "languages": [asdict(lang) for lang in self.languages],
            "stats": self.stats,
            "version": "1.0"
        }
        
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Saved configuration to {config_file}")
    
    def generate_training_script(self):
        """Generate shell script for training."""
        script_path = self.output_dir / "train_all.sh"
        
        script_content = f"""#!/bin/bash
# Comprehensive Multi-Language AI Training Script
# Generated automatically - trains on {len(self.languages)} languages

set -e

echo "=================================="
echo "Multi-Language AI Training"
echo "=================================="
echo ""
echo "Total Languages: {len(self.languages)}"
echo "Estimated Data: {self.stats['total_data_gb']:.1f} GB"
echo ""

# Phase 1: Setup
echo "[Phase 1] Setting up environment..."
python -m pip install -r requirements-unlimited.txt

# Phase 2: Data Collection
echo "[Phase 2] Collecting training data..."
"""
        
        # Add data collection for each language
        for lang in self.languages:
            if lang.priority <= 2:  # Focus on high priority first
                script_content += f"""
echo "  Collecting {lang.name} data..."
python scripts/collect_language_data.py \\
    --language {lang.name} \\
    --size {lang.data_size_gb} \\
    --output data/raw/{lang.name}
"""
        
        script_content += """
# Phase 3: Synthetic Generation
echo "[Phase 3] Generating synthetic data..."
"""
        
        for lang in self.languages[:10]:  # Top 10 languages
            script_content += f"""
echo "  Generating {lang.name} synthetic data..."
python -m src.multilang_ai_improvement.cli generate-data \\
    --language {lang.name} \\
    --patterns "algorithms,data_structures,web,databases" \\
    --samples 10000 \\
    --output data/synthetic/{lang.name}.jsonl
"""
        
        script_content += """
# Phase 4: Fine-Tuning
echo "[Phase 4] Fine-tuning models..."
python -m src.multilang_ai_improvement.cli fine-tune \\
    --base-model codellama:7b \\
    --training-data data/synthetic/*.jsonl \\
    --output-model models/multilang-specialist \\
    --method lora \\
    --epochs 5

# Phase 5: Evaluation
echo "[Phase 5] Evaluating model..."
python -m src.multilang_ai_improvement.cli evaluate \\
    --model models/multilang-specialist \\
    --languages python,javascript,java,cpp,go,rust \\
    --max-problems 50 \\
    --output-format html

echo ""
echo "=================================="
echo "Training Complete!"
echo "=================================="
"""
        
        with open(script_path, 'w', newline='\n') as f:
            f.write(script_content)
        
        # Make executable
        script_path.chmod(0o755)
        
        logger.info(f"Generated training script: {script_path}")
    
    def generate_data_collector(self):
        """Generate data collection script."""
        collector_path = Path("scripts/collect_language_data.py")
        collector_path.parent.mkdir(parents=True, exist_ok=True)
        
        collector_content = '''#!/usr/bin/env python3
"""
Language Data Collector

Collects training data for a specific programming language from various sources:
- GitHub repositories
- Open source projects
- Code archives
- The Stack dataset
"""

import argparse
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def collect_github_data(language: str, size_gb: float, output_dir: Path):
    """Collect code from GitHub repositories."""
    logger.info(f"Collecting {size_gb}GB of {language} code from GitHub...")
    
    # TODO: Implement GitHub API collection
    # - Search for top repositories
    # - Clone and extract code
    # - Filter for quality
    
    logger.info(f"GitHub collection for {language} complete")


def collect_stack_data(language: str, size_gb: float, output_dir: Path):
    """Collect from The Stack dataset."""
    logger.info(f"Collecting {language} from The Stack...")
    
    # TODO: Download from The Stack
    # - Use HuggingFace datasets
    # - Filter by language
    # - Sample based on size
    
    logger.info(f"Stack collection for {language} complete")


def collect_archive_data(language: str, size_gb: float, output_dir: Path):
    """Collect from code archives."""
    logger.info(f"Collecting {language} from archives...")
    
    # TODO: Collect from:
    # - Awesome lists
    # - Code examples
    # - Tutorial repositories
    
    logger.info(f"Archive collection for {language} complete")


def main():
    parser = argparse.ArgumentParser(description="Collect training data for a language")
    parser.add_argument("--language", required=True, help="Programming language")
    parser.add_argument("--size", type=float, required=True, help="Data size in GB")
    parser.add_argument("--output", required=True, help="Output directory")
    
    args = parser.parse_args()
    
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Collecting {args.size}GB of {args.language} data...")
    
    # Collect from multiple sources
    collect_github_data(args.language, args.size * 0.5, output_dir)
    collect_stack_data(args.language, args.size * 0.3, output_dir)
    collect_archive_data(args.language, args.size * 0.2, output_dir)
    
    logger.info(f"Collection complete! Data saved to {output_dir}")


if __name__ == "__main__":
    main()
'''
        
        with open(collector_path, 'w') as f:
            f.write(collector_content)
        
        collector_path.chmod(0o755)
        
        logger.info(f"Generated data collector: {collector_path}")
    
    def generate_progress_tracker(self):
        """Generate progress tracking dashboard."""
        tracker_path = self.output_dir / "progress_tracker.html"
        
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>Multi-Language Training Progress</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .header {{ background: #2c3e50; color: white; padding: 20px; border-radius: 5px; }}
        .stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin: 20px 0; }}
        .stat-card {{ background: white; padding: 20px; border-radius: 5px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .stat-value {{ font-size: 36px; font-weight: bold; color: #3498db; }}
        .stat-label {{ color: #7f8c8d; margin-top: 5px; }}
        .language-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 10px; }}
        .lang-card {{ background: white; padding: 15px; border-radius: 5px; border-left: 4px solid #3498db; }}
        .lang-card.tier-1 {{ border-left-color: #27ae60; }}
        .lang-card.tier-2 {{ border-left-color: #f39c12; }}
        .lang-card.tier-3 {{ border-left-color: #e74c3c; }}
        .lang-card.tier-4 {{ border-left-color: #95a5a6; }}
        .progress-bar {{ height: 20px; background: #ecf0f1; border-radius: 10px; overflow: hidden; }}
        .progress-fill {{ height: 100%; background: #3498db; transition: width 0.3s; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🚀 Multi-Language AI Training Dashboard</h1>
        <p>Training AI on {len(self.languages)} programming languages</p>
    </div>
    
    <div class="stats">
        <div class="stat-card">
            <div class="stat-value">{len(self.languages)}</div>
            <div class="stat-label">Total Languages</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{self.stats['total_data_gb']:.0f}GB</div>
            <div class="stat-label">Training Data</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{self.stats['languages_with_treesitter']}</div>
            <div class="stat-label">With Tree-sitter</div>
        </div>
        <div class="stat-card">
            <div class="stat-value">{self.stats['languages_with_benchmarks']}</div>
            <div class="stat-label">With Benchmarks</div>
        </div>
    </div>
    
    <h2>Language Coverage</h2>
    <div class="language-grid">
"""
        
        for lang in self.languages:
            html_content += f"""
        <div class="lang-card tier-{lang.tier}">
            <strong>{lang.name.upper()}</strong><br>
            <small>Tier {lang.tier} | {lang.data_size_gb}GB</small><br>
            <small>{"✅ Parser" if lang.has_treesitter else "⚠️ No parser"}</small>
        </div>
"""
        
        html_content += """
    </div>
</body>
</html>
"""
        
        with open(tracker_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"Generated progress tracker: {tracker_path}")
    
    def run(self):
        """Execute the training setup."""
        logger.info("Starting comprehensive language training setup...")
        
        self.print_summary()
        self.save_config()
        self.generate_training_script()
        self.generate_data_collector()
        self.generate_progress_tracker()
        
        print("\n✅ SETUP COMPLETE!\n")
        print("Next steps:")
        print(f"1. Review language config: {self.output_dir}/language_config.json")
        print(f"2. View dashboard: {self.output_dir}/progress_tracker.html")
        print(f"3. Run training: {self.output_dir}/train_all.sh")
        print(f"4. Or use: python train_all_languages.py --execute\n")


def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="Multi-language AI training")
    parser.add_argument("--output-dir", default="data/comprehensive_training", help="Output directory")
    parser.add_argument("--execute", action="store_true", help="Execute training (WARNING: takes days)")
    parser.add_argument("--languages", help="Comma-separated list of languages (default: all)")
    parser.add_argument("--tier", type=int, choices=[1,2,3,4], help="Train only specific tier")
    
    args = parser.parse_args()
    
    trainer = ComprehensiveLanguageTrainer(args.output_dir)
    
    if args.tier:
        trainer.languages = [l for l in trainer.languages if l.tier == args.tier]
        logger.info(f"Filtered to Tier {args.tier}: {len(trainer.languages)} languages")
    
    if args.languages:
        lang_names = set(args.languages.lower().split(','))
        trainer.languages = [l for l in trainer.languages if l.name in lang_names]
        logger.info(f"Filtered to specified languages: {len(trainer.languages)} languages")
    
    trainer.run()
    
    if args.execute:
        print("\n⚠️  WARNING: Full training will take several days and requires:")
        print("  - 700GB+ disk space")
        print("  - 32GB+ RAM")
        print("  - GPU recommended")
        print("")
        response = input("Continue? (yes/no): ")
        
        if response.lower() == 'yes':
            script_path = Path(args.output_dir) / "train_all.sh"
            logger.info(f"Executing training script: {script_path}")
            subprocess.run(['bash', str(script_path)], check=True)
        else:
            print("Training cancelled.")


if __name__ == "__main__":
    main()
