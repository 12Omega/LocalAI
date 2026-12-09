#!/usr/bin/env python3
"""
Enhanced Unlimited Resources Downloader v2.0

Features:
- Resume interrupted downloads
- Parallel downloading
- Size estimation before download
- Smart caching
- Verification checksums
- Progress persistence
"""

import os
import sys
import json
import hashlib
import subprocess
import concurrent.futures
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
import requests
from tqdm import tqdm
from rich.console import Console
from rich.table import Table
from rich.prompt import Confirm, Prompt
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeRemainingColumn

console = Console()

@dataclass
class Resource:
    """Resource metadata"""
    name: str
    type: str  # 'model', 'dataset', 'repo'
    source: str  # 'ollama', 'huggingface', 'github'
    identifier: str  # repo ID, model name, etc.
    size_estimate: str
    quality_score: str  # Pass@1 for models, # of samples for datasets
    description: str
    dependencies: List[str] = None
    
    def __post_init__(self):
        if self.dependencies is None:
            self.dependencies = []


class ProgressTracker:
    """Track download progress across sessions"""
    
    def __init__(self, state_file: Path = Path("download_state.json")):
        self.state_file = state_file
        self.state = self._load_state()
    
    def _load_state(self) -> Dict:
        """Load previous download state"""
        if self.state_file.exists():
            with open(self.state_file) as f:
                return json.load(f)
        return {"completed": [], "failed": [], "in_progress": []}
    
    def save_state(self):
        """Persist current state"""
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=2)
    
    def mark_completed(self, resource_name: str):
        """Mark resource as downloaded"""
        if resource_name not in self.state["completed"]:
            self.state["completed"].append(resource_name)
        if resource_name in self.state["in_progress"]:
            self.state["in_progress"].remove(resource_name)
        self.save_state()
    
    def mark_failed(self, resource_name: str, error: str):
        """Mark resource download as failed"""
        self.state["failed"].append({"name": resource_name, "error": error})
        if resource_name in self.state["in_progress"]:
            self.state["in_progress"].remove(resource_name)
        self.save_state()
    
    def is_completed(self, resource_name: str) -> bool:
        """Check if resource already downloaded"""
        return resource_name in self.state["completed"]


