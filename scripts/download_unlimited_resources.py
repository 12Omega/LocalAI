#!/usr/bin/env python3
"""
Download unlimited training resources from GitHub and public repositories

This script downloads:
1. Best pre-trained models from HuggingFace
2. Massive code datasets (The Stack, CodeSearchNet, etc.)
3. High-quality GitHub repositories
4. Benchmark datasets
"""

import os
import subprocess
import sys
from pathlib import Path
import json
import requests
from tqdm import tqdm

class ResourceDownloader:
    """Download all training resources"""
    
    def __init__(self, base_dir="./unlimited_resources"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)
        
        self.models_dir = self.base_dir / "models"
        self.datasets_dir = self.base_dir / "datasets"
        self.repos_dir = self.base_dir / "repos"
        
        for d in [self.models_dir, self.datasets_dir, self.repos_dir]:
            d.mkdir(exist_ok=True)
    
    def download_models(self):
        """Download best pre-trained code generation models"""
        print("\n" + "="*80)
        print("📦 DOWNLOADING PRE-TRAINED MODELS")
        print("="*80)
        
        models = [
            {
                "name": "deepseek-coder-33b",
                "repo": "deepseek-ai/deepseek-coder-33b-instruct",
                "size": "66GB",
                "pass_at_1": "79%",
                "method": "huggingface"
            },
            {
                "name": "codellama-70b",
                "repo": "codellama/CodeLlama-70b-Instruct-hf",
                "size": "140GB",
                "pass_at_1": "67%",
                "method": "huggingface"
            },
            {
                "name": "starcoder2-15b",
                "repo": "bigcode/starcoder2-15b",
                "size": "30GB",
                "pass_at_1": "55%",
                "method": "huggingface"
            },
            {
                "name": "wizardcoder-33b",
                "repo": "WizardLM/WizardCoder-33B-V1.1",
                "size": "66GB",
                "pass_at_1": "73%",
                "method": "huggingface"
            },
        ]
        
        print(f"\nFound {len(models)} SOTA models to download:\n")
        for i, model in enumerate(models, 1):
            print(f"{i}. {model['name']} - Pass@1: {model['pass_at_1']} ({model['size']})")
        
        print("\n⚠️  Warning: These models are LARGE (60-140GB each)")
        print("Full download requires ~300GB of storage and fast internet")
        
        choice = input("\nDownload options:\n"
                      "1. Download all (300GB)\n"
                      "2. Download best only (DeepSeek-Coder-33B, 66GB)\n"
                      "3. Use Ollama instead (automatic, easier)\n"
                      "4. Skip model download\n"
                      "Enter choice (1-4): ").strip()
        
        if choice == "1":
            models_to_download = models
        elif choice == "2":
            models_to_download = [models[0]]  # DeepSeek only
        elif choice == "3":
            self._download_via_ollama()
            return
        else:
            print("Skipping model download")
            return
        
        for model in models_to_download:
            print(f"\n📥 Downloading {model['name']}...")
            self._download_huggingface_model(model['repo'], model['name'])
    
    def _download_huggingface_model(self, repo, name):
        """Download model from HuggingFace"""
        output_dir = self.models_dir / name
        
        if output_dir.exists():
            print(f"✓ {name} already exists, skipping")
            return
        
        try:
            # Using huggingface-cli (faster and more reliable)
            cmd = [
                "huggingface-cli", "download",
                repo,
                "--local-dir", str(output_dir),
                "--local-dir-use-symlinks", "False"
            ]
            
            print(f"Running: {' '.join(cmd)}")
            subprocess.run(cmd, check=True)
            print(f"✅ Downloaded {name}")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to download {name}")
            print("Install huggingface-cli: pip install huggingface_hub")
        except FileNotFoundError:
            print("❌ huggingface-cli not found")
            print("Install: pip install huggingface_hub")
            print("Alternative: Use Ollama (option 3)")
    
    def _download_via_ollama(self):
        """Download models via Ollama (easiest method)"""
        print("\n🦙 Using Ollama for model management")
        
        models = [
            ("deepseek-coder:33b", "79%"),
            ("codellama:70b", "67%"),
            ("starcoder2:15b", "55%"),
        ]
        
        # Check if Ollama is installed
        try:
            subprocess.run(["ollama", "--version"], capture_output=True, check=True)
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("\n❌ Ollama not installed")
            print("Install from: https://ollama.ai")
            print("Or run: curl https://ollama.ai/install.sh | sh")
            return
        
        print("\nDownloading models with Ollama...")
        for model, pass_rate in models:
            print(f"\n📥 Pulling {model} (Pass@1: {pass_rate})...")
            subprocess.run(["ollama", "pull", model])
        
        print("\n✅ All models downloaded via Ollama!")
        print("\nTo use: ollama run deepseek-coder:33b")
    
    def download_datasets(self):
        """Download massive code datasets"""
        print("\n" + "="*80)
        print("📊 DOWNLOADING TRAINING DATASETS")
        print("="*80)
        
        datasets = [
            {
                "name": "The Stack",
                "size": "3TB (filtered)",
                "files": "50M+",
                "langs": "358",
                "url": "bigcode/the-stack-dedup"
            },
            {
                "name": "CodeSearchNet",
                "size": "20GB",
                "files": "6M functions",
                "langs": "6",
                "url": "code_search_net"
            },
            {
                "name": "APPS",
                "size": "2GB",
                "files": "10K problems",
                "langs": "Python",
                "url": "codeparrot/apps"
            },
            {
                "name": "CodeContests",
                "size": "5GB",
                "files": "13K problems",
                "langs": "C++, Python, Java",
                "url": "deepmind/code_contests"
            },
            {
                "name": "MBPP",
                "size": "10MB",
                "files": "974 problems",
                "langs": "Python",
                "url": "mbpp"
            },
            {
                "name": "HumanEval",
                "size": "1MB",
                "files": "164 problems",
                "langs": "Python",
                "url": "openai_humaneval"
            },
        ]
        
        print(f"\nAvailable datasets ({len(datasets)} total):\n")
        for i, ds in enumerate(datasets, 1):
            print(f"{i}. {ds['name']}: {ds['files']} files, {ds['size']}")
            print(f"   Languages: {ds['langs']}")
        
        print("\n⚠️  Warning: The Stack alone is 3TB!")
        print("Consider starting with smaller datasets")
        
        choice = input("\nDownload options:\n"
                      "1. Essential only (MBPP, HumanEval, APPS) - ~3GB\n"
                      "2. Medium (Add CodeSearchNet) - ~25GB\n"
                      "3. All datasets - ~3TB+\n"
                      "4. Skip dataset download\n"
                      "Enter choice (1-4): ").strip()
        
        if choice == "1":
            to_download = datasets[4:6] + [datasets[2]]  # MBPP, HumanEval, APPS
        elif choice == "2":
            to_download = datasets[1:6]  # Everything except The Stack
        elif choice == "3":
            to_download = datasets
        else:
            print("Skipping dataset download")
            return
        
        for ds in to_download:
            print(f"\n📥 Downloading {ds['name']}...")
            self._download_huggingface_dataset(ds['url'], ds['name'])
    
    def _download_huggingface_dataset(self, dataset_id, name):
        """Download dataset from HuggingFace"""
        output_dir = self.datasets_dir / name.lower().replace(" ", "_")
        
        if output_dir.exists():
            print(f"✓ {name} already exists, skipping")
            return
        
        try:
            from datasets import load_dataset
            print(f"Loading {name}...")
            dataset = load_dataset(dataset_id)
            dataset.save_to_disk(str(output_dir))
            print(f"✅ Downloaded {name}")
        except Exception as e:
            print(f"❌ Failed to download {name}: {e}")
            print("Install: pip install datasets")
    
    def clone_github_repositories(self):
        """Clone high-quality GitHub repositories for training"""
        print("\n" + "="*80)
        print("🐙 CLONING HIGH-QUALITY GITHUB REPOSITORIES")
        print("="*80)
        
        repos = {
            "Python": [
                "django/django",
                "flask/flask",
                "pytorch/pytorch",
                "tensorflow/tensorflow",
                "scikit-learn/scikit-learn",
                "pandas-dev/pandas",
                "numpy/numpy",
                "requests/requests",
            ],
            "JavaScript": [
                "facebook/react",
                "vuejs/vue",
                "nodejs/node",
                "microsoft/TypeScript",
                "angular/angular",
                "expressjs/express",
            ],
            "Rust": [
                "rust-lang/rust",
                "tokio-rs/tokio",
                "actix/actix-web",
                "serde-rs/serde",
            ],
            "Go": [
                "golang/go",
                "kubernetes/kubernetes",
                "docker/docker",
                "prometheus/prometheus",
            ],
            "Java": [
                "spring-projects/spring-boot",
                "apache/kafka",
                "elastic/elasticsearch",
                "google/guava",
            ],
            "C++": [
                "opencv/opencv",
                "protocolbuffers/protobuf",
                "bitcoin/bitcoin",
            ]
        }
        
        total_repos = sum(len(r) for r in repos.values())
        print(f"\nFound {total_repos} high-quality repositories:\n")
        for lang, repo_list in repos.items():
            print(f"{lang}: {len(repo_list)} repos")
        
        choice = input("\nClone options:\n"
                      "1. Clone all (may take hours, ~50GB)\n"
                      "2. Clone one language only\n"
                      "3. Skip repository cloning\n"
                      "Enter choice (1-3): ").strip()
        
        if choice == "3":
            print("Skipping repository cloning")
            return
        elif choice == "2":
            print("\nAvailable languages:")
            for i, lang in enumerate(repos.keys(), 1):
                print(f"{i}. {lang}")
            lang_choice = input("Select language (1-6): ").strip()
            try:
                selected_lang = list(repos.keys())[int(lang_choice) - 1]
                repos = {selected_lang: repos[selected_lang]}
            except:
                print("Invalid choice, skipping")
                return
        
        for lang, repo_list in repos.items():
            print(f"\n📥 Cloning {lang} repositories...")
            for repo in repo_list:
                self._clone_repo(repo, lang)
    
    def _clone_repo(self, repo, lang):
        """Clone a single repository"""
        repo_name = repo.replace("/", "_")
        output_dir = self.repos_dir / lang / repo_name
        
        if output_dir.exists():
            print(f"  ✓ {repo} already exists")
            return
        
        output_dir.parent.mkdir(parents=True, exist_ok=True)
        
        try:
            print(f"  📥 Cloning {repo}...")
            subprocess.run([
                "git", "clone",
                "--depth", "1",  # Shallow clone for speed
                f"https://github.com/{repo}",
                str(output_dir)
            ], check=True, capture_output=True)
            print(f"  ✅ Cloned {repo}")
        except subprocess.CalledProcessError as e:
            print(f"  ❌ Failed to clone {repo}: {e}")
    
    def create_summary(self):
        """Create summary of downloaded resources"""
        print("\n" + "="*80)
        print("📋 CREATING RESOURCE SUMMARY")
        print("="*80)
        
        summary = {
            "models": [],
            "datasets": [],
            "repositories": [],
            "total_size_gb": 0
        }
        
        # Count models
        if self.models_dir.exists():
            models = list(self.models_dir.iterdir())
            summary["models"] = [m.name for m in models if m.is_dir()]
        
        # Count datasets
        if self.datasets_dir.exists():
            datasets = list(self.datasets_dir.iterdir())
            summary["datasets"] = [d.name for d in datasets if d.is_dir()]
        
        # Count repositories
        if self.repos_dir.exists():
            repos = list(self.repos_dir.rglob("*/.git"))
            summary["repositories"] = [str(r.parent.relative_to(self.repos_dir)) for r in repos]
        
        # Calculate total size
        total_size = sum(
            f.stat().st_size 
            for f in self.base_dir.rglob("*") 
            if f.is_file()
        )
        summary["total_size_gb"] = round(total_size / (1024**3), 2)
        
        # Save summary
        summary_file = self.base_dir / "resource_summary.json"
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        # Print summary
        print(f"\n📊 Resource Summary:")
        print(f"  Models: {len(summary['models'])}")
        print(f"  Datasets: {len(summary['datasets'])}")
        print(f"  Repositories: {len(summary['repositories'])}")
        print(f"  Total Size: {summary['total_size_gb']} GB")
        print(f"\n✅ Summary saved to: {summary_file}")
        
        return summary


def main():
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                                                                              ║
║          🚀 UNLIMITED RESOURCES DOWNLOADER 🚀                                ║
║                                                                              ║
║  This script downloads state-of-the-art models, massive datasets,           ║
║  and high-quality code repositories for training the best possible          ║
║  code generation AI.                                                        ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
    """)
    
    downloader = ResourceDownloader()
    
    # Download models
    downloader.download_models()
    
    # Download datasets
    downloader.download_datasets()
    
    # Clone repositories
    downloader.clone_github_repositories()
    
    # Create summary
    summary = downloader.create_summary()
    
    print("\n" + "="*80)
    print("🎉 DOWNLOAD COMPLETE!")
    print("="*80)
    print(f"\nAll resources downloaded to: {downloader.base_dir}")
    print("\nNext steps:")
    print("1. Process the data: python scripts/process_unlimited_data.py")
    print("2. Train the model: python scripts/train_unlimited.py")
    print("3. Or use Ollama immediately: ollama run deepseek-coder:33b")


if __name__ == "__main__":
    main()
