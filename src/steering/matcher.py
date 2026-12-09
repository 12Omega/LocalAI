"""Rule matcher for steering system.

This module matches steering rules against contexts to determine
which rules should be applied to a given situation.
"""

import re
import logging
from typing import List, Optional
from datetime import datetime

from .models import (
    SteeringRule,
    SteeringContext,
    RuleMatch,
    MatchCondition,
    RulePriority
)


class SteeringMatcher:
    """Matches steering rules against contexts.
    
    The matcher evaluates which steering rules apply to a given context
    (e.g., a task being executed) and returns them sorted by priority
    and confidence.
    """
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        """Initialize matcher.
        
        Args:
            logger: Optional logger
        """
        self.logger = logger or logging.getLogger(__name__)
    
    def match_rules(
        self,
        rules: List[SteeringRule],
        context: SteeringContext
    ) -> List[RuleMatch]:
        """Match rules against a context.
        
        Args:
            rules: List of available steering rules
            context: Current context to match against
            
        Returns:
            List of matched rules, sorted by priority and confidence
        """
        start_time = datetime.now()
        matches = []
        
        for rule in rules:
            if not rule.enabled:
                continue
            
            match = self._evaluate_rule(rule, context)
            if match:
                matches.append(match)
        
        # Sort by priority (highest first), then confidence
        matches.sort(reverse=True)
        
        elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000
        self.logger.debug(
            f"Matched {len(matches)} rules out of {len(rules)} "
            f"in {elapsed_ms:.2f}ms"
        )
        
        return matches
    
    def _evaluate_rule(
        self,
        rule: SteeringRule,
        context: SteeringContext
    ) -> Optional[RuleMatch]:
        """Evaluate if a single rule matches the context.
        
        Args:
            rule: Rule to evaluate
            context: Context to match against
            
        Returns:
            RuleMatch if matched, None otherwise
        """
        # Quick check using rule's built-in matcher
        if not rule.matches_context(context):
            return None
        
        # Calculate confidence and determine what matched
        confidence, matched_by, matched_value = self._calculate_confidence(rule, context)
        
        if confidence > 0:
            return RuleMatch(
                rule=rule,
                confidence=confidence,
                matched_by=matched_by,
                matched_value=matched_value
            )
        
        return None
    
    def _calculate_confidence(
        self,
        rule: SteeringRule,
        context: SteeringContext
    ) -> tuple[float, str, Optional[str]]:
        """Calculate confidence score for a rule match.
        
        Returns:
            Tuple of (confidence, matched_by, matched_value)
            - confidence: 0.0 to 1.0
            - matched_by: What triggered the match
            - matched_value: Specific value that matched
        """
        # Always rules have base confidence
        if rule.condition == MatchCondition.ALWAYS:
            return (0.5, "always", None)
        
        # File pattern matching
        if rule.condition == MatchCondition.FILE_PATTERN and rule.pattern:
            for file_path in context.files:
                if re.search(rule.pattern, file_path):
                    # Higher confidence for more specific patterns
                    specificity = len(rule.pattern) / 100.0
                    confidence = min(0.7 + specificity, 1.0)
                    return (confidence, "file_pattern", file_path)
        
        # File type matching
        if rule.condition == MatchCondition.FILE_TYPE and rule.file_types:
            for file_path in context.files:
                for ext in rule.file_types:
                    if file_path.endswith(ext):
                        return (0.8, "file_type", ext)
        
        # Keyword matching
        if rule.condition == MatchCondition.KEYWORD and rule.keywords:
            if context.prompt:
                prompt_lower = context.prompt.lower()
                matched_keywords = [
                    kw for kw in rule.keywords
                    if kw.lower() in prompt_lower
                ]
                if matched_keywords:
                    # More keywords = higher confidence
                    confidence = min(0.6 + (len(matched_keywords) * 0.1), 1.0)
                    return (confidence, "keyword", ", ".join(matched_keywords))
        
        # Context matching (task type, language, etc.)
        if rule.condition == MatchCondition.CONTEXT:
            confidence = 0.6
            matched_by = []
            
            if rule.task_types and context.task_type in rule.task_types:
                confidence += 0.1
                matched_by.append(f"task_type={context.task_type}")
            
            if context.language and context.language in str(rule.instructions).lower():
                confidence += 0.05
                matched_by.append(f"language={context.language}")
            
            if context.framework and context.framework in str(rule.instructions).lower():
                confidence += 0.05
                matched_by.append(f"framework={context.framework}")
            
            if matched_by:
                return (min(confidence, 1.0), "context", ", ".join(matched_by))
        
        return (0.0, "none", None)
    
    def filter_by_priority(
        self,
        matches: List[RuleMatch],
        min_priority: RulePriority = RulePriority.LOW
    ) -> List[RuleMatch]:
        """Filter matches by minimum priority.
        
        Args:
            matches: List of rule matches
            min_priority: Minimum priority to include
            
        Returns:
            Filtered list of matches
        """
        priority_order = {
            RulePriority.LOW: 1,
            RulePriority.MEDIUM: 2,
            RulePriority.HIGH: 3,
            RulePriority.CRITICAL: 4
        }
        
        min_value = priority_order[min_priority]
        
        return [
            m for m in matches
            if priority_order[m.rule.priority] >= min_value
        ]
    
    def filter_by_confidence(
        self,
        matches: List[RuleMatch],
        min_confidence: float = 0.5
    ) -> List[RuleMatch]:
        """Filter matches by minimum confidence.
        
        Args:
            matches: List of rule matches
            min_confidence: Minimum confidence (0.0 to 1.0)
            
        Returns:
            Filtered list of matches
        """
        return [m for m in matches if m.confidence >= min_confidence]
    
    def deduplicate_matches(
        self,
        matches: List[RuleMatch]
    ) -> List[RuleMatch]:
        """Remove duplicate or redundant rule matches.
        
        If multiple rules have the same ID or very similar instructions,
        keep only the highest priority/confidence one.
        
        Args:
            matches: List of rule matches
            
        Returns:
            Deduplicated list of matches
        """
        seen_ids = set()
        deduplicated = []
        
        # Already sorted by priority and confidence
        for match in matches:
            if match.rule.id not in seen_ids:
                seen_ids.add(match.rule.id)
                deduplicated.append(match)
        
        return deduplicated
    
    def group_by_priority(
        self,
        matches: List[RuleMatch]
    ) -> dict[RulePriority, List[RuleMatch]]:
        """Group matches by priority level.
        
        Args:
            matches: List of rule matches
            
        Returns:
            Dictionary mapping priority to list of matches
        """
        groups = {
            RulePriority.CRITICAL: [],
            RulePriority.HIGH: [],
            RulePriority.MEDIUM: [],
            RulePriority.LOW: []
        }
        
        for match in matches:
            groups[match.rule.priority].append(match)
        
        return groups
    
    def explain_match(self, match: RuleMatch) -> str:
        """Generate human-readable explanation of why a rule matched.
        
        Args:
            match: Rule match to explain
            
        Returns:
            Human-readable explanation string
        """
        rule = match.rule
        
        parts = [
            f"Rule '{rule.name}' matched",
            f"(priority: {rule.priority.value}, confidence: {match.confidence:.2f})"
        ]
        
        if match.matched_by == "always":
            parts.append("because it always applies")
        elif match.matched_by == "file_pattern":
            parts.append(f"because file '{match.matched_value}' matches pattern '{rule.pattern}'")
        elif match.matched_by == "file_type":
            parts.append(f"because file type '{match.matched_value}' is in rule's file types")
        elif match.matched_by == "keyword":
            parts.append(f"because keywords '{match.matched_value}' were found in prompt")
        elif match.matched_by == "context":
            parts.append(f"because context matches: {match.matched_value}")
        
        return " ".join(parts)
    
    def get_statistics(
        self,
        rules: List[SteeringRule],
        matches: List[RuleMatch]
    ) -> dict:
        """Get statistics about rule matching.
        
        Args:
            rules: All available rules
            matches: Matched rules
            
        Returns:
            Dictionary with statistics
        """
        priority_groups = self.group_by_priority(matches)
        
        return {
            'total_rules': len(rules),
            'enabled_rules': len([r for r in rules if r.enabled]),
            'matched_rules': len(matches),
            'match_rate': len(matches) / max(len(rules), 1),
            'by_priority': {
                priority.value: len(matches_list)
                for priority, matches_list in priority_groups.items()
            },
            'by_condition': self._count_by_condition(matches),
            'average_confidence': sum(m.confidence for m in matches) / max(len(matches), 1)
        }
    
    def _count_by_condition(self, matches: List[RuleMatch]) -> dict:
        """Count matches by what condition triggered them."""
        counts = {}
        for match in matches:
            matched_by = match.matched_by
            counts[matched_by] = counts.get(matched_by, 0) + 1
        return counts