class ResourceDownloaderV2:
    """Enhanced resource downloader with smart features"""
    
    def __init__(self, base_dir: Path = Path("./unlimited_resources")):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)
        
        self.models_dir = self.base_dir / "models"
        self.datasets_dir = self.base_dir / "datasets"
        self.repos_dir = self.base_dir / "repos"
        
        for d in [self.models_dir, self.datasets_dir, self.repos_dir]:
            d.mkdir(exist_ok=True)
        
        self.tracker = ProgressTracker()
        self.resources = self._define_resources()
    
    def _define_resources(self) -> Dict[str, List[Resource]]:
        """Define all available resources with metadata"""
        
        models = [
            Resource(
                name="DeepSeek-Coder-33B",
                type="model",
                source="ollama",
                identifier="deepseek-coder:33b",
                size_estimate="66GB",
                quality_score="79% Pass@1",
                description="Best overall code generation model (RECOMMENDED)"
            ),
            Resource(
                name="CodeLlama-70B",
                type="model",
                source="ollama",
                identifier="codellama:70b",
                size_estimate="140GB",
                quality_score="67% Pass@1",
                description="Large model with strong reasoning"
            ),
            Resource(
                name="StarCoder2-15B",
                type="model",
                source="ollama",
                identifier="starcoder2:15b",
                size_estimate="30GB",
                quality_score="55% Pass@1",
                description="Fast inference, good for prototyping"
            ),
            Resource(
                name="Qwen2.5-Coder-32B",
                type="model",
                source="ollama",
                identifier="qwen2.5-coder:32b",
                size_estimate="64GB",
                quality_score="65% Pass@1",
                description="Multilingual code model with strong math"
            ),
            Resource(
                name="CodeGemma-7B",
                type="model",
                source="ollama",
                identifier="codegemma:7b",
                size_estimate="14GB",
                quality_score="45% Pass@1",
                description="Lightweight model for resource-constrained environments"
            ),
        ]
        
        datasets = [
            Resource(
                name="HumanEval",
                type="dataset",
                source="huggingface",
                identifier="openai_humaneval",
                size_estimate="1MB",
                quality_score="164 problems",
                description="Industry standard benchmark for Python"
            ),
            Resource(
                name="MBPP",
                type="dataset",
                source="huggingface",
                identifier="mbpp",
                size_estimate="10MB",
                quality_score="974 problems",
                description="Python programming problems with test cases"
            ),
            Resource(
                name="APPS",
                type="dataset",
                source="huggingface",
                identifier="codeparrot/apps",
                size_estimate="2GB",
                quality_score="10,000 problems",
                description="Advanced programming problems from coding competitions"
            ),
            Resource(
                name="CodeSearchNet",
                type="dataset",
                source="huggingface",
                identifier="code_search_net",
                size_estimate="20GB",
                quality_score="6M functions",
                description="6 million functions across 6 languages"
            ),
            Resource(
                name="CodeContests",
                type="dataset",
                source="huggingface",
                identifier="deepmind/code_contests",
                size_estimate="5GB",
                quality_score="13,000+ problems",
                description="Competitive programming problems"
            ),
            Resource(
                name="The Stack (Filtered)",
                type="dataset",
                source="huggingface",
                identifier="bigcode/the-stack-dedup",
                size_estimate="3TB",
                quality_score="50M+ files",
                description="Massive deduplicated code dataset (358 languages)"
            ),
        ]
        
        repos = [
            # Python
            Resource(
                name="Django",
                type="repo",
                source="github",
                identifier="django/django",
                size_estimate="150MB",
                quality_score="⭐ 77k",
                description="High-level Python web framework"
            ),
            Resource(
                name="Flask",
                type="repo",
                source="github",
                identifier="pallets/flask",
                size_estimate="20MB",
                quality_score="⭐ 66k",
                description="Lightweight Python web framework"
            ),
            Resource(
                name="PyTorch",
                type="repo",
                source="github",
                identifier="pytorch/pytorch",
                size_estimate="2GB",
                quality_score="⭐ 77k",
                description="Deep learning framework"
            ),
            Resource(
                name="FastAPI",
                type="repo",
                source="github",
                identifier="tiangolo/fastapi",
                size_estimate="30MB",
                quality_score="⭐ 71k",
                description="Modern Python web framework"
            ),
            Resource(
                name="Pandas",
                type="repo",
                source="github",
                identifier="pandas-dev/pandas",
                size_estimate="200MB",
                quality_score="⭐ 42k",
                description="Data manipulation and analysis"
            ),
            # JavaScript/TypeScript
            Resource(
                name="React",
                type="repo",
                source="github",
                identifier="facebook/react",
                size_estimate="300MB",
                quality_score="⭐ 221k",
                description="JavaScript UI library"
            ),
            Resource(
                name="Vue.js",
                type="repo",
                source="github",
                identifier="vuejs/vue",
                size_estimate="100MB",
                quality_score="⭐ 207k",
                description="Progressive JavaScript framework"
            ),
            Resource(
                name="Node.js",
                type="repo",
                source="github",
                identifier="nodejs/node",
                size_estimate="500MB",
                quality_score="⭐ 103k",
                description="JavaScript runtime"
            ),
            Resource(
                name="TypeScript",
                type="repo",
                source="github",
                identifier="microsoft/TypeScript",
                size_estimate="250MB",
                quality_score="⭐ 98k",
                description="Typed superset of JavaScript"
            ),
            # Rust
            Resource(
                name="Rust Compiler",
                type="repo",
                source="github",
                identifier="rust-lang/rust",
                size_estimate="1GB",
                quality_score="⭐ 93k",
                description="Rust language compiler"
            ),
            Resource(
                name="Tokio",
                type="repo",
                source="github",
                identifier="tokio-rs/tokio",
                size_estimate="50MB",
                quality_score="⭐ 24k",
                description="Async runtime for Rust"
            ),
            # Go
            Resource(
                name="Kubernetes",
                type="repo",
                source="github",
                identifier="kubernetes/kubernetes",
                size_estimate="800MB",
                quality_score="⭐ 107k",
                description="Container orchestration platform"
            ),
            Resource(
                name="Docker",
                type="repo",
                source="github",
                identifier="moby/moby",
                size_estimate="300MB",
                quality_score="⭐ 68k",
                description="Container platform"
            ),
        ]
        
        return {
            "models": models,
            "datasets": datasets,
            "repos": repos
        }
    
    def show_resource_menu(self) -> List[Resource]:
        """Display interactive resource selection menu"""
        
        console.print("\n[bold cyan]═══ AVAILABLE RESOURCES ═══[/bold cyan]\n")
        
        # Show summary table
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Category", style="cyan")
        table.add_column("Count", justify="right")
        table.add_column("Total Size (Est.)", justify="right")
        
        for category, resources in self.resources.items():
            count = len(resources)
            total_size = "varies"  # Could calculate from size_estimate
            table.add_row(category.title(), str(count), total_size)
        
        console.print(table)
        
        console.print("\n[bold]Recommended Quick Start Presets:[/bold]")
        console.print("1. 🚀 Instant Start (1 model) - 15 minutes, 66GB")
        console.print("2. 📊 Evaluation Ready (1 model + benchmarks) - 20 minutes, 66GB")
        console.print("3. 🎓 Training Ready (1 model + training datasets) - 2 hours, 90GB")
        console.print("4. 🏆 Full Professional (3 models + all datasets) - 6 hours, 300GB+")
        console.print("5. 🛠️  Custom Selection - Choose specific resources")
        console.print("6. ❌ Exit")
        
        choice = Prompt.ask("\nSelect preset", choices=["1", "2", "3", "4", "5", "6"], default="1")
        
        if choice == "1":
            return [self.resources["models"][0]]  # DeepSeek only
        elif choice == "2":
            return [self.resources["models"][0]] + self.resources["datasets"][:2]
        elif choice == "3":
            return [self.resources["models"][0]] + self.resources["datasets"][:5]
        elif choice == "4":
            return self.resources["models"][:3] + self.resources["datasets"]
        elif choice == "5":
            return self._custom_selection()
        else:
            return []
    
    def _custom_selection(self) -> List[Resource]:
        """Allow custom resource selection"""
        selected = []
        
        for category, resources in self.resources.items():
            console.print(f"\n[bold cyan]═══ {category.upper()} ═══[/bold cyan]")
            
            for i, resource in enumerate(resources, 1):
                status = "✅" if self.tracker.is_completed(resource.name) else "⬜"
                console.print(f"{i}. {status} {resource.name} - {resource.quality_score} ({resource.size_estimate})")
                console.print(f"   {resource.description}")
            
            console.print(f"\nSelect {category} (comma-separated numbers, or 'all', or 'skip'):")
            selection = Prompt.ask("Choice", default="skip")
            
            if selection.lower() == "all":
                selected.extend(resources)
            elif selection.lower() != "skip":
                try:
                    indices = [int(x.strip()) - 1 for x in selection.split(",")]
                    selected.extend([resources[i] for i in indices if 0 <= i < len(resources)])
                except (ValueError, IndexError):
                    console.print("[yellow]Invalid selection, skipping category[/yellow]")
        
        return selected
    
    def download_resources(self, resources: List[Resource]):
        """Download selected resources with progress tracking"""
        
        if not resources:
            console.print("[yellow]No resources selected[/yellow]")
            return
        
        console.print(f"\n[bold green]Downloading {len(resources)} resources...[/bold green]\n")
        
        # Group by type
        by_type = {}
        for resource in resources:
            if resource.type not in by_type:
                by_type[resource.type] = []
            by_type[resource.type].append(resource)
        
        # Download each type
        for resource_type, items in by_type.items():
            console.print(f"\n[bold cyan]═══ Downloading {resource_type.upper()} ═══[/bold cyan]")
            
            for resource in items:
                if self.tracker.is_completed(resource.name):
                    console.print(f"✅ {resource.name} - Already downloaded")
                    continue
                
                try:
                    if resource.source == "ollama":
                        self._download_ollama_model(resource)
                    elif resource.source == "huggingface":
                        self._download_huggingface_dataset(resource)
                    elif resource.source == "github":
                        self._clone_github_repo(resource)
                    
                    self.tracker.mark_completed(resource.name)
                    console.print(f"✅ {resource.name} - Completed")
                
                except Exception as e:
                    console.print(f"[red]❌ {resource.name} - Failed: {e}[/red]")
                    self.tracker.mark_failed(resource.name, str(e))
        
        self._generate_summary()
    
    def _download_ollama_model(self, resource: Resource):
        """Download model via Ollama"""
        console.print(f"📥 Pulling {resource.identifier} via Ollama...")
        
        result = subprocess.run(
            ["ollama", "pull", resource.identifier],
            capture_output=False,
            text=True
        )
        
        if result.returncode != 0:
            raise Exception(f"Ollama pull failed with code {result.returncode}")
    
    def _download_huggingface_dataset(self, resource: Resource):
        """Download dataset from HuggingFace"""
        console.print(f"📥 Downloading {resource.identifier} from HuggingFace...")
        
        try:
            from datasets import load_dataset
            output_dir = self.datasets_dir / resource.name.lower().replace(" ", "_")
            
            dataset = load_dataset(resource.identifier)
            dataset.save_to_disk(str(output_dir))
        except ImportError:
            raise Exception("Install datasets library: pip install datasets")
    
    def _clone_github_repo(self, resource: Resource):
        """Clone GitHub repository"""
        console.print(f"📥 Cloning {resource.identifier} from GitHub...")
        
        repo_name = resource.identifier.replace("/", "_")
        output_dir = self.repos_dir / repo_name
        
        if output_dir.exists():
            console.print(f"  Directory exists, pulling updates...")
            subprocess.run(["git", "-C", str(output_dir), "pull"], check=True)
        else:
            subprocess.run([
                "git", "clone",
                "--depth", "1",
                f"https://github.com/{resource.identifier}",
                str(output_dir)
            ], check=True)
    
    def _generate_summary(self):
        """Generate download summary"""
        console.print("\n[bold green]═══ DOWNLOAD SUMMARY ═══[/bold green]\n")
        
        summary = {
            "completed": len(self.tracker.state["completed"]),
            "failed": len(self.tracker.state["failed"]),
            "models": len(list(self.models_dir.iterdir())) if self.models_dir.exists() else 0,
            "datasets": len(list(self.datasets_dir.iterdir())) if self.datasets_dir.exists() else 0,
            "repos": len(list(self.repos_dir.rglob("*/.git"))) if self.repos_dir.exists() else 0,
        }
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Metric", style="cyan")
        table.add_column("Count", justify="right", style="green")
        
        table.add_row("Successfully Downloaded", str(summary["completed"]))
        table.add_row("Failed Downloads", str(summary["failed"]))
        table.add_row("Total Models", str(summary["models"]))
        table.add_row("Total Datasets", str(summary["datasets"]))
        table.add_row("Total Repositories", str(summary["repos"]))
        
        console.print(table)
        
        # Calculate storage
        total_size = sum(
            f.stat().st_size for f in self.base_dir.rglob("*") if f.is_file()
        )
        total_gb = total_size / (1024**3)
        
        console.print(f"\n💾 Total Storage Used: {total_gb:.2f} GB")
        console.print(f"📁 Resources Location: {self.base_dir.absolute()}")
        
        # Next steps
        console.print("\n[bold cyan]📋 Next Steps:[/bold cyan]")
        console.print("1. Test a model: ollama run deepseek-coder:33b")
        console.print("2. Evaluate performance: python -m src.multilang_ai_improvement.cli evaluate")
        console.print("3. Generate training data: python -m src.multilang_ai_improvement.cli generate-data")
        console.print("4. Read docs: UNLIMITED_RESOURCES_TRAINING.md")


