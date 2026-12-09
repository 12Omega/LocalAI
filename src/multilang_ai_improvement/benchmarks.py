"""
Benchmark Suite for Multi-Language Code Generation

Implements standard benchmarks:
- HumanEval: 164 programming problems
- MBPP: 974 Python programming tasks
- MultiPL-E: HumanEval in 18+ languages
- CodeContests: Competitive programming problems
- Custom domain-specific benchmarks
"""

import os
import json
import subprocess
import tempfile
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Callable, Any
from enum import Enum
import time
from pathlib import Path


class BenchmarkType(Enum):
    """Types of benchmarks"""
    HUMANEVAL = "humaneval"
    MBPP = "mbpp"
    MULTIPLE = "multipl-e"
    CODECONTESTS = "codecontests"
    CUSTOM = "custom"


@dataclass
class TestCase:
    """A single test case for a programming problem"""
    input_data: Any
    expected_output: Any
    timeout_seconds: float = 5.0


@dataclass
class Problem:
    """A programming problem with test cases"""
    id: str
    language: str
    description: str
    prompt: str
    test_cases: List[TestCase]
    reference_solution: Optional[str] = None
    difficulty: str = "medium"  # easy, medium, hard
    tags: List[str] = field(default_factory=list)


@dataclass
class EvaluationResult:
    """Result of evaluating a generated solution"""
    problem_id: str
    language: str
    generated_code: str
    passed: bool
    num_tests_passed: int
    num_tests_total: int
    execution_time: float
    error_message: Optional[str] = None
    syntax_valid: bool = True


@dataclass
class BenchmarkResults:
    """Aggregated results from a benchmark run"""
    benchmark_type: BenchmarkType
    model_name: str
    language: str
    total_problems: int
    problems_attempted: int
    problems_passed: int
    pass_at_1: float
    pass_at_10: float = 0.0
    pass_at_100: float = 0.0
    average_execution_time: float = 0.0
    syntax_accuracy: float = 0.0
    individual_results: List[EvaluationResult] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        """Calculate derived metrics"""
        if self.total_problems > 0:
            self.pass_at_1 = self.problems_passed / self.total_problems
            self.syntax_accuracy = sum(1 for r in self.individual_results if r.syntax_valid) / self.total_problems


class CodeExecutor:
    """Executes generated code in various languages safely"""
    
    def __init__(self):
        self.language_runners = {
            "python": self._run_python,
            "javascript": self._run_javascript,
            "java": self._run_java,
            "cpp": self._run_cpp,
            "rust": self._run_rust,
            "go": self._run_go,
        }
    
    def execute(self, code: str, language: str, test_case: TestCase) -> tuple[bool, Optional[str], float]:
        """
        Execute code with a test case
        
        Returns:
            (success, error_message, execution_time)
        """
        runner = self.language_runners.get(language.lower())
        if not runner:
            return False, f"No executor for language: {language}", 0.0
        
        start_time = time.time()
        try:
            success, error = runner(code, test_case)
            execution_time = time.time() - start_time
            return success, error, execution_time
        except Exception as e:
            execution_time = time.time() - start_time
            return False, str(e), execution_time
    
    def _run_python(self, code: str, test_case: TestCase) -> tuple[bool, Optional[str]]:
        """Execute Python code"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            # Wrap code with test case execution
            test_code = f"""
{code}

# Test execution
import json
import sys

try:
    input_data = {json.dumps(test_case.input_data)}
    expected = {json.dumps(test_case.expected_output)}
    
    # Call the main function (assume it's named 'solution' or similar)
    # This is a simplified version - real implementation would be more robust
    result = solution(*input_data) if isinstance(input_data, list) else solution(input_data)
    
    if result == expected:
        print("PASS")
        sys.exit(0)
    else:
        print(f"FAIL: Expected {{expected}}, got {{result}}")
        sys.exit(1)
except Exception as e:
    print(f"ERROR: {{e}}")
    sys.exit(2)
