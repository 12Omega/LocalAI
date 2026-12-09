"""
Training Data Generator

Generates synthetic training data for improving code generation models:
- Diverse code examples across all languages
- Difficulty progression (curriculum learning)
- Bug injection and repair pairs
- Code optimization pairs
- Cross-language translation
"""

import json
import random
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Set
from pathlib import Path
from enum import Enum


class DifficultyLevel(Enum):
    """Difficulty levels for training examples"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"


class TrainingPattern(Enum):
    """Types of code patterns to generate"""
    ALGORITHMS = "algorithms"
    DATA_STRUCTURES = "data_structures"
    WEB_APIs = "web_apis"
    DATABASES = "databases"
    ML_AI = "ml_ai"
    SYSTEM_PROGRAMMING = "system_programming"
    CONCURRENCY = "concurrency"
    TESTING = "testing"
    ERROR_HANDLING = "error_handling"
    OPTIMIZATION = "optimization"


@dataclass
class TrainingExample:
    """A single training example"""
    id: str
    language: str
    pattern: str
    difficulty: str
    prompt: str
    solution: str
    explanation: Optional[str] = None
    tags: List[str] = None
    metadata: Dict = None


class TrainingDataGenerator:
    """
    Generate synthetic training data for code generation models
    """
    
    def __init__(self, model_interface=None):
        """
        Args:
            model_interface: Optional LLM interface for generating synthetic examples
        """
        self.model_interface = model_interface
        self.templates = self._load_templates()
    
    def _load_templates(self) -> Dict:
        """Load code templates for each language and pattern"""
        return {
            "python": {
                TrainingPattern.ALGORITHMS: {
                    DifficultyLevel.BEGINNER: [
                        {
                            "prompt": "Write a function to find the maximum element in a list",
                            "template": "def find_max(lst: List[int]) -> int:\n    # TODO: implement\n    pass",
                            "solution": "def find_max(lst: List[int]) -> int:\n    return max(lst)",
                        },
                        {
                            "prompt": "Write a function to reverse a string",
                            "template": "def reverse_string(s: str) -> str:\n    # TODO: implement\n    pass",
                            "solution": "def reverse_string(s: str) -> str:\n    return s[::-1]",
                        },
                    ],
                    DifficultyLevel.INTERMEDIATE: [
                        {
                            "prompt": "Implement binary search on a sorted list",
                            "template": "def binary_search(arr: List[int], target: int) -> int:\n    # TODO: implement\n    pass",
                            "solution": """def binary_search(arr: List[int], target: int) -> int:
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1""",
                        },
                    ],
                    DifficultyLevel.ADVANCED: [
                        {
                            "prompt": "Implement the Dijkstra shortest path algorithm",
                            "template": "def dijkstra(graph: Dict[str, List[Tuple[str, int]]], start: str) -> Dict[str, int]:\n    # TODO: implement\n    pass",
                            "solution": """import heapq
from typing import Dict, List, Tuple

