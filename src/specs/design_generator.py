"""Design document generator for spec-driven development.

This module generates technical design documents from requirements,
including architecture, components, data models, and APIs.
"""

import logging
import json
from typing import List, Dict, Any, Optional

from src.core.llm_interface import LocalLLMInterface
from src.specs.models import Requirement, DesignDocument, DesignSection
from src.context.context_manager import ContextManager


class DesignGenerator:
    """Generates technical design documents from requirements.
    
    Creates comprehensive design documents including:
    - Architecture overview and patterns
    - Component breakdown
    - Data models and schemas
    - API definitions
    - Technology stack decisions
    - Design rationale and tradeoffs
    """
    
    DESIGN_SYSTEM_PROMPT = """You are a software architect creating technical design documents.

Your task is to transform requirements into concrete technical designs.

A good design document includes:
1. **Architecture Overview**: High-level structure and patterns
2. **Components**: Modules, classes, functions to build
3. **Data Models**: Data structures, schemas, relationships
4. **APIs**: Interfaces, endpoints, contracts
5. **Technology Stack**: Languages, frameworks, libraries
6. **Design Decisions**: Key choices with rationale

Design principles:
- Follow existing project patterns and conventions
- Choose appropriate design patterns
- Consider scalability, maintainability, testability
- Make explicit tradeoff decisions
- Keep it practical and implementable

Output design as JSON in this format:
{
    "title": "Design: Feature Name",
    "overview": "High-level architecture summary",
    "architecture": "Detailed architecture description with patterns",
    "components": [
        {
            "name": "ComponentName",
            "type": "module|class|function|service",
            "description": "What it does",
            "responsibilities": ["responsibility 1", "responsibility 2"],
            "interfaces": ["Interface 1"],
            "dependencies": ["Component 2"]
        }
    ],
    "data_models": [
        {
            "name": "ModelName",
            "language": "python|typescript|etc",
            "description": "What this represents",
            "definition": "class ModelName:\\n    field1: str\\n    field2: int",
            "relationships": ["Related to Model2"]
        }
    ],
    "apis": [
        {
            "endpoint": "POST /api/resource",
            "description": "What it does",
            "request": "Request schema",
            "response": "Response schema",
            "errors": ["Error cases"]
        }
    ],
    "technologies": ["Technology 1", "Technology 2"],
    "design_decisions": [
        {
            "title": "Decision title",
            "decision": "What we decided",
            "rationale": "Why we made this choice",
            "alternatives": "What else we considered",
            "tradeoffs": "Pros and cons"
        }
    ]
}
"""
    
    def __init__(
        self,
        llm_interface: LocalLLMInterface,
        context_manager: Optional[ContextManager] = None,
        logger: Optional[logging.Logger] = None
    ):
        """Initialize design generator.
        
        Args:
            llm_interface: Interface to local LLM
            context_manager: Optional context manager for project awareness
            logger: Optional logger
        """
        self.llm = llm_interface
        self.context_manager = context_manager
        self.logger = logger or logging.getLogger(__name__)
    
    def generate_design(
        self,
        requirements: List[Requirement],
        project_context: Optional[str] = None,
        constraints: Optional[List[str]] = None
    ) -> DesignDocument:
        """Generate technical design from requirements.
        
        Args:
            requirements: List of requirements to design for
            project_context: Optional context about the project
            constraints: Optional design constraints
            
        Returns:
            Generated design document
        """
        self.logger.info(f"Generating design for {len(requirements)} requirements")
        
        # Build prompt
        prompt = self._build_design_prompt(requirements, project_context, constraints)
        
        try:
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=self.DESIGN_SYSTEM_PROMPT,
                temperature=0.4,  # Slightly higher for creative design
                max_tokens=6000
            )
            
            # Parse design from response
            design = self._parse_design(response.content)
            
            self.logger.info(f"Generated design: {design.title}")
            self.logger.info(f"  - {len(design.components)} components")
            self.logger.info(f"  - {len(design.data_models)} data models")
            self.logger.info(f"  - {len(design.apis)} APIs")
            
            return design
            
        except Exception as e:
            self.logger.error(f"Failed to generate design: {e}")
            return self._create_fallback_design(requirements)
    
    def _build_design_prompt(
        self,
        requirements: List[Requirement],
        project_context: Optional[str],
        constraints: Optional[List[str]]
    ) -> str:
        """Build the design generation prompt."""
        prompt_parts = [
            "Create a technical design document for the following requirements:",
            "",
            "Requirements:",
        ]
        
        for req in requirements:
            prompt_parts.append(f"- {req.id}: {req.description}")
            if req.acceptance_criteria:
                prompt_parts.append(f"  Acceptance: {', '.join(req.acceptance_criteria[:3])}")
        
        prompt_parts.append("")
        
        if project_context:
            prompt_parts.extend([
                "Project Context:",
                project_context,
                "",
            ])
        
        if constraints:
            prompt_parts.extend([
                "Design Constraints:",
            ])
            for constraint in constraints:
                prompt_parts.append(f"- {constraint}")
            prompt_parts.append("")
        
        # Get project info if context manager available
        if self.context_manager:
            try:
                project_info = self.context_manager.get_project_summary()
                prompt_parts.extend([
                    "Current Project Structure:",
                    f"Languages: {', '.join(project_info.get('languages', []))}",
                    f"Frameworks: {', '.join(project_info.get('frameworks', []))}",
                    "",
                ])
            except Exception as e:
                self.logger.debug(f"Could not get project context: {e}")
        
        prompt_parts.extend([
            "Please create a comprehensive technical design that:",
            "1. Follows existing project patterns and conventions",
            "2. Breaks down into implementable components",
            "3. Defines clear data models and APIs",
            "4. Explains key design decisions",
            "5. Is practical and testable",
            "",
            "Output the design as valid JSON following the specified format.",
        ])
        
        return "\n".join(prompt_parts)
    
    def _parse_design(self, llm_output: str) -> DesignDocument:
        """Parse design document from LLM JSON output."""
        try:
            json_str = self._extract_json(llm_output)
            data = json.loads(json_str)
            
            design = DesignDocument(
                title=data.get('title', 'Technical Design'),
                overview=data.get('overview', ''),
                architecture=data.get('architecture', ''),
                components=data.get('components', []),
                data_models=data.get('data_models', []),
                apis=data.get('apis', []),
                technologies=data.get('technologies', []),
                design_decisions=data.get('design_decisions', [])
            )
            
            return design
            
        except Exception as e:
            self.logger.error(f"Failed to parse design: {e}")
            self.logger.debug(f"LLM output was: {llm_output[:500]}")
            raise
    
    def _extract_json(self, text: str) -> str:
        """Extract JSON from text that might have surrounding content."""
        start = text.find('{')
        end = text.rfind('}')
        
        if start == -1 or end == -1:
            raise ValueError("No JSON object found in text")
        
        return text[start:end+1]
    
    def _create_fallback_design(self, requirements: List[Requirement]) -> DesignDocument:
        """Create a minimal fallback design if generation fails."""
        return DesignDocument(
            title="Design Document",
            overview="Design for implementing the specified requirements",
            architecture="To be determined based on requirements analysis",
            components=[
                {
                    "name": "Implementation",
                    "type": "module",
                    "description": f"Implements {len(requirements)} requirements",
                    "responsibilities": [req.description for req in requirements[:5]]
                }
            ],
            data_models=[],
            apis=[],
            technologies=[],
            design_decisions=[]
        )
    
    def refine_design(
        self,
        design: DesignDocument,
        feedback: str,
        requirements: List[Requirement]
    ) -> DesignDocument:
        """Refine design based on feedback.
        
        Args:
            design: Current design document
            feedback: User feedback about the design
            requirements: Requirements being designed for
            
        Returns:
            Refined design document
        """
        self.logger.info("Refining design based on feedback")
        
        prompt = self._build_refinement_prompt(design, feedback, requirements)
        
        try:
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=self.DESIGN_SYSTEM_PROMPT,
                temperature=0.4,
                max_tokens=6000
            )
            
            refined = self._parse_design(response.content)
            self.logger.info("Design refined successfully")
            return refined
            
        except Exception as e:
            self.logger.error(f"Failed to refine design: {e}")
            return design  # Return original on failure
    
    def _build_refinement_prompt(
        self,
        design: DesignDocument,
        feedback: str,
        requirements: List[Requirement]
    ) -> str:
        """Build prompt for refining design."""
        prompt_parts = [
            "Refine the following design based on user feedback:",
            "",
            "Current Design:",
            f"Title: {design.title}",
            f"Overview: {design.overview}",
            "",
            "Components:",
        ]
        
        for comp in design.components[:10]:
            prompt_parts.append(f"- {comp.get('name')}: {comp.get('description')}")
        
        prompt_parts.extend([
            "",
            "Requirements:",
        ])
        
        for req in requirements[:10]:
            prompt_parts.append(f"- {req.id}: {req.description}")
        
        prompt_parts.extend([
            "",
            f"User Feedback: {feedback}",
            "",
            "Please update the design to address the feedback while maintaining consistency.",
            "Output the refined design as valid JSON.",
        ])
        
        return "\n".join(prompt_parts)
    
    def validate_design(
        self,
        design: DesignDocument,
        requirements: List[Requirement]
    ) -> Dict[str, Any]:
        """Validate that design addresses all requirements.
        
        Args:
            design: Design document to validate
            requirements: Requirements that should be addressed
            
        Returns:
            Validation report
        """
        issues = []
        warnings = []
        
        # Check for components
        if not design.components:
            issues.append("No components defined in design")
        
        # Check for architecture description
        if not design.architecture or len(design.architecture.split()) < 10:
            warnings.append("Architecture description is minimal")
        
        # Check for technology decisions
        if not design.technologies:
            warnings.append("No technology stack specified")
        
        # Check if design decisions are documented
        if not design.design_decisions:
            warnings.append("No design decisions documented")
        
        # Count requirement coverage (simplified - would need more sophisticated analysis)
        req_keywords = set()
        for req in requirements:
            req_keywords.update(req.description.lower().split())
        
        design_text = (
            design.overview + " " + 
            design.architecture + " " +
            " ".join(str(c) for c in design.components)
        ).lower()
        
        coverage = sum(1 for keyword in req_keywords if keyword in design_text)
        coverage_ratio = coverage / max(len(req_keywords), 1)
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'warnings': warnings,
            'component_count': len(design.components),
            'data_model_count': len(design.data_models),
            'api_count': len(design.apis),
            'has_architecture': bool(design.architecture),
            'has_decisions': bool(design.design_decisions),
            'estimated_coverage': f"{coverage_ratio * 100:.0f}%"
        }