"""
            f.write(test_code)
            temp_path = f.name
        
        try:
            result = subprocess.run(
                ['python', temp_path],
                capture_output=True,
                text=True,
                timeout=test_case.timeout_seconds
            )
            
            if result.returncode == 0 and "PASS" in result.stdout:
                return True, None
            elif result.returncode == 1:
                return False, result.stdout
            else:
                return False, result.stderr
        except subprocess.TimeoutExpired:
            return False, "Execution timeout"
        finally:
            os.unlink(temp_path)
    
    def _run_javascript(self, code: str, test_case: TestCase) -> tuple[bool, Optional[str]]:
        """Execute JavaScript code"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.js', delete=False) as f:
            test_code = f"""
{code}

// Test execution
const inputData = {json.dumps(test_case.input_data)};
const expected = {json.dumps(test_case.expected_output)};

try {{
    const result = solution(inputData);
    if (JSON.stringify(result) === JSON.stringify(expected)) {{
        console.log("PASS");
        process.exit(0);
    }} else {{
        console.log(`FAIL: Expected ${{expected}}, got ${{result}}`);
        process.exit(1);
    }}
}} catch (e) {{
    console.log(`ERROR: ${{e}}`);
    process.exit(2);
}}
"""
            f.write(test_code)
            temp_path = f.name
        
        try:
            result = subprocess.run(
                ['node', temp_path],
                capture_output=True,
                text=True,
                timeout=test_case.timeout_seconds
            )
            
            if result.returncode == 0 and "PASS" in result.stdout:
                return True, None
            else:
                return False, result.stdout + result.stderr
        except subprocess.TimeoutExpired:
            return False, "Execution timeout"
        except FileNotFoundError:
            return False, "Node.js not found"
        finally:
            os.unlink(temp_path)
    
    def _run_java(self, code: str, test_case: TestCase) -> tuple[bool, Optional[str]]:
        """Execute Java code"""
        # Java compilation and execution is more complex
        # Simplified version here
        return False, "Java execution not fully implemented yet"
    
    def _run_cpp(self, code: str, test_case: TestCase) -> tuple[bool, Optional[str]]:
        """Execute C++ code"""
        return False, "C++ execution not fully implemented yet"
    
    def _run_rust(self, code: str, test_case: TestCase) -> tuple[bool, Optional[str]]:
        """Execute Rust code"""
        return False, "Rust execution not fully implemented yet"
    
    def _run_go(self, code: str, test_case: TestCase) -> tuple[bool, Optional[str]]:
        """Execute Go code"""
        return False, "Go execution not fully implemented yet"


