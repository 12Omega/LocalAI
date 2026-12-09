"""Task planner for spec-driven development.

This module decomposes design documents into concrete implementation tasks
with proper dependency ordering and parallelization opportunities.
"""

import logging
import json
from typing import List, Dict, Any, Optional, Set

from src.core.llm_interface import LocalLLMInterface
from src.specs.models import (
    DesignDocument,
    Requirement,
    ImplementationTask,
    TaskStatus
)


class TaskPlanner:
    """Decomposes designs into executable implementation tasks.
    
    Creates a task breakdown that:
    - Maps design components to implementation tasks
    - Establishes dependency ordering
    - Identifies parallel execution opportunities
    - Estimates complexity
    - Defines acceptance criteria per task
    """
    
    TASK_PLANNING_PROMPT = """You are a development planner creating implementation tasks.

Your task is to decompose a technical design into concrete, executable tasks.

A good task breakdown:
1. Each task is independently testable
2. Tasks have clear dependencies
3. Tasks can be parallelized where possible
4. Each task modifies specific files
5. Complexity is realistic (simple/medium/complex)

Task types:
- **create**: Create new files/components
- **modify**: Modify existing code
- **test**: Write or update tests
- **refactor**: Improve existing code
- **document**: Add/update documentation
- **integrate**: Connect components together

Output tasks as JSON in this format:
{
    "tasks": [
        {
            "id": "TASK-001",
            "title": "Brief task title",
            "description": "Detailed description of what to do",
            "type": "create|modify|test|refactor|document|integrate",
            "files_to_modify": ["path/to/file.py", "path/to/test.py"],
            "estimated_complexity": "simple|medium|complex",
            "dependencies": ["TASK-XXX"],
            "requirements": ["REQ-XXX"],
            "acceptance_criteria": [
                "Criterion 1",
                "Criterion 2"
            ]
        }
    ]
}

Guidelines:
- Break down into tasks that take 15-60 minutes each
- Simple tasks: straightforward implementation
- Medium tasks: requires some design decisions
- Complex tasks: significant complexity or uncertainty
- Create test tasks after implementation tasks
- Order tasks by dependencies (independent tasks first)
"""
    
    def __init__(
        self,
        llm_interface: LocalLLMInterface,
        logger: Optional[logging.Logger] = None
    ):
        """Initialize task planner.
        
        Args:
            llm_interface: Interface to local LLM
            logger: Optional logger
        """
        self.llm = llm_interface
        self.logger = logger or logging.getLogger(__name__)
    
    def plan_tasks(
        self,
        design: DesignDocument,
        requirements: List[Requirement],
        existing_files: Optional[List[str]] = None
    ) -> List[ImplementationTask]:
        """Plan implementation tasks from design.
        
        Args:
            design: Technical design document
            requirements: Requirements being implemented
            existing_files: Optional list of existing project files
            
        Returns:
            List of implementation tasks with dependencies
        """
        self.logger.info(f"Planning tasks for design: {design.title}")
        
        # Build prompt
        prompt = self._build_planning_prompt(design, requirements, existing_files)
        
        try:
            response = self.llm.generate(
                prompt=prompt,
                system_prompt=self.TASK_PLANNING_PROMPT,
                temperature=0.3,
                max_tokens=5000
            )
            
            # Parse tasks from response
            tasks = self._parse_tasks(response.content, requirements)
            
            # Validate and optimize task order
            tasks = self._optimize_task_order(tasks)
            
            self.logger.info(f"Planned {len(tasks)} implementation tasks")
            self._log_task_summary(tasks)
            
            return tasks
            
        except Exception as e:
            self.logger.error(f"Failed to plan tasks: {e}")
            return self._create_fallback_tasks(design, requirements)
    
    def _build_planning_prompt(
        self,
        design: DesignDocument,
        requirements: List[Requirement],
        existing_files: Optional[List[str]]
    ) -> str:
        """Build the task planning prompt."""
        prompt_parts = [
            "Create an implementation plan for the following design:",
            "",
            f"Design: {design.title}",
            f"Overview: {design.overview}",
            "",
        ]
        
        if design.components:
            prompt_parts.extend(["Components to implement:"])
            for comp in design.components[:15]:
                prompt_parts.append(
                    f"- {comp.get('name')}: {comp.get('description', '')}"
                )
            prompt_parts.append("")
        
        if design.data_models:
            prompt_parts.extend(["Data models:"])
            for model in design.data_models[:10]:
                prompt_parts.append(f"- {model.get('name')}")
            prompt_parts.append("")
        
        if design.apis:
            prompt_parts.extend(["APIs:"])
            for api in design.apis[:10]:
                prompt_parts.append(f"- {api.get('endpoint')}: {api.get('description', '')}")
            prompt_parts.append("")
        
        prompt_parts.extend([
            "Requirements:",
        ])
        for req in requirements[:15]:
            prompt_parts.append(f"- {req.id}: {req.description}")
        prompt_parts.append("")
        
        if existing_files:
            prompt_parts.extend([
                "Existing files in project (modify these instead of creating new):",
            ])
            for f in existing_files[:30]:
                prompt_parts.append(f"- {f}")
            prompt_parts.append("")
        
        prompt_parts.extend([
            "Please create a detailed task breakdown that:",
            "1. Implements all components in the design",
            "2. Creates necessary tests",
            "3. Has proper dependency ordering",
            "4. Identifies parallelization opportunities",
            "5. Maps tasks to specific requirements",
            "",
            "Output tasks as valid JSON following the specified format.",
        ])
        
        return "\n".join(prompt_parts)
    
    def _parse_tasks(
        self,
        llm_output: str,
        requirements: List[Requirement]
    ) -> List[ImplementationTask]:
        """Parse tasks from LLM JSON output."""
        try:
            json_str = self._extract_json(llm_output)
            data = json.loads(json_str)
            
            if 'tasks' not in data:
                self.logger.warning("No 'tasks' key in LLM output")
                return []
            
            tasks = []
            for task_data in data['tasks']:
                try:
                    task = ImplementationTask(
                        id=task_data.get('id', f"TASK-{len(tasks)+1:03d}"),
                        title=task_data['title'],
                        description=task_data.get('description', ''),
                        type=task_data.get('type', 'create'),
                        files_to_modify=task_data.get('files_to_modify', []),
                        estimated_complexity=task_data.get('estimated_complexity', 'medium'),
                        dependencies=task_data.get('dependencies', []),
                        requirements=task_data.get('requirements', []),
                        acceptance_criteria=task_data.get('acceptance_criteria', []),
                        status=TaskStatus.PENDING
                    )
                    tasks.append(task)
                except Exception as e:
                    self.logger.warning(f"Failed to parse task: {e}")
                    continue
            
            return tasks
            
        except Exception as e:
            self.logger.error(f"Failed to parse tasks: {e}")
            self.logger.debug(f"LLM output was: {llm_output[:500]}")
            return []
    
    def _extract_json(self, text: str) -> str:
        """Extract JSON from text."""
        start = text.find('{')
        end = text.rfind('}')
        
        if start == -1 or end == -1:
            raise ValueError("No JSON object found in text")
        
        return text[start:end+1]
    
    def _optimize_task_order(
        self,
        tasks: List[ImplementationTask]
    ) -> List[ImplementationTask]:
        """Optimize task ordering based on dependencies.
        
        Uses topological sort to order tasks so dependencies come first.
        """
        # Build dependency graph
        task_map = {task.id: task for task in tasks}
        
        # Topological sort
        sorted_tasks = []
        visited = set()
        temp_mark = set()
        
        def visit(task_id: str):
            if task_id in temp_mark:
                self.logger.warning(f"Circular dependency detected involving {task_id}")
                return
            if task_id in visited:
                return
            
            if task_id not in task_map:
                return  # Dependency not in task list
            
            temp_mark.add(task_id)
            
            task = task_map[task_id]
            for dep_id in task.dependencies:
                visit(dep_id)
            
            temp_mark.remove(task_id)
            visited.add(task_id)
            sorted_tasks.append(task)
        
        # Visit all tasks
        for task_id in task_map:
            if task_id not in visited:
                visit(task_id)
        
        return sorted_tasks
    
    def _create_fallback_tasks(
        self,
        design: DesignDocument,
        requirements: List[Requirement]
    ) -> List[ImplementationTask]:
        """Create minimal fallback tasks if planning fails."""
        tasks = []
        
        # Create one task per component
        for i, comp in enumerate(design.components[:10], 1):
            tasks.append(ImplementationTask(
                id=f"TASK-{i:03d}",
                title=f"Implement {comp.get('name', 'component')}",
                description=comp.get('description', ''),
                type='create',
                files_to_modify=[],
                estimated_complexity='medium',
                requirements=[req.id for req in requirements[:3]],
                acceptance_criteria=["Component works as designed"]
            ))
        
        # Add a test task
        if tasks:
            tasks.append(ImplementationTask(
                id=f"TASK-{len(tasks)+1:03d}",
                title="Write tests",
                description="Write comprehensive tests for all components",
                type='test',
                files_to_modify=[],
                estimated_complexity='medium',
                dependencies=[t.id for t in tasks],
                requirements=[req.id for req in requirements],
                acceptance_criteria=["All tests pass"]
            ))
        
        return tasks
    
    def _log_task_summary(self, tasks: List[ImplementationTask]):
        """Log a summary of planned tasks."""
        by_type = {}
        by_complexity = {}
        
        for task in tasks:
            by_type[task.type] = by_type.get(task.type, 0) + 1
            by_complexity[task.estimated_complexity] = by_complexity.get(task.estimated_complexity, 0) + 1
        
        self.logger.info("Task breakdown:")
        self.logger.info(f"  By type: {dict(by_type)}")
        self.logger.info(f"  By complexity: {dict(by_complexity)}")
        
        # Identify parallelizable tasks
        can_start = sum(1 for t in tasks if not t.dependencies)
        self.logger.info(f"  {can_start} tasks can start immediately (no dependencies)")
    
    def identify_parallel_groups(
        self,
        tasks: List[ImplementationTask]
    ) -> List[List[ImplementationTask]]:
        """Identify groups of tasks that can run in parallel.
        
        Args:
            tasks: List of tasks to analyze
            
        Returns:
            List of task groups (each group can run in parallel)
        """
        groups = []
        remaining = set(task.id for task in tasks)
        completed = set()
        
        while remaining:
            # Find all tasks that can run now
            current_group = []
            for task in tasks:
                if task.id not in remaining:
                    continue
                
                # Check if all dependencies are completed
                if all(dep in completed for dep in task.dependencies):
                    current_group.append(task)
            
            if not current_group:
                # Circular dependencies or error
                self.logger.warning("Cannot find runnable tasks - possible circular dependencies")
                break
            
            groups.append(current_group)
            
            # Mark these as completed for next iteration
            for task in current_group:
                remaining.remove(task.id)
                completed.add(task.id)
        
        self.logger.info(f"Identified {len(groups)} parallel execution groups")
        for i, group in enumerate(groups, 1):
            self.logger.info(f"  Group {i}: {len(group)} tasks")
        
        return groups
    
    def estimate_total_time(
        self,
        tasks: List[ImplementationTask],
        parallel: bool = False
    ) -> Dict[str, Any]:
        """Estimate total time to complete all tasks.
        
        Args:
            tasks: List of tasks
            parallel: Whether parallel execution is enabled
            
        Returns:
            Time estimate dictionary
        """
        # Time estimates in minutes
        complexity_times = {
            'simple': 20,
            'medium': 45,
            'complex': 90
        }
        
        if parallel:
            # Calculate based on parallel groups
            groups = self.identify_parallel_groups(tasks)
            total_minutes = 0
            for group in groups:
                # Time for group is max time of any task in group
                group_time = max(
                    complexity_times.get(t.estimated_complexity, 45)
                    for t in group
                )
                total_minutes += group_time
        else:
            # Sequential execution
            total_minutes = sum(
                complexity_times.get(t.estimated_complexity, 45)
                for t in tasks
            )
        
        return {
            'total_tasks': len(tasks),
            'estimated_minutes': total_minutes,
            'estimated_hours': total_minutes / 60,
            'parallel_enabled': parallel,
            'breakdown': {
                'simple': len([t for t in tasks if t.estimated_complexity == 'simple']),
                'medium': len([t for t in tasks if t.estimated_complexity == 'medium']),
                'complex': len([t for t in tasks if t.estimated_complexity == 'complex'])
            }
        }
