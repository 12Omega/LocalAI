"""
Command Line Interface for Multi-Language AI Improvement System

Usage:
    python -m src.multilang_ai_improvement.cli evaluate --model codellama:13b
    python -m src.multilang_ai_improvement.cli generate-data --language python --samples 10000
    python -m src.multilang_ai_improvement.cli fine-tune --base-model codellama-13b
    python -m src.multilang_ai_improvement.cli compare --models model1,model2,model3
"""

import argparse
import sys
from pathlib import Path
import json

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.multilang_ai_improvement.evaluator import ModelEvaluator
from src.multilang_ai_improvement.training_generator import TrainingDataGenerator, TrainingPattern, DifficultyLevel
from src.multilang_ai_improvement.fine_tuner import FineTuner, FineTuningConfig, create_training_script
from src.multilang_ai_improvement.language_support import get_registry
from src.multilang_ai_improvement.benchmarks import BenchmarkRunner, BenchmarkType


class CLI:
    """Main CLI class"""
    
    def __init__(self):
        self.registry = get_registry()
        self.parser = self._create_parser()
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """Create the argument parser"""
        parser = argparse.ArgumentParser(
            description="Multi-Language AI Code Improvement System",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  # Evaluate a model
  %(prog)s evaluate --model codellama:13b --languages python,javascript,rust
  
  # Generate training data
  %(prog)s generate-data --language python --patterns algorithms,data_structures --samples 10000
  
  # Fine-tune a model
  %(prog)s fine-tune --base-model codellama-13b --training-data ./data/python_10k.jsonl
  
  # Compare multiple models
  %(prog)s compare --models "codellama:13b,deepseek-coder:33b" --languages python,rust
  
  # List supported languages
  %(prog)s list-languages --tier 1
            """
        )
        
        subparsers = parser.add_subparsers(dest='command', help='Command to run')
        
        # Evaluate command
        eval_parser = subparsers.add_parser('evaluate', help='Evaluate a model')
        eval_parser.add_argument('--model', required=True, help='Model name or endpoint')
        eval_parser.add_argument('--languages', help='Comma-separated list of languages (default: all tier 1)')
        eval_parser.add_argument('--max-problems', type=int, default=50, help='Max problems per language')
        eval_parser.add_argument('--output', default='./evaluation_results', help='Output directory')
        
        # Generate data command
        gen_parser = subparsers.add_parser('generate-data', help='Generate training data')
        gen_parser.add_argument('--language', required=True, help='Programming language')
        gen_parser.add_argument('--patterns', required=True, help='Comma-separated patterns (algorithms,data_structures,etc.)')
        gen_parser.add_argument('--difficulties', default='beginner,intermediate,advanced', help='Difficulty levels')
        gen_parser.add_argument('--samples', type=int, default=1000, help='Samples per pattern')
        gen_parser.add_argument('--output', required=True, help='Output file path')
        
        # Fine-tune command
        tune_parser = subparsers.add_parser('fine-tune', help='Fine-tune a model')
        tune_parser.add_argument('--base-model', required=True, help='Base model path/name')
        tune_parser.add_argument('--training-data', required=True, help='Training data path')
        tune_parser.add_argument('--output-model', required=True, help='Output model path')
        tune_parser.add_argument('--method', choices=['lora', 'full'], default='lora', help='Fine-tuning method')
        tune_parser.add_argument('--batch-size', type=int, default=4, help='Batch size')
        tune_parser.add_argument('--epochs', type=int, default=3, help='Number of epochs')
        tune_parser.add_argument('--learning-rate', type=float, default=2e-5, help='Learning rate')
        tune_parser.add_argument('--create-script', action='store_true', help='Create training script instead of training')
        
        # Compare command
        compare_parser = subparsers.add_parser('compare', help='Compare multiple models')
        compare_parser.add_argument('--models', required=True, help='Comma-separated model names')
        compare_parser.add_argument('--languages', required=True, help='Comma-separated languages')
        compare_parser.add_argument('--max-problems', type=int, default=20, help='Max problems per language')
        compare_parser.add_argument('--output', default='./comparison_results', help='Output directory')
        
        # List languages command
        list_parser = subparsers.add_parser('list-languages', help='List supported languages')
        list_parser.add_argument('--tier', type=int, choices=[1, 2, 3], help='Filter by tier')
        list_parser.add_argument('--details', action='store_true', help='Show detailed information')
        
        # Benchmark command
        bench_parser = subparsers.add_parser('benchmark', help='Run specific benchmark')
        bench_parser.add_argument('--model', required=True, help='Model to benchmark')
        bench_parser.add_argument('--benchmark', required=True, choices=['humaneval', 'mbpp', 'multipl-e'], help='Benchmark type')
        bench_parser.add_argument('--language', required=True, help='Programming language')
        bench_parser.add_argument('--max-problems', type=int, help='Max problems to evaluate')
        bench_parser.add_argument('--output', help='Output file path')
        
        return parser
    
    def run(self):
        """Run the CLI"""
        args = self.parser.parse_args()
        
        if not args.command:
            self.parser.print_help()
            return
        
        # Route to appropriate command handler
        handler = getattr(self, f'_handle_{args.command.replace("-", "_")}', None)
        if handler:
            handler(args)
        else:
            print(f"Unknown command: {args.command}")
            self.parser.print_help()
    
    def _handle_evaluate(self, args):
        """Handle evaluate command"""
        print("="*80)
        print("MULTI-LANGUAGE AI MODEL EVALUATION")
        print("="*80)
        print(f"\nModel: {args.model}")
        
        # Mock model interface for demonstration
        # In production, this would connect to actual LLM
        from types import SimpleNamespace
        model_interface = SimpleNamespace(
            model_name=args.model,
            generate=lambda prompt: "def solution(): pass"
        )
        
        evaluator = ModelEvaluator(
            model_interface=model_interface,
            output_dir=args.output
        )
        
        if args.languages:
            languages = [l.strip() for l in args.languages.split(',')]
            print(f"Languages: {', '.join(languages)}")
            
            report = evaluator.ModelEvaluationReport(
                model_name=args.model,
                overall_pass_at_1=0.0,
                overall_syntax_accuracy=0.0,
                overall_idiom_score=0.0
            )
            
            for language in languages:
                print(f"\nEvaluating {language}...")
                lang_eval = evaluator.evaluate_language(language, args.max_problems)
                if lang_eval:
                    report.language_results[language] = lang_eval
            
            # Calculate overall
            if report.language_results:
                n = len(report.language_results)
                report.overall_pass_at_1 = sum(r.pass_at_1 for r in report.language_results.values()) / n
                report.overall_syntax_accuracy = sum(r.syntax_accuracy for r in report.language_results.values()) / n
                report.overall_idiom_score = sum(r.idiom_score for r in report.language_results.values()) / n
            
            # Save and display
            output_file = f"{args.output}/eval_{args.model.replace(':', '_')}.json"
            report.to_json(output_file)
            
            print("\n" + "="*80)
            print("EVALUATION RESULTS")
            print("="*80)
            print(f"Overall Pass@1: {report.overall_pass_at_1:.1%}")
            print(f"Overall Syntax Accuracy: {report.overall_syntax_accuracy:.1%}")
            print(f"Overall Idiom Score: {report.overall_idiom_score:.3f}")
            print(f"\nDetailed results saved to: {output_file}")
            
            # Generate recommendations
            recommendations = evaluator.generate_improvement_recommendations(report)
            if recommendations:
                print("\n" + "="*80)
                print("IMPROVEMENT RECOMMENDATIONS")
                print("="*80)
                for rec in recommendations:
                    print(f"\n{rec}")
        
        else:
            print(f"Languages: All Tier 1 languages")
            report = evaluator.evaluate_all_languages(
                tier1_only=True,
                max_problems_per_lang=args.max_problems
            )
            
            print(f"\nEvaluation complete!")
            print(f"Results saved to: {args.output}")
    
    def _handle_generate_data(self, args):
        """Handle generate-data command"""
        print("="*80)
        print("TRAINING DATA GENERATION")
        print("="*80)
        print(f"\nLanguage: {args.language}")
        print(f"Patterns: {args.patterns}")
        print(f"Difficulties: {args.difficulties}")
        print(f"Samples per pattern: {args.samples}")
        
        generator = TrainingDataGenerator()
        
        patterns = [p.strip() for p in args.patterns.split(',')]
        difficulties = [d.strip() for d in args.difficulties.split(',')]
        
        examples = generator.generate(
            language=args.language,
            patterns=patterns,
            difficulty_levels=difficulties,
            samples_per_pattern=args.samples
        )
        
        print(f"\nGenerated {len(examples)} training examples")
        
        # Save examples
        generator.save(examples, args.output, format='jsonl')
        
        print(f"Saved to: {args.output}")
        
        # Generate bug repair pairs
        print("\nGenerating bug repair pairs...")
        bug_pairs = generator.generate_bug_repair_pairs(examples, bugs_per_example=2)
        print(f"Generated {len(bug_pairs)} bug repair pairs")
        
        # Save bug pairs separately
        bug_output = args.output.replace('.jsonl', '_bug_pairs.jsonl')
        with open(bug_output, 'w') as f:
            for buggy, fixed, bug_type in bug_pairs:
                f.write(json.dumps({
                    'buggy': buggy,
                    'fixed': fixed,
                    'bug_type': bug_type
                }) + '\n')
        
        print(f"Bug pairs saved to: {bug_output}")
    
    def _handle_fine_tune(self, args):
        """Handle fine-tune command"""
        print("="*80)
        print("MODEL FINE-TUNING")
        print("="*80)
        
        config = FineTuningConfig(
            base_model_path=args.base_model,
            training_data_path=args.training_data,
            output_model_path=args.output_model,
            method=args.method,
            batch_size=args.batch_size,
            epochs=args.epochs,
            learning_rate=args.learning_rate
        )
        
        if args.create_script:
            # Create training script
            script_path = f"train_{args.output_model.replace('/', '_')}.py"
            create_training_script(config, script_path)
            print(f"\nTraining script created: {script_path}")
            print(f"To run: python {script_path}")
        else:
            # Run fine-tuning
            tuner = FineTuner(config)
            metrics = tuner.train(
                base_model=args.base_model,
                training_data=args.training_data,
                output_model=args.output_model,
            )
            
            print("\n" + "="*80)
            print("FINE-TUNING COMPLETE")
            print("="*80)
            print(f"Final metrics: {json.dumps(metrics, indent=2)}")
            print(f"Model saved to: {args.output_model}")
    
    def _handle_compare(self, args):
        """Handle compare command"""
        print("="*80)
        print("MODEL COMPARISON")
        print("="*80)
        
        models = [m.strip() for m in args.models.split(',')]
        languages = [l.strip() for l in args.languages.split(',')]
        
        print(f"\nModels: {', '.join(models)}")
        print(f"Languages: {', '.join(languages)}")
        print(f"Max problems per language: {args.max_problems}")
        
        # Create mock model interfaces
        from types import SimpleNamespace
        model_interfaces = [
            SimpleNamespace(
                model_name=model,
                generate=lambda prompt: "def solution(): pass"
            )
            for model in models
        ]
        
        # Use first model's evaluator to compare all
        evaluator = ModelEvaluator(
            model_interface=model_interfaces[0],
            output_dir=args.output
        )
        
        results = evaluator.compare_models(
            model_interfaces=model_interfaces,
            languages=languages,
            max_problems_per_lang=args.max_problems
        )
        
        print(f"\nComparison complete!")
        print(f"Results saved to: {args.output}/model_comparison.json")
    
    def _handle_list_languages(self, args):
        """Handle list-languages command"""
        print("="*80)
        print("SUPPORTED PROGRAMMING LANGUAGES")
        print("="*80)
        
        if args.tier:
            from src.multilang_ai_improvement.language_support import LanguageTier
            tier_map = {1: LanguageTier.TIER1, 2: LanguageTier.TIER2, 3: LanguageTier.TIER3}
            languages = self.registry.list_languages(tier_map[args.tier])
            print(f"\nTier {args.tier} Languages ({len(languages)}):")
        else:
            languages = self.registry.list_languages()
            print(f"\nAll Supported Languages ({len(languages)}):")
        
        if args.details:
            for lang in sorted(languages):
                info = self.registry.get(lang)
                if info:
                    print(f"\n{lang}:")
                    print(f"  Extensions: {', '.join(info.extensions)}")
                    print(f"  Tier: {info.tier.value}")
                    print(f"  Has Parser: {info.has_parser}")
                    print(f"  Has Linter: {info.has_linter}")
                    if info.typical_frameworks:
                        print(f"  Frameworks: {', '.join(info.typical_frameworks)}")
        else:
            # Print in columns
            cols = 4
            for i in range(0, len(languages), cols):
                row = languages[i:i+cols]
                print("  " + "  ".join(f"{lang:<20}" for lang in row))
    
    def _handle_benchmark(self, args):
        """Handle benchmark command"""
        print("="*80)
        print(f"RUNNING {args.benchmark.upper()} BENCHMARK")
        print("="*80)
        
        benchmark_map = {
            'humaneval': BenchmarkType.HUMANEVAL,
            'mbpp': BenchmarkType.MBPP,
            'multipl-e': BenchmarkType.MULTIPLE,
        }
        
        # Mock model interface
        from types import SimpleNamespace
        model_interface = SimpleNamespace(
            model_name=args.model,
            generate=lambda prompt: "def solution(): pass"
        )
        
        runner = BenchmarkRunner(model_interface)
        
        results = runner.run_benchmark(
            benchmark_type=benchmark_map[args.benchmark],
            language=args.language,
            max_problems=args.max_problems
        )
        
        print(f"\nResults:")
        print(f"  Pass@1: {results.pass_at_1:.1%}")
        print(f"  Syntax Accuracy: {results.syntax_accuracy:.1%}")
        print(f"  Problems Passed: {results.problems_passed}/{results.total_problems}")
        print(f"  Avg Execution Time: {results.average_execution_time:.3f}s")
        
        if args.output:
            runner.export_results(results, args.output)
            print(f"\nDetailed results saved to: {args.output}")


def main():
    """Main entry point"""
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()