class BenchmarkLoader:
    """Loads benchmark problems from various sources"""
    
    def __init__(self, data_dir: str = "./benchmarks"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
    
    def load_humaneval(self, language: str = "python") -> List[Problem]:
        """Load HumanEval benchmark problems"""
        # Simplified version - real implementation would load from dataset
        return self._load_from_jsonl(self.data_dir / f"humaneval_{language}.jsonl")
    
    def load_mbpp(self) -> List[Problem]:
        """Load MBPP benchmark problems"""
        return self._load_from_jsonl(self.data_dir / "mbpp.jsonl")
    
    def load_multiple(self, language: str) -> List[Problem]:
        """Load MultiPL-E benchmark for a specific language"""
        return self._load_from_jsonl(self.data_dir / f"multiple_{language}.jsonl")
    
    def load_custom(self, benchmark_name: str) -> List[Problem]:
        """Load custom benchmark"""
        return self._load_from_jsonl(self.data_dir / f"custom_{benchmark_name}.jsonl")
    
    def _load_from_jsonl(self, filepath: Path) -> List[Problem]:
        """Load problems from JSONL file"""
        if not filepath.exists():
            return []
        
        problems = []
        with open(filepath, 'r') as f:
            for line in f:
                data = json.loads(line)
                problem = Problem(
                    id=data['id'],
                    language=data['language'],
                    description=data['description'],
                    prompt=data['prompt'],
                    test_cases=[TestCase(**tc) for tc in data['test_cases']],
                    reference_solution=data.get('reference_solution'),
                    difficulty=data.get('difficulty', 'medium'),
                    tags=data.get('tags', [])
                )
                problems.append(problem)
        
        return problems
    
    def create_sample_problems(self, language: str = "python") -> List[Problem]:
        """Create sample problems for testing"""
        samples = {
            "python": [
                Problem(
                    id="sample_python_1",
                    language="python",
                    description="Return the sum of two numbers",
                    prompt="def solution(a: int, b: int) -> int:\n    # Return the sum of a and b\n    pass",
                    test_cases=[
                        TestCase(input_data=[1, 2], expected_output=3),
                        TestCase(input_data=[0, 0], expected_output=0),
                        TestCase(input_data=[-1, 1], expected_output=0),
                    ],
                    reference_solution="def solution(a: int, b: int) -> int:\n    return a + b",
                    difficulty="easy",
                    tags=["arithmetic", "basic"]
                ),
                Problem(
                    id="sample_python_2",
                    language="python",
                    description="Check if a string is a palindrome",
                    prompt="def solution(s: str) -> bool:\n    # Return True if s is a palindrome\n    pass",
                    test_cases=[
                        TestCase(input_data=["racecar"], expected_output=True),
                        TestCase(input_data=["hello"], expected_output=False),
                        TestCase(input_data=["a"], expected_output=True),
                    ],
                    reference_solution="def solution(s: str) -> bool:\n    return s == s[::-1]",
                    difficulty="easy",
                    tags=["string", "palindrome"]
                ),
            ],
            "javascript": [
                Problem(
                    id="sample_js_1",
                    language="javascript",
                    description="Return the sum of two numbers",
                    prompt="function solution(a, b) {\n    // Return the sum of a and b\n}",
                    test_cases=[
                        TestCase(input_data=[1, 2], expected_output=3),
                        TestCase(input_data=[0, 0], expected_output=0),
                    ],
                    difficulty="easy",
                    tags=["arithmetic", "basic"]
                ),
            ]
        }
        
        return samples.get(language, [])


class BenchmarkRunner:
    """Runs benchmarks and evaluates model performance"""
    
    def __init__(self, 
                 model_interface,
                 data_dir: str = "./benchmarks",
                 num_samples: int = 1):
        """
        Args:
            model_interface: Interface to the LLM for code generation
            data_dir: Directory containing benchmark data
            num_samples: Number of solutions to generate per problem (for pass@k)
        """
        self.model_interface = model_interface
        self.loader = BenchmarkLoader(data_dir)
        self.executor = CodeExecutor()
        self.num_samples = num_samples
    
    def run_benchmark(self, 
                     benchmark_type: BenchmarkType,
                     language: str,
                     max_problems: Optional[int] = None) -> BenchmarkResults:
        """
        Run a complete benchmark
        
        Args:
            benchmark_type: Type of benchmark to run
            language: Programming language
            max_problems: Maximum number of problems to evaluate (None = all)
        
        Returns:
            BenchmarkResults with detailed metrics
        """
        # Load problems
        problems = self._load_benchmark_problems(benchmark_type, language)
        
        if max_problems:
            problems = problems[:max_problems]
        
        results = BenchmarkResults(
            benchmark_type=benchmark_type,
            model_name=self.model_interface.model_name,
            language=language,
            total_problems=len(problems),
            problems_attempted=0,
            problems_passed=0
        )
        
        # Evaluate each problem
        for problem in problems:
            eval_result = self._evaluate_problem(problem)
            results.individual_results.append(eval_result)
            results.problems_attempted += 1
            
            if eval_result.passed:
                results.problems_passed += 1
        
        # Calculate aggregate metrics
        results.pass_at_1 = results.problems_passed / results.total_problems if results.total_problems > 0 else 0.0
        results.average_execution_time = sum(r.execution_time for r in results.individual_results) / len(results.individual_results)
        results.syntax_accuracy = sum(1 for r in results.individual_results if r.syntax_valid) / results.total_problems
        
        return results
    
    def _load_benchmark_problems(self, benchmark_type: BenchmarkType, language: str) -> List[Problem]:
        """Load problems for a specific benchmark"""
        if benchmark_type == BenchmarkType.HUMANEVAL:
            return self.loader.load_humaneval(language)
        elif benchmark_type == BenchmarkType.MBPP:
            return self.loader.load_mbpp()
        elif benchmark_type == BenchmarkType.MULTIPLE:
            return self.loader.load_multiple(language)
        else:
            # Return sample problems for demonstration
            return self.loader.create_sample_problems(language)
    
    def _evaluate_problem(self, problem: Problem) -> EvaluationResult:
        """Evaluate a single problem"""
        # Generate solution using the model
        generated_code = self._generate_solution(problem)
        
        # Validate syntax
        syntax_valid = self._validate_syntax(generated_code, problem.language)
        
        # Run test cases
        passed_tests = 0
        error_message = None
        total_time = 0.0
        
        for test_case in problem.test_cases:
            success, error, exec_time = self.executor.execute(
                generated_code,
                problem.language,
                test_case
            )
            total_time += exec_time
            
            if success:
                passed_tests += 1
            elif error_message is None:
                error_message = error
        
        all_passed = passed_tests == len(problem.test_cases)
        avg_time = total_time / len(problem.test_cases) if problem.test_cases else 0.0
        
        return EvaluationResult(
            problem_id=problem.id,
            language=problem.language,
            generated_code=generated_code,
            passed=all_passed,
            num_tests_passed=passed_tests,
            num_tests_total=len(problem.test_cases),
            execution_time=avg_time,
            error_message=error_message,
            syntax_valid=syntax_valid
        )
    
    def _generate_solution(self, problem: Problem) -> str:
        """Generate a solution using the model"""
        prompt = f"""Generate a {problem.language} solution for the following problem:

{problem.description}

{problem.prompt}

Provide only the code, no explanations."""
        
        response = self.model_interface.generate(prompt)
        return self._extract_code(response)
    
    def _extract_code(self, response: str) -> str:
        """Extract code from model response"""
        # Remove markdown code blocks if present
        if "```" in response:
            # Find code between ```language and ```
            import re
            match = re.search(r'```\w*\n(.*?)\n```', response, re.DOTALL)
            if match:
                return match.group(1)
        
        return response.strip()
    
    def _validate_syntax(self, code: str, language: str) -> bool:
        """Validate syntax of generated code"""
        from .language_support import SyntaxValidator, get_registry
        validator = SyntaxValidator(get_registry())
        is_valid, _ = validator.validate(code, language)
        return is_valid
    
    def calculate_pass_at_k(self, k: int = 10) -> float:
        """
        Calculate pass@k metric
        
        Requires running the benchmark multiple times with num_samples >= k
        """
        # Simplified implementation
        # Real pass@k calculation is more complex
        return 0.0
    
    def export_results(self, results: BenchmarkResults, output_path: str):
        """Export results to JSON file"""
        output = {
            "benchmark_type": results.benchmark_type.value,
            "model_name": results.model_name,
            "language": results.language,
            "summary": {
                "total_problems": results.total_problems,
                "problems_passed": results.problems_passed,
                "pass_at_1": results.pass_at_1,
                "syntax_accuracy": results.syntax_accuracy,
                "average_execution_time": results.average_execution_time,
            },
            "individual_results": [
                {
                    "problem_id": r.problem_id,
                    "passed": r.passed,
                    "tests_passed": f"{r.num_tests_passed}/{r.num_tests_total}",
                    "execution_time": r.execution_time,
                    "error": r.error_message,
                }
                for r in results.individual_results
            ]
        }
        
        with open(output_path, 'w') as f:
            json.dump(output, f, indent=2)
