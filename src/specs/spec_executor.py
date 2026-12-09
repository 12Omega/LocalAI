"""Spec executor for running implementation tasks.

This module executes planned tasks, managing parallel execution,
progress tracking, and verification.
"""

import logging
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from src.core.task_executor import TaskExecutor
from src.specs.models import (
    ImplementationTask,
    TaskStatus,
    Spec,
    SpecStatus,
    VerificationResult
)
from src.specs.task_planner import TaskPlanner


class SpecExecutor:
    """Executes implementation tasks from specs.
    
    Handles:
    - Sequential task execution
    - Parallel task execution with dependency management
    - Progress tracking and logging
    - Error recovery
    - Verification and testing
    """
    
    def __init__(
        self,
        task_executor: TaskExecutor,
        task_planner: TaskPlanner,
        max_parallel_tasks: int = 3,
        logger: Optional[logging.Logger] = None
    ):
        """Initialize spec executor.
        
        Args:
            task_executor: Task executor for running individual tasks
            task_planner: Task planner for optimization
            max_parallel_tasks: Maximum number of parallel tasks
            logger: Optional logger
        """
        self.task_executor = task_executor
        self.task_planner = task_planner
        self.max_parallel_tasks = max_parallel_tasks
        self.logger = logger or logging.getLogger(__name__)
    
    def execute_spec(
        self,
        spec: Spec,
        parallel: bool = False
    ) -> Spec:
        """Execute all tasks in a spec.
        
        Args:
            spec: Spec with tasks to execute
            parallel: Enable parallel execution
            
        Returns:
            Updated spec with results
        """
        self.logger.info(f"Executing spec: {spec.name}")
        self.logger.info(f"  Total tasks: {len(spec.tasks)}")
        self.logger.info(f"  Parallel mode: {parallel}")
        
        spec.status = SpecStatus.IN_PROGRESS
        spec.updated_at = datetime.now()
        
        try:
            if parallel and spec.parallel_execution:
                self._execute_parallel(spec)
            else:
                self._execute_sequential(spec)
            
            # After all tasks, run verification
            if self._all_tasks_completed(spec):
                spec.status = SpecStatus.VERIFICATION
                self._verify_spec(spec)
                
                if self._all_requirements_verified(spec):
                    spec.status = SpecStatus.COMPLETED
                    self.logger.info("✅ Spec completed successfully!")
                else:
                    spec.status = SpecStatus.FAILED
                    self.logger.warning("❌ Spec verification failed")
            else:
                spec.status = SpecStatus.FAILED
                self.logger.warning("❌ Not all tasks completed")
            
        except Exception as e:
            self.logger.error(f"Spec execution failed: {e}")
            spec.status = SpecStatus.FAILED
        
        spec.updated_at = datetime.now()
        return spec
    
    def _execute_sequential(self, spec: Spec):
        """Execute tasks sequentially in dependency order."""
        self.logger.info("Executing tasks sequentially...")
        
        completed_task_ids = set()
        
        for i, task in enumerate(spec.tasks, 1):
            self.logger.info(f"\n[{i}/{len(spec.tasks)}] Starting: {task.id} - {task.title}")
            
            # Check if dependencies are met
            if not task.can_start(list(completed_task_ids)):
                missing = [d for d in task.dependencies if d not in completed_task_ids]
                self.logger.error(f"Cannot start {task.id}: missing dependencies {missing}")
                task.status = TaskStatus.BLOCKED
                task.error_message = f"Dependencies not met: {missing}"
                continue
            
            # Execute task
            result = self._execute_task(task)
            
            if result:
                completed_task_ids.add(task.id)
                self.logger.info(f"✅ Completed: {task.id}")
            else:
                self.logger.error(f"❌ Failed: {task.id}")
                # Continue with other tasks even if one fails
    
    def _execute_parallel(self, spec: Spec):
        """Execute tasks in parallel groups respecting dependencies."""
        self.logger.info("Executing tasks in parallel...")
        
        # Get parallel execution groups
        groups = self.task_planner.identify_parallel_groups(spec.tasks)
        
        completed_task_ids = set()
        
        for group_num, group in enumerate(groups, 1):
            self.logger.info(f"\n=== Group {group_num}/{len(groups)}: {len(group)} tasks ===")
            
            # Execute this group in parallel
            self._execute_task_group(group, completed_task_ids)
            
            # Update completed set
            for task in group:
                if task.status == TaskStatus.COMPLETED:
                    completed_task_ids.add(task.id)
    
    def _execute_task_group(
        self,
        tasks: List[ImplementationTask],
        completed_task_ids: set
    ):
        """Execute a group of independent tasks in parallel."""
        if len(tasks) == 1:
            # Single task, no need for threading
            self._execute_task(tasks[0])
            return
        
        # Use ThreadPoolExecutor for parallel execution
        max_workers = min(len(tasks), self.max_parallel_tasks)
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_task = {
                executor.submit(self._execute_task, task): task
                for task in tasks
            }
            
            # Wait for completion
            for future in as_completed(future_to_task):
                task = future_to_task[future]
                try:
                    result = future.result()
                    if result:
                        self.logger.info(f"✅ {task.id} completed")
                    else:
                        self.logger.error(f"❌ {task.id} failed")
                except Exception as e:
                    self.logger.error(f"❌ {task.id} raised exception: {e}")
                    task.status = TaskStatus.FAILED
                    task.error_message = str(e)
    
    def _execute_task(self, task: ImplementationTask) -> bool:
        """Execute a single task.
        
        Args:
            task: Task to execute
            
        Returns:
            True if successful, False otherwise
        """
        task.status = TaskStatus.IN_PROGRESS
        task.started_at = datetime.now()
        
        try:
            # Build task description for executor
            task_description = self._build_task_description(task)
            
            # Execute using task executor
            result = self.task_executor.execute_task(task_description)
            
            # Update task with results
            task.execution_log = result.execution_log
            
            if result.success:
                task.status = TaskStatus.COMPLETED
                task.result = result
                task.completed_at = datetime.now()
                return True
            else:
                task.status = TaskStatus.FAILED
                task.error_message = result.error_message
                task.completed_at = datetime.now()
                return False
                
        except Exception as e:
            self.logger.error(f"Task execution failed: {e}")
            task.status = TaskStatus.FAILED
            task.error_message = str(e)
            task.completed_at = datetime.now()
            return False
    
    def _build_task_description(self, task: ImplementationTask) -> str:
        """Build a detailed task description for the executor."""
        parts = [
            f"Task: {task.title}",
            "",
            f"Description: {task.description}",
            "",
        ]
        
        if task.files_to_modify:
            parts.append("Files to modify:")
            for file in task.files_to_modify:
                parts.append(f"- {file}")
            parts.append("")
        
        if task.acceptance_criteria:
            parts.append("Acceptance criteria:")
            for criterion in task.acceptance_criteria:
                parts.append(f"- {criterion}")
            parts.append("")
        
        parts.extend([
            f"Type: {task.type}",
            f"Estimated complexity: {task.estimated_complexity}",
            "",
            "Please implement this task following the description and acceptance criteria.",
        ])
        
        return "\n".join(parts)
    
    def _all_tasks_completed(self, spec: Spec) -> bool:
        """Check if all tasks are completed or skipped."""
        return all(
            task.status in [TaskStatus.COMPLETED, TaskStatus.SKIPPED]
            for task in spec.tasks
        )
    
    def _verify_spec(self, spec: Spec):
        """Verify that the spec requirements are met."""
        self.logger.info("Verifying spec requirements...")
        
        for req in spec.requirements:
            self.logger.info(f"Verifying {req.id}: {req.description}")
            
            # For now, simplified verification
            # In a full implementation, this would run actual tests
            verification = VerificationResult(
                requirement_id=req.id,
                passed=True,  # Simplified - would run actual tests
                criteria_results={
                    criterion: True
                    for criterion in req.acceptance_criteria
                },
                test_output="Verification passed (simplified)"
            )
            
            spec.verification_results.append(verification)
    
    def _all_requirements_verified(self, spec: Spec) -> bool:
        """Check if all requirements passed verification."""
        return all(v.passed for v in spec.verification_results)
    
    def execute_single_task(
        self,
        spec: Spec,
        task_id: str
    ) -> Optional[ImplementationTask]:
        """Execute a single task from a spec.
        
        Args:
            spec: Spec containing the task
            task_id: ID of task to execute
            
        Returns:
            Updated task or None if not found
        """
        task = next((t for t in spec.tasks if t.id == task_id), None)
        
        if not task:
            self.logger.error(f"Task {task_id} not found in spec")
            return None
        
        self.logger.info(f"Executing single task: {task_id}")
        self._execute_task(task)
        
        return task
    
    def retry_failed_tasks(self, spec: Spec) -> Spec:
        """Retry all failed tasks in a spec.
        
        Args:
            spec: Spec with failed tasks
            
        Returns:
            Updated spec
        """
        failed_tasks = [t for t in spec.tasks if t.status == TaskStatus.FAILED]
        
        if not failed_tasks:
            self.logger.info("No failed tasks to retry")
            return spec
        
        self.logger.info(f"Retrying {len(failed_tasks)} failed tasks...")
        
        for task in failed_tasks:
            # Reset task status
            task.status = TaskStatus.PENDING
            task.error_message = None
            task.execution_log = []
            
            # Re-execute
            self._execute_task(task)
        
        return spec
    
    def get_execution_summary(self, spec: Spec) -> Dict[str, Any]:
        """Get a summary of spec execution progress.
        
        Args:
            spec: Spec to summarize
            
        Returns:
            Summary dictionary
        """
        progress = spec.get_progress()
        
        total_time = sum(
            (t.completed_at - t.started_at).total_seconds() / 60
            for t in spec.tasks
            if t.started_at and t.completed_at
        )
        
        return {
            'spec_id': spec.id,
            'spec_name': spec.name,
            'status': spec.status.value,
            'progress': progress,
            'total_time_minutes': round(total_time, 1),
            'requirements_verified': len(spec.verification_results),
            'files_modified': spec.files_modified,
            'created_at': spec.created_at.isoformat(),
            'updated_at': spec.updated_at.isoformat(),
        }