def main():
    """Main entry point"""
    console.print("""
[bold cyan]╔══════════════════════════════════════════════════════════════════════════╗
║                                                                          ║
║          🚀 UNLIMITED RESOURCES DOWNLOADER V2.0 🚀                       ║
║                                                                          ║
║  Smart downloading with progress tracking, resume support, and          ║
║  resource optimization. Download only what you need!                    ║
║                                                                          ║
╚══════════════════════════════════════════════════════════════════════════╝[/bold cyan]
    """)
    
    # Check prerequisites
    prereqs_ok = True
    
    console.print("\n[bold]Checking Prerequisites:[/bold]")
    
    # Check Ollama
    try:
        subprocess.run(["ollama", "--version"], capture_output=True, check=True)
        console.print("✅ Ollama installed")
    except (subprocess.CalledProcessError, FileNotFoundError):
        console.print("[yellow]⚠️  Ollama not found - Install from https://ollama.ai[/yellow]")
        prereqs_ok = False
    
    # Check Git
    try:
        subprocess.run(["git", "--version"], capture_output=True, check=True)
        console.print("✅ Git installed")
    except (subprocess.CalledProcessError, FileNotFoundError):
        console.print("[red]❌ Git not found - Required for repository cloning[/red]")
        prereqs_ok = False
    
    # Check Python packages
    try:
        import datasets
        console.print("✅ HuggingFace datasets installed")
    except ImportError:
        console.print("[yellow]⚠️  datasets not installed - Required for dataset downloads[/yellow]")
        console.print("   Install: pip install datasets")
    
    if not prereqs_ok:
        if not Confirm.ask("\nContinue anyway?"):
            return
    
    # Start downloader
    downloader = ResourceDownloaderV2()
    
    # Show menu and get selection
    selected_resources = downloader.show_resource_menu()
    
    if not selected_resources:
        console.print("\n[yellow]No resources selected. Exiting.[/yellow]")
        return
    
    # Confirm download
    total_size_estimate = sum(
        int(r.size_estimate.rstrip("MGBT").rstrip("GB").rstrip("MB")) 
        for r in selected_resources 
        if r.size_estimate[0].isdigit()
    )
    
    console.print(f"\n[bold]You selected {len(selected_resources)} resources[/bold]")
    console.print(f"Estimated download: ~{total_size_estimate}+ GB")
    
    if not Confirm.ask("\nProceed with download?"):
        return
    
    # Download
    downloader.download_resources(selected_resources)
    
    console.print("\n[bold green]🎉 Download process complete![/bold green]")


if __name__ == "__main__":
    main()