def dijkstra(graph: Dict[str, List[Tuple[str, int]]], start: str) -> Dict[str, int]:
    distances = {node: float('inf') for node in graph}
    distances[start] = 0
    pq = [(0, start)]
    
    while pq:
        current_dist, current = heapq.heappop(pq)
        
        if current_dist > distances[current]:
            continue
        
        for neighbor, weight in graph[current]:
            distance = current_dist + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                heapq.heappush(pq, (distance, neighbor))
    
    return distances""",
                        },
                    ],
                },
                TrainingPattern.DATA_STRUCTURES: {
                    DifficultyLevel.INTERMEDIATE: [
                        {
                            "prompt": "Implement a Stack class with push, pop, and peek operations",
                            "template": "class Stack:\n    def __init__(self):\n        # TODO: implement\n        pass",
                            "solution": """class Stack:
    def __init__(self):
        self.items = []
    
    def push(self, item):
        self.items.append(item)
    
    def pop(self):
        if not self.is_empty():
            return self.items.pop()
        raise IndexError("pop from empty stack")
    
    def peek(self):
        if not self.is_empty():
            return self.items[-1]
        raise IndexError("peek from empty stack")
    
    def is_empty(self):
        return len(self.items) == 0
    
    def size(self):
        return len(self.items)""",
                        },
                    ],
                },
            },
            "javascript": {
                TrainingPattern.ALGORITHMS: {
                    DifficultyLevel.BEGINNER: [
                        {
                            "prompt": "Write a function to find the maximum element in an array",
                            "template": "function findMax(arr) {\n    // TODO: implement\n}",
                            "solution": "function findMax(arr) {\n    return Math.max(...arr);\n}",
                        },
                    ],
                },
                TrainingPattern.WEB_APIs: {
                    DifficultyLevel.INTERMEDIATE: [
                        {
                            "prompt": "Create an async function to fetch data from an API",
                            "template": "async function fetchData(url) {\n    // TODO: implement\n}",
                            "solution": """async function fetchData(url) {
    try {
        const response = await fetch(url);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error fetching data:', error);
        throw error;
    }
}""",
                        },
                    ],
                },
            },
        }
    
    def generate(self,
                 language: str,
                 patterns: List[str],
                 difficulty_levels: List[str],
                 samples_per_pattern: int = 100) -> List[TrainingExample]:
        """
        Generate training examples
        
        Args:
            language: Programming language
            patterns: List of code patterns to generate
            difficulty_levels: List of difficulty levels
            samples_per_pattern: Number of examples per pattern
        
        Returns:
            List of training examples
        """
        examples = []
        
        for pattern_str in patterns:
            pattern = TrainingPattern(pattern_str)
            
            for difficulty_str in difficulty_levels:
                difficulty = DifficultyLevel(difficulty_str)
                
                # Generate examples from templates
                template_examples = self._generate_from_templates(
                    language, pattern, difficulty, samples_per_pattern
                )
                examples.extend(template_examples)
                
                # Generate synthetic examples if model interface available
                if self.model_interface:
                    synthetic_examples = self._generate_synthetic(
                        language, pattern, difficulty, samples_per_pattern // 2
                    )
                    examples.extend(synthetic_examples)
        
        return examples
    
    def _generate_from_templates(self,
                                language: str,
                                pattern: TrainingPattern,
                                difficulty: DifficultyLevel,
                                count: int) -> List[TrainingExample]:
        """Generate examples from pre-defined templates"""
        examples = []
        
        lang_templates = self.templates.get(language, {})
        pattern_templates = lang_templates.get(pattern, {})
        difficulty_templates = pattern_templates.get(difficulty, [])
        
        if not difficulty_templates:
            return examples
        
        # Generate variations of each template
        for i in range(count):
            template = random.choice(difficulty_templates)
            
            example = TrainingExample(
                id=f"{language}_{pattern.value}_{difficulty.value}_{i}",
                language=language,
                pattern=pattern.value,
                difficulty=difficulty.value,
                prompt=template["prompt"],
                solution=template["solution"],
                tags=[pattern.value, difficulty.value]
            )
            examples.append(example)
        
        return examples
    
    def _generate_synthetic(self,
                           language: str,
                           pattern: TrainingPattern,
                           difficulty: DifficultyLevel,
                           count: int) -> List[TrainingExample]:
        """Generate synthetic examples using an LLM"""
        examples = []
        
        for i in range(count):
            prompt = self._create_generation_prompt(language, pattern, difficulty)
            
            try:
                response = self.model_interface.generate(prompt)
                example = self._parse_generated_example(response, language, pattern, difficulty, i)
                if example:
                    examples.append(example)
            except Exception as e:
                print(f"Error generating synthetic example: {e}")
                continue
        
        return examples
    
    def _create_generation_prompt(self,
                                 language: str,
                                 pattern: TrainingPattern,
                                 difficulty: DifficultyLevel) -> str:
        """Create a prompt for generating a training example"""
        return f"""Generate a {difficulty.value} level {language} coding problem about {pattern.value}.

Provide:
1. A clear problem description
2. A function signature or template
3. A complete, correct solution
4. Brief explanation of the approach

