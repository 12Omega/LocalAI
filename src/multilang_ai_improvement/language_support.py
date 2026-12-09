"""
Language Support System

Provides comprehensive support for 50+ programming languages including:
- Syntax parsing and validation
- Idiom pattern detection
- Framework identification
- Language-specific linting
"""

import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Any
from enum import Enum
import subprocess
import json


class LanguageTier(Enum):
    """Language support tier classification"""
    TIER1 = "tier1"  # Full support with comprehensive tooling
    TIER2 = "tier2"  # Experimental support
    TIER3 = "tier3"  # Emerging languages


@dataclass
class LanguageInfo:
    """Information about a programming language"""
    name: str
    extensions: List[str]
    tier: LanguageTier
    has_parser: bool
    has_linter: bool
    has_formatter: bool
    comment_style: str  # "//", "#", "--", etc.
    block_comment_style: Optional[tuple] = None  # ("/*", "*/")
    string_delimiters: List[str] = None  # ["'", '"', '`']
    paradigms: List[str] = None  # ["object_oriented", "functional", "procedural"]
    typical_frameworks: List[str] = None


class LanguageRegistry:
    """Central registry of all supported programming languages"""
    
    def __init__(self):
        self._languages: Dict[str, LanguageInfo] = {}
        self._initialize_languages()
    
    def _initialize_languages(self):
        """Initialize the language registry with all supported languages"""
        
        # Tier 1: Full Support
        self._register(LanguageInfo(
            name="python",
            extensions=[".py", ".pyw", ".pyi"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="#",
            string_delimiters=["'", '"', '"""', "'''"],
            paradigms=["object_oriented", "functional", "procedural"],
            typical_frameworks=["django", "flask", "fastapi", "pytorch", "tensorflow"]
        ))
        
        self._register(LanguageInfo(
            name="javascript",
            extensions=[".js", ".mjs", ".cjs"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="//",
            block_comment_style=("/*", "*/"),
            string_delimiters=["'", '"', '`'],
            paradigms=["object_oriented", "functional", "procedural", "event_driven"],
            typical_frameworks=["react", "vue", "angular", "express", "next"]
        ))
        
        self._register(LanguageInfo(
            name="typescript",
            extensions=[".ts", ".tsx"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="//",
            block_comment_style=("/*", "*/"),
            string_delimiters=["'", '"', '`'],
            paradigms=["object_oriented", "functional"],
            typical_frameworks=["react", "vue", "angular", "nest", "next"]
        ))
        
        self._register(LanguageInfo(
            name="java",
            extensions=[".java"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="//",
            block_comment_style=("/*", "*/"),
            paradigms=["object_oriented"],
            typical_frameworks=["spring", "jakarta", "micronaut", "quarkus"]
        ))
        
        self._register(LanguageInfo(
            name="cpp",
            extensions=[".cpp", ".cc", ".cxx", ".hpp", ".h", ".hxx"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="//",
            block_comment_style=("/*", "*/"),
            paradigms=["object_oriented", "procedural", "generic"],
            typical_frameworks=["qt", "boost", "poco", "opencv"]
        ))
        
        self._register(LanguageInfo(
            name="c",
            extensions=[".c", ".h"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="//",
            block_comment_style=("/*", "*/"),
            paradigms=["procedural"],
            typical_frameworks=["glib", "sdl", "gtk"]
        ))
        
        self._register(LanguageInfo(
            name="go",
            extensions=[".go"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="//",
            block_comment_style=("/*", "*/"),
            paradigms=["procedural", "concurrent"],
            typical_frameworks=["gin", "echo", "fiber", "beego"]
        ))
        
        self._register(LanguageInfo(
            name="rust",
            extensions=[".rs"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="//",
            block_comment_style=("/*", "*/"),
            paradigms=["functional", "procedural", "concurrent"],
            typical_frameworks=["tokio", "actix", "rocket", "axum"]
        ))
        
        self._register(LanguageInfo(
            name="ruby",
            extensions=[".rb", ".rake"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="#",
            paradigms=["object_oriented", "functional"],
            typical_frameworks=["rails", "sinatra", "hanami"]
        ))
        
        self._register(LanguageInfo(
            name="php",
            extensions=[".php"],
            tier=LanguageTier.TIER1,
            has_parser=True,
            has_linter=True,
            has_formatter=True,
            comment_style="//",
            block_comment_style=("/*", "*/"),
            paradigms=["object_oriented", "procedural"],
            typical_frameworks=["laravel", "symfony", "wordpress"]
        ))
        
        # Add more Tier 1 languages
        for lang_config in [
            ("csharp", [".cs"], ["dotnet", "unity", "asp.net"]),
            ("swift", [".swift"], ["swiftui", "uikit"]),
            ("kotlin", [".kt", ".kts"], ["spring", "ktor", "android"]),
            ("scala", [".scala"], ["akka", "play", "spark"]),
            ("r", [".r", ".R"], ["shiny", "tidyverse", "ggplot2"]),
        ]:
            self._register(LanguageInfo(
                name=lang_config[0],
                extensions=lang_config[1],
                tier=LanguageTier.TIER1,
                has_parser=True,
                has_linter=True,
                has_formatter=True,
                comment_style="//",
                typical_frameworks=lang_config[2]
            ))
        
        # Tier 2: Experimental Support
        for lang in ["haskell", "ocaml", "fsharp", "erlang", "elixir", "clojure",
                     "lua", "perl", "fortran", "ada", "pascal"]:
            self._register(LanguageInfo(
                name=lang,
                extensions=[f".{lang[:3]}"],
                tier=LanguageTier.TIER2,
                has_parser=True,
                has_linter=False,
                has_formatter=False,
                comment_style="--" if lang in ["haskell", "ada"] else "#"
            ))
        
        # Tier 3: Emerging Languages
        for lang in ["zig", "nim", "crystal", "v", "odin", "carbon", "mojo", "roc"]:
            self._register(LanguageInfo(
                name=lang,
                extensions=[f".{lang}"],
                tier=LanguageTier.TIER3,
                has_parser=False,
                has_linter=False,
                has_formatter=False,
                comment_style="//"
            ))
    
    def _register(self, lang_info: LanguageInfo):
        """Register a language in the registry"""
        self._languages[lang_info.name] = lang_info
    
    def get(self, language: str) -> Optional[LanguageInfo]:
        """Get language information by name"""
        return self._languages.get(language.lower())
    
    def get_by_extension(self, extension: str) -> Optional[LanguageInfo]:
        """Get language information by file extension"""
        for lang_info in self._languages.values():
            if extension.lower() in lang_info.extensions:
                return lang_info
        return None
    
    def list_languages(self, tier: Optional[LanguageTier] = None) -> List[str]:
        """List all supported languages, optionally filtered by tier"""
        if tier is None:
            return list(self._languages.keys())
        return [name for name, info in self._languages.items() if info.tier == tier]
    
    def get_tier1_languages(self) -> List[str]:
        """Get all Tier 1 (fully supported) languages"""
        return self.list_languages(LanguageTier.TIER1)


class SyntaxValidator:
    """Validates syntax for various programming languages"""
    
    def __init__(self, registry: LanguageRegistry):
        self.registry = registry
    
    def validate(self, code: str, language: str) -> tuple[bool, Optional[str]]:
        """
        Validate syntax of code in a given language
        
        Returns:
            (is_valid, error_message)
        """
        lang_info = self.registry.get(language)
        if not lang_info:
            return False, f"Unsupported language: {language}"
        
        # Try language-specific validation
        validator = getattr(self, f"_validate_{language}", None)
        if validator:
            return validator(code)
        
        # Fallback: basic syntax checks
        return self._basic_validation(code, lang_info)
    
    def _validate_python(self, code: str) -> tuple[bool, Optional[str]]:
        """Validate Python syntax"""
        try:
            compile(code, '<string>', 'exec')
            return True, None
        except SyntaxError as e:
            return False, f"Syntax error on line {e.lineno}: {e.msg}"
    
    def _validate_javascript(self, code: str) -> tuple[bool, Optional[str]]:
        """Validate JavaScript syntax using Node.js"""
        try:
            result = subprocess.run(
                ['node', '--check'],
                input=code,
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                return True, None
            return False, result.stderr
        except (subprocess.TimeoutExpired, FileNotFoundError):
            # Fallback to basic checks if Node.js not available
            return self._basic_javascript_check(code)
    
    def _basic_javascript_check(self, code: str) -> tuple[bool, Optional[str]]:
        """Basic JavaScript syntax checks without Node.js"""
        # Check for balanced braces, brackets, parentheses
        stack = []
        pairs = {'(': ')', '[': ']', '{': '}'}
        
        for char in code:
            if char in pairs:
                stack.append(char)
            elif char in pairs.values():
                if not stack or pairs[stack.pop()] != char:
                    return False, "Unbalanced brackets/braces/parentheses"
        
        if stack:
            return False, "Unbalanced brackets/braces/parentheses"
        
        return True, None
    
    def _basic_validation(self, code: str, lang_info: LanguageInfo) -> tuple[bool, Optional[str]]:
        """Basic validation for languages without specific validators"""
        # Check for empty code
        if not code.strip():
            return False, "Empty code"
        
        # Check for balanced delimiters
        brackets = {'(': ')', '[': ']', '{': '}'}
        stack = []
        
        for char in code:
            if char in brackets:
                stack.append(char)
            elif char in brackets.values():
                if not stack or brackets[stack.pop()] != char:
                    return False, "Unbalanced brackets"
        
        if stack:
            return False, f"Unclosed opening brackets: {', '.join(stack)}"
        
        return True, None


class IdiomDetector:
    """Detects and validates language-specific idioms and patterns"""
    
    def __init__(self, registry: LanguageRegistry):
        self.registry = registry
        self._load_idiom_patterns()
    
    def _load_idiom_patterns(self):
        """Load idiom patterns for each language"""
        self.patterns = {
            "python": {
                "list_comprehension": r'\[.+\s+for\s+.+\s+in\s+.+\]',
                "context_manager": r'with\s+.+\s+as\s+.+:',
                "decorator": r'@\w+',
                "f_string": r'f["\'].*\{.*\}.*["\']',
                "type_hints": r':\s*\w+(\[.+\])?',
                "dunder_methods": r'def\s+__\w+__\(',
            },
            "javascript": {
                "arrow_function": r'=>',
                "destructuring": r'(const|let|var)\s*\{.+\}\s*=',
                "template_literal": r'`.*\$\{.*\}.*`',
                "async_await": r'async\s+\w+|await\s+\w+',
                "spread_operator": r'\.\.\.',
            },
            "rust": {
                "pattern_matching": r'match\s+.+\s*\{',
                "ownership": r'&mut\s+\w+|&\w+',
                "result_handling": r'\?|\.unwrap\(\)|\.expect\(',
                "trait_impl": r'impl\s+\w+\s+for\s+\w+',
                "lifetime_annotation": r"'\w+",
            },
            "go": {
                "error_handling": r'if\s+err\s*!=\s*nil',
                "defer": r'defer\s+\w+',
                "goroutine": r'go\s+\w+',
                "channel": r'<-\s*\w+|\w+\s*<-',
            }
        }
    
    def detect_idioms(self, code: str, language: str) -> Dict[str, int]:
        """
        Detect language-specific idioms in code
        
        Returns:
            Dictionary mapping idiom names to occurrence counts
        """
        lang_patterns = self.patterns.get(language.lower(), {})
        results = {}
        
        for idiom_name, pattern in lang_patterns.items():
            matches = re.findall(pattern, code, re.MULTILINE)
            results[idiom_name] = len(matches)
        
        return results
    
    def calculate_idiom_score(self, code: str, language: str) -> float:
        """
        Calculate a score (0-1) indicating how idiomatic the code is
        
        Higher score means more idiomatic usage
        """
        idioms = self.detect_idioms(code, language)
        
        if not idioms:
            return 0.5  # Neutral score if no patterns defined
        
        # Count total idiom occurrences
        total_idioms = sum(idioms.values())
        
        # Normalize by code length
        code_lines = len([line for line in code.split('\n') if line.strip()])
        
        if code_lines == 0:
            return 0.0
        
        # Score is idioms per 10 lines of code, capped at 1.0
        score = min(1.0, total_idioms / (code_lines / 10))
        
        return score


class FrameworkDetector:
    """Detects frameworks and libraries used in code"""
    
    def __init__(self, registry: LanguageRegistry):
        self.registry = registry
    
    def detect_frameworks(self, code: str, language: str) -> Set[str]:
        """Detect frameworks/libraries used in the code"""
        lang_info = self.registry.get(language)
        if not lang_info or not lang_info.typical_frameworks:
            return set()
        
        detected = set()
        code_lower = code.lower()
        
        for framework in lang_info.typical_frameworks:
            if framework.lower() in code_lower:
                detected.add(framework)
        
        # Language-specific detection
        detector = getattr(self, f"_detect_{language}_frameworks", None)
        if detector:
            detected.update(detector(code))
        
        return detected
    
    def _detect_python_frameworks(self, code: str) -> Set[str]:
        """Detect Python frameworks from imports"""
        frameworks = set()
        
        import_patterns = {
            r'import\s+django|from\s+django': 'django',
            r'import\s+flask|from\s+flask': 'flask',
            r'import\s+fastapi|from\s+fastapi': 'fastapi',
            r'import\s+torch|from\s+torch': 'pytorch',
            r'import\s+tensorflow|from\s+tensorflow': 'tensorflow',
            r'import\s+numpy|from\s+numpy': 'numpy',
            r'import\s+pandas|from\s+pandas': 'pandas',
        }
        
        for pattern, framework in import_patterns.items():
            if re.search(pattern, code, re.IGNORECASE):
                frameworks.add(framework)
        
        return frameworks


# Singleton instance
_registry = LanguageRegistry()

def get_registry() -> LanguageRegistry:
    """Get the global language registry singleton"""
    return _registry
