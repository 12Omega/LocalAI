"""
Code Generation Metrics

Implements various metrics for evaluating code generation quality:
- Pass@k: Functional correctness
- CodeBLEU: Semantic similarity
- Syntax accuracy
- Execution metrics
"""

import math
from typing import List, Dict
from collections import Counter


def calculate_pass_at_k(n: int, c: int, k: int) -> float:
    """
    Calculate pass@k metric
    
    Args:
        n: Total number of samples generated
        c: Number of correct samples
        k: Number of samples to consider
    
    Returns:
        Pass@k score (0-1)
    
    Formula: 1 - C(n-c, k) / C(n, k)
    where C(a,b) is the binomial coefficient "a choose b"
    """
    if n < k:
        return 0.0
    
    if c >= k:
        return 1.0
    
    # Calculate using logarithms to avoid overflow
    def log_comb(n, k):
        if k > n or k < 0:
            return float('-inf')
        if k == 0 or k == n:
            return 0.0
        
        result = 0.0
        for i in range(min(k, n - k)):
            result += math.log(n - i) - math.log(i + 1)
        return result
    
    log_prob = log_comb(n - c, k) - log_comb(n, k)
    return 1.0 - math.exp(log_prob)


class CodeBLEU:
    """
    CodeBLEU metric for code similarity
    
    Combines:
    - BLEU (n-gram overlap)
    - Weighted n-gram matches
    - Syntax matching (AST-based)
    - Dataflow matching
    """
    
    def __init__(self, 
                 weights: tuple = (0.25, 0.25, 0.25, 0.25),
                 max_ngram: int = 4):
        """
        Args:
            weights: (bleu, syntax, dataflow, keywords)
            max_ngram: Maximum n-gram size for BLEU
        """
        self.weights = weights
        self.max_ngram = max_ngram
    
    def calculate(self, 
                 reference: str, 
                 hypothesis: str,
                 language: str = "python") -> float:
        """
        Calculate CodeBLEU score
        
        Args:
            reference: Reference (correct) code
            hypothesis: Generated code
            language: Programming language
        
        Returns:
            CodeBLEU score (0-1)
        """
        # Tokenize code
        ref_tokens = self._tokenize(reference, language)
        hyp_tokens = self._tokenize(hypothesis, language)
        
        # Calculate components
        bleu_score = self._calculate_bleu(ref_tokens, hyp_tokens)
        syntax_score = self._calculate_syntax_match(reference, hypothesis, language)
        dataflow_score = self._calculate_dataflow_match(reference, hypothesis, language)
        keyword_score = self._calculate_keyword_match(ref_tokens, hyp_tokens, language)
        
        # Weighted combination
        codebleu = (
            self.weights[0] * bleu_score +
            self.weights[1] * syntax_score +
            self.weights[2] * dataflow_score +
            self.weights[3] * keyword_score
        )
        
        return codebleu
    
    def _tokenize(self, code: str, language: str) -> List[str]:
        """Tokenize code into tokens"""
        # Simple whitespace and symbol-based tokenization
        # In production, use language-specific lexers
        import re
        tokens = re.findall(r'\w+|[^\w\s]', code)
        return tokens
    
    def _calculate_bleu(self, ref_tokens: List[str], hyp_tokens: List[str]) -> float:
        """Calculate BLEU score"""
        if not hyp_tokens:
            return 0.0
        
        # Calculate precision for each n-gram size
        precisions = []
        
        for n in range(1, self.max_ngram + 1):
            ref_ngrams = Counter(self._get_ngrams(ref_tokens, n))
            hyp_ngrams = Counter(self._get_ngrams(hyp_tokens, n))
            
            matches = sum(min(hyp_ngrams[ng], ref_ngrams[ng]) for ng in hyp_ngrams)
            total = sum(hyp_ngrams.values())
            
            if total == 0:
                precisions.append(0.0)
            else:
                precisions.append(matches / total)
        
        # Geometric mean of precisions
        if all(p > 0 for p in precisions):
            bleu = math.exp(sum(math.log(p) for p in precisions) / len(precisions))
        else:
            bleu = 0.0
        
        # Brevity penalty
        bp = self._brevity_penalty(len(ref_tokens), len(hyp_tokens))
        
        return bp * bleu
    
    def _get_ngrams(self, tokens: List[str], n: int) -> List[tuple]:
        """Extract n-grams from token list"""
        return [tuple(tokens[i:i+n]) for i in range(len(tokens) - n + 1)]
    
    def _brevity_penalty(self, ref_len: int, hyp_len: int) -> float:
        """Calculate brevity penalty"""
        if hyp_len >= ref_len:
            return 1.0
        return math.exp(1 - ref_len / hyp_len) if hyp_len > 0 else 0.0
    
    def _calculate_syntax_match(self, ref: str, hyp: str, language: str) -> float:
        """Calculate syntax tree matching score"""
        # Simplified implementation
        # In production, use AST comparison
        
        try:
            if language == "python":
                import ast
                ref_tree = ast.parse(ref)
                hyp_tree = ast.parse(hyp)
                # Compare tree structures (simplified)
                return self._compare_ast_trees(ref_tree, hyp_tree)
        except:
            return 0.0
        
        return 0.5  # Fallback
    
    def _compare_ast_trees(self, tree1, tree2) -> float:
        """Compare two AST trees"""
        # Simplified comparison - counts matching node types
        nodes1 = [node.__class__.__name__ for node in ast.walk(tree1)]
        nodes2 = [node.__class__.__name__ for node in ast.walk(tree2)]
        
        common = set(nodes1) & set(nodes2)
        if not nodes1 and not nodes2:
            return 1.0
        
        return len(common) / max(len(set(nodes1)), len(set(nodes2)))
    
    def _calculate_dataflow_match(self, ref: str, hyp: str, language: str) -> float:
        """Calculate dataflow matching score"""
        # Simplified implementation
        # In production, analyze variable dependencies
        return 0.5  # Placeholder
    
    def _calculate_keyword_match(self, ref_tokens: List[str], hyp_tokens: List[str], language: str) -> float:
        """Calculate keyword matching score"""
        keywords = {
            "python": {"def", "class", "if", "else", "for", "while", "return", "import", "from"},
            "javascript": {"function", "const", "let", "var", "if", "else", "for", "while", "return"},
            "java": {"class", "public", "private", "void", "if", "else", "for", "while", "return"},
        }
        
        lang_keywords = keywords.get(language, set())
        
        ref_kw = [t for t in ref_tokens if t in lang_keywords]
        hyp_kw = [t for t in hyp_tokens if t in lang_keywords]
        
        if not ref_kw:
            return 1.0 if not hyp_kw else 0.0
        
        common = set(ref_kw) & set(hyp_kw)
        return len(common) / len(set(ref_kw))


