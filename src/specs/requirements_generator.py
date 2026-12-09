"""Requirements generator for spec-driven development.

This module generates structured requirements from natural language prompts
using EARS (Easy Approach to Requirements Syntax) notation.
"""

import logging
import json
from typing import List, Dict, Any, Optional

from src.core.llm_interface import LocalLLMInterface
from src.specs.models import Requirement, RequirementType
from src.context.context_manager import ContextManager


class RequirementsGenerator:
    """Generates structured requirements from user prompts.
    
    Uses the LLM to analyze a user's feature request and generate
    formal requirements following EARS notation with:
    - Clear, testable requirement statements
    - Rationale for each requirement
    - Acceptance criteria
    - Priority levels
    - Dependencies between requirements
    """
    
    REQUIREMENTS_SYSTEM_PROMPT = """You are a requirements engineer specializing in EARS notation.

Your task is to analyze feature requests and generate structured, testable requirements.

EARS (Easy Approach to Requirements Syntax) templates:
1. Ubiquitous: "The system shall <action>"
2. Event-driven: "When <trigger> the system shall <action>"
3. State-driven: "While <state> the system shall <action>"
4. Optional: "Where <feature is included> the system shall <action>"
5. Unwanted: "If <unwanted condition> the system shall <action>"

Each requirement must:
- Be clear and unambiguous
- Be testable and verifiable
- Have specific acceptance criteria
- Include rationale (why it's needed)
- Have appropriate priority (critical, high, medium, low)

Output requirements as JSON in this format:
{
    "requirements": [
        {
            "id": "REQ-001",
            "type": "functional|non_functional|ubiquitous|event_driven|state_driven|optional|unwanted",
            "description": "clear requirement statement",
            "rationale": "why this is needed",
            "acceptance_criteria": ["criterion 1", "criterion 2"],
            "priority": "critical|high|medium|low",
            "tags": ["category", "domain"],
            "dependencies": ["REQ-XXX"]
        }
    ]
}

Focus on:
- Functional requirements (what the system does)
- Non-functional requirements (quality attributes)
- Clear acceptance criteria for testing
- Appropriate categorization and dependencies
"""
    
    def __init__(
        self,
        llm_interface: LocalLLMInterface,
        context_manager: Optional[ContextManager] = None,
        logger: Optional[logging.Logger] = None
    ):
        """Initialize requirements generator.
        
        Args:
            llm_interface: Interface to local LLM
            context_manager: Optional context manager for project awareness
            logger: Optional logger
        """
        self.llm = llm_interface
        self.context_manager = context_manager
        self.logger = logger or logging.getLogger(__name__)
    
    def generate_requirements(
        self,
        feature_description: str,
        project_context: Optional[str] = None,
        existing_requirements: Optional[List[Requirement]] = None
    ) -> List[Requirement]:
        """Generate requirements from a feature description.
        
        Args:
            feature_description: Natural language description of the feature
            project_context: Optional context about the project
            existing_requirements: Optional list of existing requirements to consider
            
        Returns:
            List of generated requirements
        """
        self.logger.info(f"Generating requirements for: {feature_description[:100]}...")
        
        # Build the prompt
        prompt = self._build_prompt(
            feature_description,
            project_context,
            existing_requirements
        )
        
        # Get LLM response
        try:
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=self.REQUIREMENTS_SYSTEM_PROMPT,
                temperature=0.3,  # Lower temperature for more structured output
                max_tokens=4000
            )
            
            # Parse requirements from response
            requirements = self._parse_requirements(response.content)
            
            self.logger.info(f"Generated {len(requirements)} requirements")
            return requirements
            
        except Exception as e:
            self.logger.error(f"Failed to generate requirements: {e}")
            # Return fallback minimal requirement
            return [self._create_fallback_requirement(feature_description)]
    
    def _build_prompt(
        self,
        feature_description: str,
        project_context: Optional[str],
        existing_requirements: Optional[List[Requirement]]
    ) -> str:
        """Build the requirements generation prompt."""
        prompt_parts = [
            "Generate structured requirements for the following feature request:",
            "",
            f"Feature Request: {feature_description}",
            "",
        ]
        
        if project_context:
            prompt_parts.extend([
                "Project Context:",
                project_context,
                "",
            ])
        
        if existing_requirements:
            prompt_parts.extend([
                "Existing Requirements (for context and dependencies):",
            ])
            for req in existing_requirements[:10]:  # Limit to avoid token overflow
                prompt_parts.append(f"- {req.id}: {req.description}")
            prompt_parts.append("")
        
        prompt_parts.extend([
            "Please generate comprehensive requirements including:",
            "1. Functional requirements (what the system must do)",
            "2. Non-functional requirements (performance, security, usability)",
            "3. Clear acceptance criteria for each requirement",
            "4. Dependencies between requirements",
            "",
            "Output the requirements as valid JSON following the specified format.",
        ])
        
        return "\n".join(prompt_parts)
    
    def _parse_requirements(self, llm_output: str) -> List[Requirement]:
        """Parse requirements from LLM JSON output.
        
        Args:
            llm_output: Raw LLM response text
            
        Returns:
            List of parsed Requirement objects
        """
        try:
            # Try to extract JSON from the response
            json_str = self._extract_json(llm_output)
            data = json.loads(json_str)
            
            if 'requirements' not in data:
                self.logger.warning("No 'requirements' key in LLM output")
                return []
            
            requirements = []
            for req_data in data['requirements']:
                try:
                    req = Requirement(
                        id=req_data.get('id', f"REQ-{len(requirements)+1:03d}"),
                        type=self._parse_requirement_type(req_data.get('type', 'functional')),
                        description=req_data['description'],
                        rationale=req_data.get('rationale', ''),
                        acceptance_criteria=req_data.get('acceptance_criteria', []),
                        priority=req_data.get('priority', 'medium'),
                        tags=req_data.get('tags', []),
                        dependencies=req_data.get('dependencies', []),
                        source='llm_generated'
                    )
                    requirements.append(req)
                except Exception as e:
                    self.logger.warning(f"Failed to parse requirement: {e}")
                    continue
            
            return requirements
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Failed to parse JSON from LLM output: {e}")
            self.logger.debug(f"LLM output was: {llm_output[:500]}")
            return []
    
    def _extract_json(self, text: str) -> str:
        """Extract JSON from text that might have surrounding content."""
        # Try to find JSON block
        start = text.find('{')
        end = text.rfind('}')
        
        if start == -1 or end == -1:
            raise ValueError("No JSON object found in text")
        
        return text[start:end+1]
    
    def _parse_requirement_type(self, type_str: str) -> RequirementType:
        """Parse requirement type from string."""
        type_map = {
            'functional': RequirementType.FUNCTIONAL,
            'non_functional': RequirementType.NON_FUNCTIONAL,
            'ubiquitous': RequirementType.UBIQUITOUS,
            'event_driven': RequirementType.EVENT_DRIVEN,
            'state_driven': RequirementType.STATE_DRIVEN,
            'optional': RequirementType.OPTIONAL,
            'unwanted': RequirementType.UNWANTED,
        }
        return type_map.get(type_str.lower(), RequirementType.FUNCTIONAL)
    
    def _create_fallback_requirement(self, feature_description: str) -> Requirement:
        """Create a fallback requirement if generation fails."""
        return Requirement(
            id="REQ-001",
            type=RequirementType.FUNCTIONAL,
            description=feature_description,
            rationale="Generated from user request",
            acceptance_criteria=["Feature works as described"],
            priority="medium",
            source="fallback"
        )
    
    def refine_requirements(
        self,
        requirements: List[Requirement],
        feedback: str
    ) -> List[Requirement]:
        """Refine existing requirements based on feedback.
        
        Args:
            requirements: Existing requirements to refine
            feedback: User feedback about the requirements
            
        Returns:
            Refined list of requirements
        """
        self.logger.info(f"Refining {len(requirements)} requirements based on feedback")
        
        prompt = self._build_refinement_prompt(requirements, feedback)
        
        try:
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=self.REQUIREMENTS_SYSTEM_PROMPT,
                temperature=0.3,
                max_tokens=4000
            )
            
            refined = self._parse_requirements(response.content)
            self.logger.info(f"Refined to {len(refined)} requirements")
            return refined
            
        except Exception as e:
            self.logger.error(f"Failed to refine requirements: {e}")
            return requirements  # Return original on failure
    
    def _build_refinement_prompt(
        self,
        requirements: List[Requirement],
        feedback: str
    ) -> str:
        """Build prompt for refining requirements."""
        prompt_parts = [
            "Refine the following requirements based on user feedback:",
            "",
            "Current Requirements:",
        ]
        
        for req in requirements:
            prompt_parts.append(f"- {req.id}: {req.description}")
        
        prompt_parts.extend([
            "",
            f"User Feedback: {feedback}",
            "",
            "Please update the requirements to address the feedback.",
            "Output the refined requirements as valid JSON.",
        ])
        
        return "\n".join(prompt_parts)
    
    def validate_requirements(
        self,
        requirements: List[Requirement]
    ) -> Dict[str, Any]:
        """Validate requirements for quality and completeness.
        
        Args:
            requirements: Requirements to validate
            
        Returns:
            Validation report with issues and suggestions
        """
        issues = []
        warnings = []
        
        for req in requirements:
            # Check for empty or vague descriptions
            if len(req.description.split()) < 5:
                issues.append(f"{req.id}: Description too vague or short")
            
            # Check for acceptance criteria
            if not req.acceptance_criteria:
                warnings.append(f"{req.id}: No acceptance criteria defined")
            
            # Check for rationale
            if not req.rationale:
                warnings.append(f"{req.id}: No rationale provided")
            
            # Check for circular dependencies
            if req.id in req.dependencies:
                issues.append(f"{req.id}: Circular dependency on itself")
        
        # Check for broken dependency references
        req_ids = {req.id for req in requirements}
        for req in requirements:
            for dep in req.dependencies:
                if dep not in req_ids:
                    issues.append(f"{req.id}: References non-existent requirement {dep}")
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'warnings': warnings,
            'total_requirements': len(requirements),
            'requirements_with_criteria': len([r for r in requirements if r.acceptance_criteria]),
        }
