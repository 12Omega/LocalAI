"""
Unit tests for Multi-Language AI Improvement System
"""

import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.multilang_ai_improvement.language_support import (
    LanguageRegistry, LanguageTier, SyntaxValidator, IdiomDetector, FrameworkDetector
)
from src.multilang_ai_improvement.training_generator import (
    TrainingDataGenerator, TrainingPattern, DifficultyLevel, TrainingExample
)
from src.multilang_ai_improvement.metrics import (
    calculate_pass_at_k, CodeBLEU, calculate_code_similarity
)


class TestLanguageRegistry:
    """Test the language registry system"""
    
    def test_get_language_info(self):
        """Test retrieving language information"""
        registry = LanguageRegistry()
        
        python_info = registry.get("python")
        assert python_info is not None
        assert python_info.name == "python"
        assert ".py" in python_info.extensions
        assert python_info.tier == LanguageTier.TIER1
    
    def test_get_by_extension(self):
        """Test language lookup by file extension"""
        registry = LanguageRegistry()
        
        lang_info = registry.get_by_extension(".py")
        assert lang_info is not None
        assert lang_info.name == "python"
        
        lang_info = registry.get_by_extension(".js")
        assert lang_info is not None
        assert lang_info.name == "javascript"
    
    def test_list_languages(self):
        """Test listing languages by tier"""
        registry = LanguageRegistry()
        
        all_langs = registry.list_languages()
        assert len(all_langs) > 0
        
        tier1_langs = registry.list_languages(LanguageTier.TIER1)
        assert len(tier1_langs) > 0
        assert "python" in tier1_langs
        assert "javascript" in tier1_langs
    
    def test_tier1_languages(self):
        """Test getting Tier 1 languages"""
        registry = LanguageRegistry()
        tier1 = registry.get_tier1_languages()
        
        assert "python" in tier1
        assert "javascript" in tier1
        assert "rust" in tier1
        assert "go" in tier1


class TestSyntaxValidator:
    """Test syntax validation"""
    
    def test_validate_valid_python(self):
        """Test validation of valid Python code"""
        registry = LanguageRegistry()
        validator = SyntaxValidator(registry)
        
        valid_code = """
def hello():
    return "Hello, World!"
"""
        is_valid, error = validator.validate(valid_code, "python")
        assert is_valid
        assert error is None
    
    def test_validate_invalid_python(self):
        """Test validation of invalid Python code"""
        registry = LanguageRegistry()
        validator = SyntaxValidator(registry)
        
        invalid_code = """
def hello()
    return "Missing colon"
"""
        is_valid, error = validator.validate(invalid_code, "python")
        assert not is_valid
        assert error is not None
    
    def test_validate_empty_code(self):
        """Test validation of empty code"""
        registry = LanguageRegistry()
        validator = SyntaxValidator(registry)
        
        is_valid, error = validator.validate("", "python")
        assert not is_valid
        assert "Empty code" in error


class TestIdiomDetector:
    """Test idiom detection"""
    
    def test_detect_python_idioms(self):
        """Test Python idiom detection"""
        registry = LanguageRegistry()
        detector = IdiomDetector(registry)
        
        code = """
def process(items):
    # List comprehension
    results = [x * 2 for x in items if x > 0]
    
    # Context manager
    with open('file.txt') as f:
        data = f.read()
    
    # F-string
    message = f"Processed {len(results)} items"
    
    return results
"""
        idioms = detector.detect_idioms(code, "python")
        
        assert idioms["list_comprehension"] > 0
        assert idioms["context_manager"] > 0
        assert idioms["f_string"] > 0
    
    def test_calculate_idiom_score(self):
        """Test idiom score calculation"""
        registry = LanguageRegistry()
        detector = IdiomDetector(registry)
        
        idiomatic_code = """
def process(items):
    return [x * 2 for x in items if x > 0]
"""
        
        non_idiomatic_code = """
def process(items):
    results = []
    for x in items:
        if x > 0:
            results.append(x * 2)
    return results
"""
        
        idiomatic_score = detector.calculate_idiom_score(idiomatic_code, "python")
        non_idiomatic_score = detector.calculate_idiom_score(non_idiomatic_code, "python")
        
        # Idiomatic code should have higher score
        assert idiomatic_score > non_idiomatic_score