Format your response as:
PROBLEM: <description>
TEMPLATE: <code template>
SOLUTION: <complete solution>
EXPLANATION: <brief explanation>"""
    
    def _parse_generated_example(self,
                                response: str,
                                language: str,
                                pattern: TrainingPattern,
                                difficulty: DifficultyLevel,
                                index: int) -> Optional[TrainingExample]:
        """Parse a generated example from model response"""
        try:
            # Simple parsing - could be more sophisticated
            parts = {}
            current_key = None
            current_value = []
            
            for line in response.split('\n'):
                if line.startswith('PROBLEM:'):
                    current_key = 'problem'
                    current_value = [line.replace('PROBLEM:', '').strip()]
                elif line.startswith('TEMPLATE:'):
                    if current_key:
                        parts[current_key] = '\n'.join(current_value)
                    current_key = 'template'
                    current_value = []
                elif line.startswith('SOLUTION:'):
                    if current_key:
                        parts[current_key] = '\n'.join(current_value)
                    current_key = 'solution'
                    current_value = []
                elif line.startswith('EXPLANATION:'):
                    if current_key:
                        parts[current_key] = '\n'.join(current_value)
                    current_key = 'explanation'
                    current_value = []
                else:
                    current_value.append(line)
            
            if current_key:
                parts[current_key] = '\n'.join(current_value)
            
            if 'problem' in parts and 'solution' in parts:
                return TrainingExample(
                    id=f"{language}_{pattern.value}_{difficulty.value}_synthetic_{index}",
                    language=language,
                    pattern=pattern.value,
                    difficulty=difficulty.value,
                    prompt=parts['problem'],
                    solution=parts['solution'],
                    explanation=parts.get('explanation'),
                    tags=[pattern.value, difficulty.value, 'synthetic']
                )
        except Exception as e:
            print(f"Error parsing generated example: {e}")
        
        return None
    
    def generate_bug_repair_pairs(self,
                                 examples: List[TrainingExample],
                                 bugs_per_example: int = 3) -> List[tuple]:
        """
        Generate (buggy code, fixed code) pairs for training
        
        Args:
            examples: Original correct examples
            bugs_per_example: Number of buggy versions per example
        
        Returns:
            List of (buggy_code, fixed_code, bug_type) tuples
        """
        bug_patterns = {
            "python": [
                ("off_by_one", lambda code: code.replace("range(len(", "range(len( + 1")),
                ("missing_return", lambda code: code.replace("return ", "")),
                ("wrong_operator", lambda code: code.replace("==", "=")),
                ("indentation", lambda code: code.replace("    ", "  ")),
            ],
            "javascript": [
                ("missing_semicolon", lambda code: code.replace(";", "")),
                ("wrong_comparison", lambda code: code.replace("===", "==")),
                ("missing_return", lambda code: code.replace("return ", "")),
            ],
        }
        
        pairs = []
        
        for example in examples:
            lang_bugs = bug_patterns.get(example.language, [])
            
            for _ in range(min(bugs_per_example, len(lang_bugs))):
                bug_type, bug_injector = random.choice(lang_bugs)
                
                try:
                    buggy_code = bug_injector(example.solution)
                    if buggy_code != example.solution:
                        pairs.append((buggy_code, example.solution, bug_type))
                except Exception:
                    continue
        
        return pairs
    
    def generate_optimization_pairs(self,
                                   examples: List[TrainingExample]) -> List[tuple]:
        """
        Generate (inefficient code, optimized code) pairs
        
        Args:
            examples: Original examples
        
        Returns:
            List of (inefficient, optimized, optimization_type) tuples
        """
        # This would use the model to generate optimized versions
        # Simplified implementation here
        return []
    
    def save(self, examples: List[TrainingExample], output_path: str, format: str = "jsonl"):
        """
        Save training examples to file
        
        Args:
            examples: Examples to save
            output_path: Output file path
            format: 'jsonl' or 'json'
        """
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        if format == "jsonl":
            with open(output_path, 'w') as f:
                for example in examples:
                    f.write(json.dumps(asdict(example)) + '\n')
        else:
            with open(output_path, 'w') as f:
                json.dump([asdict(ex) for ex in examples], f, indent=2)
    
    def load(self, input_path: str) -> List[TrainingExample]:
        """Load training examples from file"""
        examples = []
        
        with open(input_path, 'r') as f:
            if input_path.endswith('.jsonl'):
                for line in f:
                    data = json.loads(line)
                    examples.append(TrainingExample(**data))
            else:
                data = json.load(f)
                examples = [TrainingExample(**item) for item in data]
        
        return examples
    
    def create_curriculum(self,
                         examples: List[TrainingExample]) -> List[List[TrainingExample]]:
        """
        Create a curriculum learning schedule
        
        Orders examples from easy to hard for progressive learning
        
        Returns:
            List of example batches in order of increasing difficulty
        """
        difficulty_order = [
            DifficultyLevel.BEGINNER,
            DifficultyLevel.INTERMEDIATE,
            DifficultyLevel.ADVANCED,
            DifficultyLevel.EXPERT,
        ]
        
        curriculum = []
        
        for difficulty in difficulty_order:
            batch = [ex for ex in examples if ex.difficulty == difficulty.value]
            if batch:
                curriculum.append(batch)
        
        return curriculum
