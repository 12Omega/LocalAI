"""
Multi-Language AI Code Improvement System

A comprehensive framework for improving AI coding capabilities across all programming languages.
"""

from .evaluator import ModelEvaluator
from .training_generator import TrainingDataGenerator
from .fine_tuner import FineTuner
from .language_support import LanguageRegistry
from .benchmarks import BenchmarkRunner

__version__ = "1.0.0"

__all__ = [
    "ModelEvaluator",
    "TrainingDataGenerator",
    "FineTuner",
    "LanguageRegistry",
    "BenchmarkRunner",
]
