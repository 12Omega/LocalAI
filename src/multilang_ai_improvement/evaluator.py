"""
Model Evaluator

Comprehensive evaluation of AI code generation models across multiple dimensions:
- Functional correctness (pass@k)
- Syntax accuracy
- Idiom adherence
- Code quality metrics
- Performance benchmarks
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import json
from pathlib import Path

from .benchmarks import BenchmarkRunner, BenchmarkType, BenchmarkResults
from .language_support import get_registry, SyntaxValidator, IdiomDetector
from .metrics import CodeBLEU, calculate_pass_at_k


@dataclass
class LanguageEvaluation:
    """Evaluation results for a single language"""
    language: str
    pass_at_1: float
    pass_at_10: float
    syntax_accuracy: float
    idiom_score: float
    codebleu_score: float
    problems_evaluated: int
    average_execution_time: float


@dataclass
class ModelEvaluationReport:
    """Complete evaluation report for a model"""
    model_name: str
    overall_pass_at_1: float
    overall_syntax_accuracy: float
    overall_idiom_score: float
    language_results: Dict[str, LanguageEvaluation] = field(default_factory=dict)
    benchmark_results: Dict[str, BenchmarkResults] = field(default_factory=dict)
    metadata: Dict[str, any] = field(default_factory=dict)
    
    def to_json(self, filepath: str):
        """Export report to JSON"""
        data = {
            "model_name": self.model_name,
            "overall_metrics": {
                "pass_at_1": self.overall_pass_at_1,
                "syntax_accuracy": self.overall_syntax_accuracy,
                "idiom_score": self.overall_idiom_score,
            },
            "language_results": {
                lang: {
                    "pass_at_1": result.pass_at_1,
                    "syntax_accuracy": result.syntax_accuracy,
                    "idiom_score": result.idiom_score,
                    "codebleu": result.codebleu_score,
                }
                for lang, result in self.language_results.items()
            },
            "metadata": self.metadata,
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)


class ModelEvaluator:
    """
    Comprehensive model evaluator for code generation capabilities
    """
    
    def __init__(self,
                 model_interface,
                 benchmarks_dir: str = "./benchmarks",
                 output_dir: str = "./evaluation_results"):
        """
        Args:
            model_interface: Interface to the LLM
            benchmarks_dir: Directory containing benchmark data
            output_dir: Directory to save evaluation results
        """
        self.model_interface = model_interface
        self.benchmarks_dir = Path(benchmarks_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True, parents=True)
        
        self.registry = get_registry()
        self.syntax_validator = SyntaxValidator(self.registry)
        self.idiom_detector = IdiomDetector(self.registry)
        self.benchmark_runner = BenchmarkRunner(model_interface, str(benchmarks_dir))
    
    def evaluate_all_languages(self,
                              tier1_only: bool = True,
                              max_problems_per_lang: int = 50) -> ModelEvaluationReport:
        """
        Evaluate the model on all supported languages
        
        Args:
            tier1_only: Only evaluate Tier 1 (fully supported) languages
            max_problems_per_lang: Maximum problems to evaluate per language
        
        Returns:
            Complete evaluation report
        """
        languages = self.registry.get_tier1_languages() if tier1_only else self.registry.list_languages()
        
        report = ModelEvaluationReport(
            model_name=self.model_interface.model_name,
            overall_pass_at_1=0.0,
            overall_syntax_accuracy=0.0,
            overall_idiom_score=0.0,
        )
        
        total_pass = 0.0
        total_syntax = 0.0
        total_idiom = 0.0
        languages_evaluated = 0
        
        for language in languages:
            print(f"Evaluating {language}...")
            
            lang_eval = self.evaluate_language(language, max_problems_per_lang)
            
            if lang_eval:
                report.language_results[language] = lang_eval
                total_pass += lang_eval.pass_at_1
                total_syntax += lang_eval.syntax_accuracy
                total_idiom += lang_eval.idiom_score
                languages_evaluated += 1
        
        # Calculate overall metrics
        if languages_evaluated > 0:
            report.overall_pass_at_1 = total_pass / languages_evaluated
            report.overall_syntax_accuracy = total_syntax / languages_evaluated
            report.overall_idiom_score = total_idiom / languages_evaluated
        
        # Save report
        report.to_json(str(self.output_dir / f"eval_{self.model_interface.model_name.replace(':', '_')}.json"))
        
        return report
    
    def evaluate_language(self,
                         language: str,
                         max_problems: int = 50) -> Optional[LanguageEvaluation]:
        """
        Evaluate the model on a specific language
        
        Args:
            language: Programming language to evaluate
            max_problems: Maximum number of problems to evaluate
        
        Returns:
            Language-specific evaluation results
        """
        # Run benchmark
        try:
            benchmark_results = self.benchmark_runner.run_benchmark(
                BenchmarkType.HUMANEVAL,
                language,
                max_problems=max_problems
            )
        except Exception as e:
            print(f"Error evaluating {language}: {e}")
            return None
        
        # Calculate idiom scores
        idiom_scores = []
        for result in benchmark_results.individual_results:
            if result.syntax_valid and result.passed:
                idiom_score = self.idiom_detector.calculate_idiom_score(
                    result.generated_code,
                    language
                )
                idiom_scores.append(idiom_score)
        
        avg_idiom_score = sum(idiom_scores) / len(idiom_scores) if idiom_scores else 0.0
        
        return LanguageEvaluation(
            language=language,
            pass_at_1=benchmark_results.pass_at_1,
            pass_at_10=benchmark_results.pass_at_10,
            syntax_accuracy=benchmark_results.syntax_accuracy,
            idiom_score=avg_idiom_score,
            codebleu_score=0.0,  # TODO: Implement CodeBLEU calculation
            problems_evaluated=benchmark_results.total_problems,
            average_execution_time=benchmark_results.average_execution_time
        )
    
    def compare_models(self,
                      model_interfaces: List,
                      languages: List[str],
                      max_problems_per_lang: int = 20) -> Dict[str, ModelEvaluationReport]:
        """
        Compare multiple models side-by-side
        
        Args:
            model_interfaces: List of model interfaces to compare
            languages: List of languages to evaluate
            max_problems_per_lang: Problems per language
        
        Returns:
            Dictionary mapping model names to their evaluation reports
        """
        results = {}
        
        for model_interface in model_interfaces:
            print(f"\n{'='*60}")
            print(f"Evaluating model: {model_interface.model_name}")
            print(f"{'='*60}\n")
            
            # Temporarily switch model interface
            original_interface = self.model_interface
            self.model_interface = model_interface
            self.benchmark_runner.model_interface = model_interface
            
            report = ModelEvaluationReport(
                model_name=model_interface.model_name,
                overall_pass_at_1=0.0,
                overall_syntax_accuracy=0.0,
                overall_idiom_score=0.0,
            )
            
            for language in languages:
                lang_eval = self.evaluate_language(language, max_problems_per_lang)
                if lang_eval:
                    report.language_results[language] = lang_eval
            
            # Calculate overall metrics
            if report.language_results:
                report.overall_pass_at_1 = sum(r.pass_at_1 for r in report.language_results.values()) / len(report.language_results)
                report.overall_syntax_accuracy = sum(r.syntax_accuracy for r in report.language_results.values()) / len(report.language_results)
                report.overall_idiom_score = sum(r.idiom_score for r in report.language_results.values()) / len(report.language_results)
            
            results[model_interface.model_name] = report
            
            # Restore original interface
            self.model_interface = original_interface
            self.benchmark_runner.model_interface = original_interface
        
        # Save comparison report
        self._save_comparison_report(results)
        
        return results
    
    def _save_comparison_report(self, results: Dict[str, ModelEvaluationReport]):
        """Save model comparison report"""
        comparison = {
            "models": list(results.keys()),
            "comparison": {
                model_name: {
                    "overall_pass_at_1": report.overall_pass_at_1,
                    "overall_syntax_accuracy": report.overall_syntax_accuracy,
                    "overall_idiom_score": report.overall_idiom_score,
                    "language_breakdown": {
                        lang: {
                            "pass_at_1": result.pass_at_1,
                            "syntax_accuracy": result.syntax_accuracy,
                        }
                        for lang, result in report.language_results.items()
                    }
                }
                for model_name, report in results.items()
            }
        }
        
        with open(self.output_dir / "model_comparison.json", 'w') as f:
            json.dump(comparison, f, indent=2)
        
        # Print summary table
        self._print_comparison_table(results)
    
    def _print_comparison_table(self, results: Dict[str, ModelEvaluationReport]):
        """Print a formatted comparison table"""
        print("\n" + "="*80)
        print("MODEL COMPARISON RESULTS")
        print("="*80)
        
        print(f"\n{'Model':<30} {'Pass@1':<15} {'Syntax Acc':<15} {'Idiom Score':<15}")
        print("-"*80)
        
        for model_name, report in results.items():
            print(f"{model_name:<30} {report.overall_pass_at_1:>13.1%} {report.overall_syntax_accuracy:>13.1%} {report.overall_idiom_score:>13.3f}")
        
        print("\n" + "="*80)
    
    def generate_improvement_recommendations(self, report: ModelEvaluationReport) -> List[str]:
        """
        Analyze evaluation results and generate recommendations for improvement
        
        Args:
            report: Evaluation report to analyze
        
        Returns:
            List of recommendations
        """
        recommendations = []
        
        # Overall performance recommendations
        if report.overall_pass_at_1 < 0.3:
            recommendations.append(
                "⚠️  Overall pass rate is low (<30%). Consider:\n"
                "   - Fine-tuning on more code examples\n"
                "   - Increasing model size\n"
                "   - Adding retrieval augmentation"
            )
        
        # Syntax accuracy recommendations
        if report.overall_syntax_accuracy < 0.8:
            recommendations.append(
                "⚠️  Syntax accuracy is below 80%. Consider:\n"
                "   - Training on more syntactically correct examples\n"
                "   - Adding syntax validation in the training loop\n"
                "   - Using tree-sitter for syntax-aware training"
            )
        
        # Idiom score recommendations
        if report.overall_idiom_score < 0.3:
            recommendations.append(
                "⚠️  Low idiom score. Consider:\n"
                "   - Training on more idiomatic code examples\n"
                "   - Adding idiom pattern matching in training\n"
                "   - Using high-quality open source repositories as training data"
            )
        
        # Per-language recommendations
        weak_languages = [
            (lang, eval_result) 
            for lang, eval_result in report.language_results.items()
            if eval_result.pass_at_1 < 0.25
        ]
        
        if weak_languages:
            langs = ", ".join([lang for lang, _ in weak_languages])
            recommendations.append(
                f"⚠️  Weak performance on: {langs}\n"
                f"   - Add more training data for these languages\n"
                f"   - Use language-specific fine-tuning\n"
                f"   - Consider multi-task learning with related languages"
            )
        
        return recommendations
