#!/usr/bin/env python3
"""
Example: Using the Spec Engine to build a feature.

This demonstrates the full spec-driven workflow:
Prompt → Requirements → Design → Tasks → Implementation
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.config import load_config
from src.core.llm_interface import LocalLLMInterface
from src.core.task_executor import TaskExecutor
from src.agents.code_agent import CodeAgent
from src.agents.file_operations import FileOperations
from src.agents.code_search import CodeSearch
from src.agents.command_executor import CommandExecutor
from src.context.context_manager import ContextManager
from src.specs.spec_manager import SpecManager


def print_separator(title=""):
    """Print a visual separator."""
    print("\n" + "=" * 70)
    if title:
        print(f"  {title}")
        print("=" * 70)
    print()


def print_requirements(spec):
    """Print requirements in a readable format."""
    print_separator("REQUIREMENTS")
    
    for i, req in enumerate(spec.requirements, 1):
        print(f"{i}. {req.id}: {req.description}")
        print(f"   Type: {req.type.value}")
        print(f"   Priority: {req.priority}")
        
        if req.acceptance_criteria:
            print("   Acceptance Criteria:")
            for criterion in req.acceptance_criteria:
                print(f"     - {criterion}")
        print()


def print_design(spec):
    """Print design summary."""
    if not spec.design:
        return
    
    print_separator("DESIGN")
    
    print(f"Title: {spec.design.title}")
    print(f"\nOverview:\n{spec.design.overview}\n")
    
    if spec.design.components:
        print("Components:")
        for comp in spec.design.components:
            print(f"  - {comp.get('name')}: {comp.get('description', '')}")
        print()
    
    if spec.design.technologies:
        print(f"Technologies: {', '.join(spec.design.technologies)}")
        print()


def print_tasks(spec):
    """Print task breakdown."""
    print_separator("TASK BREAKDOWN")
    
    for task in spec.tasks:
        status_icon = {
            'pending': '⏳',
            'in_progress': '🔄',
            'completed': '✅',
            'failed': '❌',
            'blocked': '🚫'
        }.get(task.status.value, '?')
        
        print(f"{status_icon} {task.id}: {task.title}")
        print(f"   Type: {task.type}")
        print(f"   Complexity: {task.estimated_complexity}")
        
        if task.dependencies:
            print(f"   Dependencies: {', '.join(task.dependencies)}")
        
        if task.files_to_modify:
            print(f"   Files: {', '.join(task.files_to_modify[:3])}")
        
        print()


def print_progress(spec):
    """Print execution progress."""
    progress = spec.get_progress()
    
    print_separator("PROGRESS")
    
    print(f"Status: {spec.status.value}")
    print(f"Total Tasks: {progress['total']}")
    print(f"Completed: {progress['completed']}")
    print(f"In Progress: {progress['in_progress']}")
    print(f"Failed: {progress['failed']}")
    print(f"Progress: {progress['progress']:.1f}%")
    print()


def main():
    """Run the example."""
    print_separator("SPEC ENGINE EXAMPLE")
    print("This example demonstrates the full spec-driven workflow.")
    print()
    
    # Feature to build
    feature_prompt = """
    Add a simple calculator API with the following endpoints:
    - POST /calculate/add - Add two numbers
    - POST /calculate/subtract - Subtract two numbers
    - POST /calculate/multiply - Multiply two numbers
    - POST /calculate/divide - Divide two numbers (with zero check)
    
    Each endpoint should:
    - Accept JSON with two numbers (a and b)
    - Return JSON with the result
    - Handle errors (invalid input, division by zero)
    - Include input validation
    """
    
    print("Feature Request:")
    print(feature_prompt)
    print()
    
    try:
        # Load configuration
        print("Loading configuration...")
        config = load_config("config.yaml")
        
        # Initialize components
        print("Initializing components...")
        llm = LocalLLMInterface(config.llm)
        
        file_ops = FileOperations(config.project_root)
        code_search = CodeSearch(config.project_root, config.excluded_directories)
        command_exec = CommandExecutor(config.project_root)
        
        code_agent = CodeAgent(
            file_ops=file_ops,
            code_search=code_search,
            command_exec=command_exec
        )
        
        context_manager = ContextManager(
            project_root=config.project_root,
            excluded_dirs=config.excluded_directories
        )
        
        task_executor = TaskExecutor(
            llm_interface=llm,
            code_agent=code_agent,
            context_manager=context_manager
        )
        
        # Initialize spec manager
        spec_manager = SpecManager(
            llm_interface=llm,
            task_executor=task_executor,
            context_manager=context_manager,
            specs_dir=".specs"
        )
        
        print("✅ System initialized\n")
        
        # Create spec (without executing)
        print_separator("CREATING SPEC")
        print("Generating requirements, design, and tasks...")
        print("(This may take 1-2 minutes)\n")
        
        spec = spec_manager.create_spec_from_prompt(
            prompt=feature_prompt,
            name="Calculator API",
            parallel_execution=False  # Disable for simpler example
        )
        
        print(f"✅ Spec created: {spec.id}\n")
        
        # Display the spec
        print_requirements(spec)
        print_design(spec)
        print_tasks(spec)
        
        # Ask user if they want to execute
        print_separator("READY TO EXECUTE")
        print(f"Spec '{spec.name}' is ready.")
        print(f"This will execute {len(spec.tasks)} tasks.")
        print()
        
        response = input("Execute now? (y/n): ").strip().lower()
        
        if response == 'y':
            print_separator("EXECUTING SPEC")
            print("Starting task execution...")
            print("(This may take several minutes)\n")
            
            spec = spec_manager.execute_spec(spec.id, auto_execute=True)
            
            # Show results
            print_progress(spec)
            
            if spec.status.value == 'completed':
                print("🎉 SUCCESS! Feature implemented and verified.")
            else:
                print(f"⚠️  Execution ended with status: {spec.status.value}")
            
            if spec.files_modified:
                print(f"\nModified files:")
                for file in spec.files_modified:
                    print(f"  - {file}")
        else:
            print("\nExecution skipped.")
            print(f"To execute later, run:")
            print(f"  python -m src.specs_cli execute {spec.id}")
        
        print_separator("EXAMPLE COMPLETE")
        print(f"Spec saved to: .specs/{spec.id}.json")
        print(f"Human-readable: .specs/{spec.id}.md")
        print()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
