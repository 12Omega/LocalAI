"""Prompt injector for steering system.

This module takes matched steering rules and injects them into prompts
in a formatted, organized way.
"""

import logging
from typing import List, Optional

from .models import RuleMatch, RulePriority, SteeringResult


class SteeringInjector:
    """Injects steering rules into prompts.
    
    Takes matched rules and formats them into instructions that can be
    prepended or appended to prompts sent to the LLM.
    """
    
    def __init__(
        self,
        logger: Optional[logging.Logger] = None,
        max_instructions_length: int = 4000
    ):
        """Initialize injector.
        
        Args:
            logger: Optional logger
            max_instructions_length: Maximum length of injected instructions
        """
        self.logger = logger or logging.getLogger(__name__)
        self.max_instructions_length = max_instructions_length
    
    def inject_rules(
        self,
        matches: List[RuleMatch],
        deduplicate: bool = True,
        group_by_priority: bool = True
    ) -> str:
        """Convert matched rules into formatted instructions.
        
        Args:
            matches: List of matched rules
            deduplicate: Remove duplicate instructions
            group_by_priority: Group by priority level
            
        Returns:
            Formatted instructions string
        """
        if not matches:
            return ""
        
        # Deduplicate if requested
        if deduplicate:
            matches = self._deduplicate_instructions(matches)
        
        # Build instructions
        if group_by_priority:
            instructions = self._build_grouped_instructions(matches)
        else:
            instructions = self._build_flat_instructions(matches)
        
        # Truncate if too long
        if len(instructions) > self.max_instructions_length:
            self.logger.warning(
                f"Instructions truncated from {len(instructions)} to {self.max_instructions_length} chars"
            )
            instructions = instructions[:self.max_instructions_length] + "\n... (truncated)"
        
        return instructions
    
    def _build_grouped_instructions(self, matches: List[RuleMatch]) -> str:
        """Build instructions grouped by priority."""
        lines = [
            "# Project Steering Rules",
            "",
            "The following project-specific rules and conventions apply:",
            ""
        ]
        
        # Group by priority
        by_priority = {
            RulePriority.CRITICAL: [],
            RulePriority.HIGH: [],
            RulePriority.MEDIUM: [],
            RulePriority.LOW: []
        }
        
        for match in matches:
            by_priority[match.rule.priority].append(match)
        
        # Add critical rules first
        if by_priority[RulePriority.CRITICAL]:
            lines.append("## ⚠️ CRITICAL RULES (Must Follow)")
            lines.append("")
            for match in by_priority[RulePriority.CRITICAL]:
                lines.append(f"### {match.rule.name}")
                lines.append(match.rule.instructions)
                lines.append("")
        
        # Add high priority rules
        if by_priority[RulePriority.HIGH]:
            lines.append("## 🔴 HIGH PRIORITY RULES")
            lines.append("")
            for match in by_priority[RulePriority.HIGH]:
                lines.append(f"### {match.rule.name}")
                lines.append(match.rule.instructions)
                lines.append("")
        
        # Add medium priority rules
        if by_priority[RulePriority.MEDIUM]:
            lines.append("## 🟡 STANDARD CONVENTIONS")
            lines.append("")
            for match in by_priority[RulePriority.MEDIUM]:
                lines.append(f"### {match.rule.name}")
                lines.append(match.rule.instructions)
                lines.append("")
        
        # Add low priority suggestions
        if by_priority[RulePriority.LOW]:
            lines.append("## 🟢 SUGGESTIONS (Optional)")
            lines.append("")
            for match in by_priority[RulePriority.LOW]:
                lines.append(f"### {match.rule.name}")
                lines.append(match.rule.instructions)
                lines.append("")
        
        lines.append("---")
        lines.append("")
        
        return "\n".join(lines)
    
    def _build_flat_instructions(self, matches: List[RuleMatch]) -> str:
        """Build instructions as a flat list."""
        lines = [
            "# Project Conventions",
            "",
            "Follow these project-specific rules:",
            ""
        ]
        
        for i, match in enumerate(matches, 1):
            lines.append(f"{i}. **{match.rule.name}** ({match.rule.priority.value})")
            lines.append(match.rule.instructions)
            lines.append("")
        
        return "\n".join(lines)
    
    def _deduplicate_instructions(
        self,
        matches: List[RuleMatch]
    ) -> List[RuleMatch]:
        """Remove matches with duplicate instructions.
        
        If two rules have very similar instructions, keep only the
        higher priority one.
        """
        seen_instructions = {}
        deduplicated = []
        
        for match in matches:
            # Use first 200 chars as key for similarity check
            key = match.rule.instructions[:200].strip().lower()
            
            if key not in seen_instructions:
                seen_instructions[key] = match
                deduplicated.append(match)
            else:
                # Keep the higher priority one
                existing = seen_instructions[key]
                if match.rule.priority.value > existing.rule.priority.value:
                    # Replace with higher priority
                    deduplicated.remove(existing)
                    deduplicated.append(match)
                    seen_instructions[key] = match
        
        return deduplicated
    
    def create_steering_result(
        self,
        matches: List[RuleMatch],
        total_rules_checked: int,
        execution_time_ms: float,
        deduplicate: bool = True,
        group_by_priority: bool = True
    ) -> SteeringResult:
        """Create a complete steering result.
        
        Args:
            matches: Matched rules
            total_rules_checked: Total number of rules evaluated
            execution_time_ms: Time taken to match rules
            deduplicate: Deduplicate instructions
            group_by_priority: Group by priority
            
        Returns:
            SteeringResult with all information
        """
        instructions = self.inject_rules(
            matches,
            deduplicate=deduplicate,
            group_by_priority=group_by_priority
        )
        
        return SteeringResult(
            matched_rules=matches,
            injected_instructions=instructions,
            total_rules_checked=total_rules_checked,
            total_rules_matched=len(matches),
            execution_time_ms=execution_time_ms
        )
    
    def format_for_system_prompt(
        self,
        instructions: str,
        position: str = "prepend"
    ) -> str:
        """Format instructions for injection into system prompt.
        
        Args:
            instructions: Formatted instructions
            position: Where to inject ("prepend" or "append")
            
        Returns:
            Formatted instructions ready for injection
        """
        if not instructions:
            return ""
        
        if position == "prepend":
            return f"{instructions}\n\n---\n\n"
        else:  # append
            return f"\n\n---\n\n{instructions}"
    
    def format_for_user_prompt(
        self,
        instructions: str,
        original_prompt: str
    ) -> str:
        """Format instructions and merge with user prompt.
        
        Args:
            instructions: Formatted steering instructions
            original_prompt: User's original prompt
            
        Returns:
            Combined prompt
        """
        if not instructions:
            return original_prompt
        
        return f"{instructions}\n\n# User Request\n\n{original_prompt}"
    
    def summarize_rules(self, matches: List[RuleMatch]) -> str:
        """Create a brief summary of applied rules.
        
        Args:
            matches: Matched rules
            
        Returns:
            One-line summary
        """
        if not matches:
            return "No steering rules applied"
        
        by_priority = {
            RulePriority.CRITICAL: 0,
            RulePriority.HIGH: 0,
            RulePriority.MEDIUM: 0,
            RulePriority.LOW: 0
        }
        
        for match in matches:
            by_priority[match.rule.priority] += 1
        
        parts = []
        if by_priority[RulePriority.CRITICAL]:
            parts.append(f"{by_priority[RulePriority.CRITICAL]} critical")
        if by_priority[RulePriority.HIGH]:
            parts.append(f"{by_priority[RulePriority.HIGH]} high")
        if by_priority[RulePriority.MEDIUM]:
            parts.append(f"{by_priority[RulePriority.MEDIUM]} medium")
        if by_priority[RulePriority.LOW]:
            parts.append(f"{by_priority[RulePriority.LOW]} low")
        
        return f"Applied {len(matches)} steering rules: {', '.join(parts)}"