class TestTrainingDataGenerator:
    """Test training data generation"""
    
    def test_generate_examples(self):
        """Test generating training examples"""
        generator = TrainingDataGenerator()
        
        examples = generator.generate(
            language="python",
            patterns=["algorithms"],
            difficulty_levels=["beginner"],
            samples_per_pattern=5
        )
        
        assert len(examples) > 0
        assert all(isinstance(ex, TrainingExample) for ex in examples)
        assert all(ex.language == "python" for ex in examples)
    
    def test_generate_bug_pairs(self):
        """Test bug repair pair generation"""
        generator = TrainingDataGenerator()
        
        examples = generator.generate(
            language="python",
            patterns=["algorithms"],
            difficulty_levels=["beginner"],
            samples_per_pattern=3
        )
        
        bug_pairs = generator.generate_bug_repair_pairs(examples, bugs_per_example=2)
        
        assert len(bug_pairs) > 0
        for buggy, fixed, bug_type in bug_pairs:
            assert buggy != fixed
            assert isinstance(bug_type, str)
    
    def test_create_curriculum(self):
        """Test curriculum creation"""
        generator = TrainingDataGenerator()
        
        examples = generator.generate(
            language="python",
            patterns=["algorithms"],
            difficulty_levels=["beginner", "intermediate", "advanced"],
            samples_per_pattern=2
        )
        
        curriculum = generator.create_curriculum(examples)
        
        assert len(curriculum) > 0
        # Check ordering: beginner -> intermediate -> advanced
        if len(curriculum) >= 2:
            assert curriculum[0][0].difficulty in ["beginner"]


class TestMetrics:
    """Test evaluation metrics"""
    
    def test_pass_at_k(self):
        """Test pass@k calculation"""
        # All correct
        assert calculate_pass_at_k(100, 100, 1) == 1.0
        
        # None correct
        assert calculate_pass_at_k(100, 0, 1) == 0.0
        
        # 50% correct
        pass_at_1 = calculate_pass_at_k(100, 50, 1)
        assert 0.4 < pass_at_1 < 0.6
        
        # pass@10 should be higher than pass@1
        pass_at_10 = calculate_pass_at_k(100, 50, 10)
        assert pass_at_10 > pass_at_1
    
    def test_codebleu(self):
        """Test CodeBLEU calculation"""
        codebleu = CodeBLEU()
        
        # Identical code
        code1 = "def hello():\n    return 'Hello'"
        score = codebleu.calculate(code1, code1, "python")
        assert score > 0.9
        
        # Similar code
        code2 = "def hello():\n    return 'Hello'"
        code3 = "def hello():\n    return 'Hi'"
        score = codebleu.calculate(code2, code3, "python")
        assert 0.5 < score < 1.0
        
        # Completely different
        code4 = "def goodbye():\n    return 'Bye'"
        score = codebleu.calculate(code2, code4, "python")
        assert score < 0.5
    
    def test_code_similarity(self):
        """Test code similarity calculation"""
        code1 = "def hello(): return 'Hello'"
        code2 = "def hello(): return 'Hello'"
        
        # Identical
        similarity = calculate_code_similarity(code1, code2)
        assert similarity == 1.0
        
        # Similar
        code3 = "def hello(): return 'Hi'"
        similarity = calculate_code_similarity(code1, code3)
        assert 0.5 < similarity < 1.0


class TestFrameworkDetector:
    """Test framework detection"""
    
    def test_detect_python_frameworks(self):
        """Test Python framework detection"""
        registry = LanguageRegistry()
        detector = FrameworkDetector(registry)
        
        django_code = """
from django.db import models

class User(models.Model):
    name = models.CharField(max_length=100)
"""
        frameworks = detector.detect_frameworks(django_code, "python")
        assert "django" in frameworks
        
        flask_code = """
from flask import Flask

app = Flask(__name__)
"""
        frameworks = detector.detect_frameworks(flask_code, "python")
        assert "flask" in frameworks


# Property-based tests (requires hypothesis)
try:
    from hypothesis import given, strategies as st
    
    class TestPropertyBased:
        """Property-based tests"""
        
        @given(st.integers(min_value=1, max_value=100),
               st.integers(min_value=0, max_value=100),
               st.integers(min_value=1, max_value=100))
        def test_pass_at_k_properties(self, n, c, k):
            """Test pass@k properties"""
            if c > n or k > n:
                return
            
            score = calculate_pass_at_k(n, c, k)
            
            # Score should be between 0 and 1
            assert 0.0 <= score <= 1.0
            
            # If all correct, score should be 1
            if c >= k:
                assert score == 1.0
            
            # If none correct, score should be 0
            if c == 0:
                assert score == 0.0

except ImportError:
    pass  # Hypothesis not installed


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
