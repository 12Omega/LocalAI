"""Spec manager for orchestrating the full spec-driven workflow.

This is the main entry point for spec-driven development, orchestrating:
Prompt → Requirements → Design → Tasks → Implementation → Verification
"""

import logging
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime
from pathlib import Path

from src.core.llm_interface import LocalLLMInterface
from src.core.task_executor import TaskExecutor
from src.context.context_manager import ContextManager
from src.specs.models import (
    Spec,
    SpecStatus,
    Requirement,
    DesignDocument,
    ImplementationTask
)
from src.specs.requirements_generator import RequirementsGenerator
from src.specs.design_generator import DesignGenerator
from src.specs.task_planner import TaskPlanner
from src.specs.spec_executor import SpecExecutor


class SpecManager:
    """Manages the complete spec-driven development workflow.
    
    This is the high-level orchestrator that:
    1. Takes a user prompt
    2. Generates requirements
    3. Creates technical design
    4. Plans implementation tasks
    5. Executes tasks (optionally in parallel)
    6. Verifies requirements are met
    7. Provides progress tracking and reporting
    """
    
    def __init__(
        self,
        llm_interface: LocalLLMInterface,
        task_executor: TaskExecutor,
        context_manager: ContextManager,
        specs_dir: Optional[str] = None,
        logger: Optional[logging.Logger] = None
    ):
        """Initialize spec manager.
        
        Args:
            llm_interface: Interface to local LLM
            task_executor: Task executor for implementation
            context_manager: Context manager for project awareness
            specs_dir: Directory to store specs (default: ./.specs)
            logger: Optional logger
        """
        self.llm = llm_interface
        self.task_executor = task_executor
        self.context_manager = context_manager
        self.specs_dir = specs_dir or "./.specs"
        self.logger = logger or logging.getLogger(__name__)
        
        # Initialize sub-components
        self.requirements_generator = RequirementsGenerator(
            llm_interface, context_manager, logger
        )
        self.design_generator = DesignGenerator(
            llm_interface, context_manager, logger
        )
        self.task_planner = TaskPlanner(llm_interface, logger)
        self.spec_executor = SpecExecutor(
            task_executor, self.task_planner, logger=logger
        )
        
        # Ensure specs directory exists
        Path(self.specs_dir).mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f"SpecManager initialized (specs_dir: {self.specs_dir})")
    
    def create_spec_from_prompt(
        self,
        prompt: str,
        name: Optional[str] = None,
        parallel_execution: bool = False
    ) -> Spec:
        """Create a complete spec from a user prompt.
        
        This runs the full workflow:
        Prompt → Requirements → Design → Tasks
        
        Args:
            prompt: User's feature request
            name: Optional spec name (auto-generated if not provided)
            parallel_execution: Enable parallel task execution
            
        Returns:
            Spec ready for execution
        """
        self.logger.info("=" * 60)
        self.logger.info("Creating spec from prompt")
        self.logger.info("=" * 60)
        
        # Create spec
        spec_id = self._generate_spec_id()
        spec_name = name or self._generate_spec_name(prompt)
        
        spec = Spec(
            id=spec_id,
            name=spec_name,
            description=prompt,
            status=SpecStatus.DRAFT,
            parallel_execution=parallel_execution
        )
        
        # Save initial spec
        self.save_spec(spec)
        
        try:
            # Step 1: Generate requirements
            self.logger.info("\n" + "=" * 60)
            self.logger.info("STEP 1: Generating Requirements")
            self.logger.info("=" * 60)
            
            requirements = self.requirements_generator.generate_requirements(
                feature_description=prompt,
                project_context=self._get_project_context()
            )
            
            spec.requirements = requirements
            spec.status = SpecStatus.REQUIREMENTS_COMPLETE
            self.save_spec(spec)
            
            self.logger.info(f"✅ Generated {len(requirements)} requirements")
            
            # Step 2: Generate design
            self.logger.info("\n" + "=" * 60)
            self.logger.info("STEP 2: Generating Design")
            self.logger.info("=" * 60)
            
            spec.status = SpecStatus.DESIGN_IN_PROGRESS
            self.save_spec(spec)
            
            design = self.design_generator.generate_design(
                requirements=requirements,
                project_context=self._get_project_context()
            )
            
            spec.design = design
            spec.status = SpecStatus.DESIGN_COMPLETE
            self.save_spec(spec)
            
            self.logger.info(f"✅ Generated design with {len(design.components)} components")
            
            # Step 3: Plan tasks
            self.logger.info("\n" + "=" * 60)
            self.logger.info("STEP 3: Planning Tasks")
            self.logger.info("=" * 60)
            
            existing_files = self._get_existing_files()
            tasks = self.task_planner.plan_tasks(
                design=design,
                requirements=requirements,
                existing_files=existing_files
            )
            
            spec.tasks = tasks
            spec.status = SpecStatus.TASKS_PLANNED
            self.save_spec(spec)
            
            self.logger.info(f"✅ Planned {len(tasks)} implementation tasks")
            
            # Estimate execution time
            time_estimate = self.task_planner.estimate_total_time(
                tasks, parallel=parallel_execution
            )
            self.logger.info(f"⏱️  Estimated time: {time_estimate['estimated_hours']:.1f} hours")
            
            self.logger.info("\n" + "=" * 60)
            self.logger.info("Spec created successfully!")
            self.logger.info("=" * 60)
            self.logger.info(f"Spec ID: {spec.id}")
            self.logger.info(f"Requirements: {len(spec.requirements)}")
            self.logger.info(f"Tasks: {len(spec.tasks)}")
            self.logger.info(f"Status: {spec.status.value}")
            self.logger.info(f"Saved to: {self._get_spec_path(spec.id)}")
            
            return spec
            
        except Exception as e:
            self.logger.error(f"Failed to create spec: {e}")
            spec.status = SpecStatus.FAILED
            spec.execution_log.append(f"ERROR: {str(e)}")
            self.save_spec(spec)
            raise
    
    def execute_spec(
        self,
        spec_id: str,
        auto_execute: bool = True
    ) -> Spec:
        """Execute a spec's implementation tasks.
        
        Args:
            spec_id: ID of spec to execute
            auto_execute: If True, execute immediately; if False, return for review
            
        Returns:
            Updated spec with execution results
        """
        spec = self.load_spec(spec_id)
        
        if not spec:
            raise ValueError(f"Spec {spec_id} not found")
        
        if spec.status not in [SpecStatus.TASKS_PLANNED, SpecStatus.FAILED]:
            self.logger.warning(f"Spec is in {spec.status.value} state")
        
        if not auto_execute:
            self.logger.info("Auto-execute disabled. Spec ready for review.")
            return spec
        
        self.logger.info("\n" + "=" * 60)
        self.logger.info(f"Executing Spec: {spec.name}")
        self.logger.info("=" * 60)
        
        # Execute the spec
        spec = self.spec_executor.execute_spec(
            spec,
            parallel=spec.parallel_execution
        )
        
        # Save results
        self.save_spec(spec)
        
        # Print summary
        summary = self.spec_executor.get_execution_summary(spec)
        self.logger.info("\n" + "=" * 60)
        self.logger.info("Execution Summary")
        self.logger.info("=" * 60)
        self.logger.info(f"Status: {summary['status']}")
        self.logger.info(f"Progress: {summary['progress']['progress']:.1f}%")
        self.logger.info(f"Completed: {summary['progress']['completed']}/{summary['progress']['total']}")
        self.logger.info(f"Time: {summary['total_time_minutes']:.1f} minutes")
        
        return spec
    
    def create_and_execute_spec(
        self,
        prompt: str,
        name: Optional[str] = None,
        parallel_execution: bool = False,
        auto_execute: bool = True
    ) -> Spec:
        """Create and execute a spec in one call.
        
        This is the main entry point for the full workflow.
        
        Args:
            prompt: User's feature request
            name: Optional spec name
            parallel_execution: Enable parallel task execution
            auto_execute: If True, execute immediately after planning
            
        Returns:
            Completed spec
        """
        # Create spec
        spec = self.create_spec_from_prompt(
            prompt=prompt,
            name=name,
            parallel_execution=parallel_execution
        )
        
        if not auto_execute:
            return spec
        
        # Execute spec
        spec = self.execute_spec(spec.id, auto_execute=True)
        
        return spec
    
    def save_spec(self, spec: Spec):
        """Save spec to disk."""
        path = self._get_spec_path(spec.id)
        
        try:
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(spec.to_dict(), f, indent=2, default=str)
            
            # Also save as markdown for readability
            md_path = path.replace('.json', '.md')
            with open(md_path, 'w', encoding='utf-8') as f:
                f.write(spec.to_markdown())
            
            self.logger.debug(f"Saved spec to {path}")
            
        except Exception as e:
            self.logger.error(f"Failed to save spec: {e}")
    
    def load_spec(self, spec_id: str) -> Optional[Spec]:
        """Load spec from disk."""
        path = self._get_spec_path(spec_id)
        
        if not os.path.exists(path):
            self.logger.error(f"Spec {spec_id} not found at {path}")
            return None
        
        try:
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Reconstruct spec from data (simplified - would need full deserialization)
            self.logger.info(f"Loaded spec {spec_id}")
            return self._deserialize_spec(data)
            
        except Exception as e:
            self.logger.error(f"Failed to load spec: {e}")
            return None
    
    def list_specs(self) -> List[Dict[str, Any]]:
        """List all specs."""
        specs = []
        
        for filename in os.listdir(self.specs_dir):
            if filename.endswith('.json'):
                spec_id = filename.replace('.json', '')
                try:
                    spec = self.load_spec(spec_id)
                    if spec:
                        specs.append({
                            'id': spec.id,
                            'name': spec.name,
                            'status': spec.status.value,
                            'created_at': spec.created_at,
                            'progress': spec.get_progress()
                        })
                except Exception as e:
                    self.logger.warning(f"Could not load spec {spec_id}: {e}")
        
        return sorted(specs, key=lambda x: x['created_at'], reverse=True)
    
    def _generate_spec_id(self) -> str:
        """Generate a unique spec ID."""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"SPEC-{timestamp}"
    
    def _generate_spec_name(self, prompt: str) -> str:
        """Generate a spec name from prompt."""
        # Take first few words
        words = prompt.split()[:5]
        name = ' '.join(words)
        if len(prompt.split()) > 5:
            name += '...'
        return name
    
    def _get_spec_path(self, spec_id: str) -> str:
        """Get file path for a spec."""
        return os.path.join(self.specs_dir, f"{spec_id}.json")
    
    def _get_project_context(self) -> str:
        """Get project context summary."""
        try:
            summary = self.context_manager.get_project_summary()
            return json.dumps(summary, indent=2)
        except Exception as e:
            self.logger.debug(f"Could not get project context: {e}")
            return ""
    
    def _get_existing_files(self) -> List[str]:
        """Get list of existing files in project."""
        try:
            project_root = self.context_manager.project_root
            files = []
            for root, dirs, filenames in os.walk(project_root):
                # Skip excluded directories
                dirs[:] = [d for d in dirs if not d.startswith('.')]
                for filename in filenames:
                    rel_path = os.path.relpath(
                        os.path.join(root, filename),
                        project_root
                    )
                    files.append(rel_path)
            return files
        except Exception as e:
            self.logger.debug(f"Could not list existing files: {e}")
            return []
    
    def _deserialize_spec(self, data: Dict[str, Any]) -> Spec:
        """Deserialize spec from dictionary.
        
        Note: This is simplified. Full implementation would need
        proper deserialization of all nested objects.
        """
        # This is a placeholder - would need full implementation
        from src.specs.models import RequirementType
        
        requirements = [
            Requirement(
                id=r['id'],
                type=RequirementType[r['type'].upper()],
                description=r['description'],
                rationale=r['rationale'],
                acceptance_criteria=r['acceptance_criteria'],
                priority=r.get('priority', 'medium'),
                tags=r.get('tags', []),
                dependencies=r.get('dependencies', [])
            )
            for r in data.get('requirements', [])
        ]
        
        spec = Spec(
            id=data['id'],
            name=data['name'],
            description=data['description'],
            requirements=requirements,
            status=SpecStatus[data['status'].upper()],
            created_at=datetime.fromisoformat(data['created_at']),
            updated_at=datetime.fromisoformat(data['updated_at'])
        )
        
        return spec