def calculate_edit_distance(str1: str, str2: str) -> int:
    """Calculate Levenshtein edit distance between two strings"""
    m, n = len(str1), len(str2)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    
    for i in range(m + 1):
        dp[i][0] = i
    for j in range(n + 1):
        dp[0][j] = j
    
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if str1[i-1] == str2[j-1]:
                dp[i][j] = dp[i-1][j-1]
            else:
                dp[i][j] = 1 + min(dp[i-1][j], dp[i][j-1], dp[i-1][j-1])
    
    return dp[m][n]


def calculate_code_similarity(code1: str, code2: str) -> float:
    """
    Calculate simple code similarity (0-1)
    Based on normalized edit distance
    """
    distance = calculate_edit_distance(code1, code2)
    max_len = max(len(code1), len(code2))
    
    if max_len == 0:
        return 1.0
    
    return 1.0 - (distance / max_len)


class ExecutionMetrics:
    """Metrics related to code execution"""
    
    @staticmethod
    def calculate_time_complexity_score(code: str, language: str) -> str:
        """
        Estimate time complexity of code
        Returns: O(1), O(log n), O(n), O(n log n), O(n^2), etc.
        """
        # Simplified heuristic-based estimation
        # In production, use static analysis tools
        
        code_lower = code.lower()
        
        # Check for nested loops
        if language == "python":
            loop_keywords = ["for", "while"]
            loop_count = sum(code_lower.count(kw) for kw in loop_keywords)
            
            if loop_count >= 3:
                return "O(n^3) or worse"
            elif loop_count == 2:
                return "O(n^2)"
            elif loop_count == 1:
                if "sort" in code_lower:
                    return "O(n log n)"
                return "O(n)"
            else:
                return "O(1) or O(log n)"
        
        return "Unknown"
    
    @staticmethod
    def estimate_space_complexity(code: str, language: str) -> str:
        """Estimate space complexity of code"""
        # Simplified heuristic
        code_lower = code.lower()
        
        if language == "python":
            if "recursion" in code_lower or code_lower.count("def ") > 1:
                return "O(n) or O(log n) stack space"
            elif any(keyword in code_lower for keyword in ["list", "dict", "set", "array"]):
                return "O(n) auxiliary space"
            else:
                return "O(1) space"
        
        return "Unknown"
