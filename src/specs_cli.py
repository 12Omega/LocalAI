#!/usr/bin/env python3
"""Command-line interface for spec-driven development.

Usage:
    # Create a spec from prompt
    python -m src.specs_cli create "Add user authentication with JWT tokens"
    
    # Create and execute immediately
    python -m src.specs_cli run "Add user authentication with JWT tokens"
    
    # Execute an existing spec
    python -m src.specs_cli execute SPEC-20241104_143022
    
    # List all specs
    python -m src.specs_cli list
    
    # Show spec details
    python -m src.specs_cli show SPEC-20241104_143022
"""

import sys
import argparse
import logging
from pathlib import Path

from src.core.config import load_config
from src.core.llm_interface import LocalLLMInterface
from src.core.task_executor import TaskExecutor
from src.agents.code_agent import CodeAgent
from src.agents.file_operations import FileOperations
from src.agents.code_search import CodeSearch
from src.agents.command_executor import CommandExecutor
from src.context.context_manager import ContextManager
from src.specs.spec_manager import SpecManager


def setup_logging(log_level: str = "info"):
    """Setup logging configuration."""
    level = getattr(logging, log_level.upper())
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )


def initialize_system(config_path: str = "config.yaml"):
    """Initialize all system components."""
    # Load config
    config = load_config(config_path)
    
    # Initialize core components
    llm = LocalLLMInterface(config.llm)
    
    # Initialize agents
    file_ops = FileOperations(config.project_root)
    code_search = CodeSearch(config.project_root, config.excluded_directories)
    command_exec = CommandExecutor(config.project_root)
    
    code_agent = CodeAgent(
        file_ops=file_ops,
        code_search=code_search,
        command_exec=command_exec
    )
    
    # Initialize context manager
    context_manager = ContextManager(
        project_root=config.project_root,
        excluded_dirs=config.excluded_directories
    )
    
    # Initialize task executor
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
    
    return spec_manager


def cmd_create(args, spec_manager):
    """Create a spec from prompt."""
    print(f"Creating spec from prompt: {args.prompt}\n")
    
    spec = spec_manager.create_spec_from_prompt(
        prompt=args.prompt,
        name=args.name,
        parallel_execution=args.parallel
    )
    
    print(f"\n{'=' * 60}")
    print("✅ Spec created successfully!")
    print(f"{'=' * 60}")
    print(f"ID: {spec.id}")
    print(f"Name: {spec.name}")
    print(f"Requirements: {len(spec.requirements)}")
    print(f"Tasks: {len(spec.tasks)}")
    print(f"Status: {spec.status.value}")
    print(f"\nTo execute this spec, run:")
    print(f"  python -m src.specs_cli execute {spec.id}")


def cmd_execute(args, spec_manager):
    """Execute an existing spec."""
    print(f"Executing spec: {args.spec_id}\n")
    
    spec = spec_manager.execute_spec(args.spec_id, auto_execute=True)
    
    print(f"\n{'=' * 60}")
    print(f"Status: {spec.status.value}")
    print(f"{'=' * 60}")
    
    progress = spec.get_progress()
    print(f"Progress: {progress['progress']:.1f}%")
    print(f"Completed: {progress['completed']}/{progress['total']} tasks")
    print(f"Failed: {progress['failed']}")


def cmd_run(args, spec_manager):
    """Create and execute a spec in one go."""
    print(f"Creating and executing spec: {args.prompt}\n")
    
    spec = spec_manager.create_and_execute_spec(
        prompt=args.prompt,
        name=args.name,
        parallel_execution=args.parallel,
        auto_execute=True
    )
    
    print(f"\n{'=' * 60}")
    print("✅ Spec completed!")
    print(f"{'=' * 60}")
    print(f"ID: {spec.id}")
    print(f"Status: {spec.status.value}")
    
    progress = spec.get_progress()
    print(f"Progress: {progress['progress']:.1f}%")
    print(f"Completed: {progress['completed']}/{progress['total']} tasks")


def cmd_list(args, spec_manager):
    """List all specs."""
    specs = spec_manager.list_specs()
    
    if not specs:
        print("No specs found.")
        return
    
    print(f"{'=' * 80}")
    print(f"{'ID':<25} {'Name':<30} {'Status':<15} {'Progress'}")
    print(f"{'=' * 80}")
    
    for spec_info in specs:
        progress = spec_info['progress']
        progress_pct = progress['progress']
        progress_str = f"{progress['completed']}/{progress['total']} ({progress_pct:.0f}%)"
        
        print(f"{spec_info['id']:<25} {spec_info['name'][:28]:<30} "
              f"{spec_info['status']:<15} {progress_str}")
    
    print(f"{'=' * 80}")
    print(f"Total: {len(specs)} specs")


def cmd_show(args, spec_manager):
    """Show details of a spec."""
    spec = spec_manager.load_spec(args.spec_id)
    
    if not spec:
        print(f"Spec {args.spec_id} not found.")
        return
    
    # Print markdown representation
    print(spec.to_markdown())


def cmd_validate(args, spec_manager):
    """Validate requirements and design quality."""
    spec = spec_manager.load_spec(args.spec_id)
    
    if not spec:
        print(f"Spec {args.spec_id} not found.")
        return
    
    print(f"Validating spec: {spec.name}\n")
    
    # Validate requirements
    if spec.requirements:
        validation = spec_manager.requirements_generator.validate_requirements(
            spec.requirements
        )
        
        print("Requirements Validation:")
        print(f"  Valid: {'✅' if validation['valid'] else '❌'}")
        print(f"  Total requirements: {validation['total_requirements']}")
        print(f"  With criteria: {validation['requirements_with_criteria']}")
        
        if validation['issues']:
            print("  Issues:")
            for issue in validation['issues']:
                print(f"    - {issue}")
        
        if validation['warnings']:
            print("  Warnings:")
            for warning in validation['warnings']:
                print(f"    - {warning}")
        print()
    
    # Validate design
    if spec.design:
        validation = spec_manager.design_generator.validate_design(
            spec.design,
            spec.requirements
        )
        
        print("Design Validation:")
        print(f"  Valid: {'✅' if validation['valid'] else '❌'}")
        print(f"  Components: {validation['component_count']}")
        print(f"  Data models: {validation['data_model_count']}")
        print(f"  APIs: {validation['api_count']}")
        print(f"  Has architecture: {'✅' if validation['has_architecture'] else '❌'}")
        print(f"  Has decisions: {'✅' if validation['has_decisions'] else '❌'}")
        print(f"  Estimated coverage: {validation['estimated_coverage']}")
        
        if validation['issues']:
            print("  Issues:")
            for issue in validation['issues']:
                print(f"    - {issue}")
        
        if validation['warnings']:
            print("  Warnings:")
            for warning in validation['warnings']:
                print(f"    - {warning}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Spec-driven development CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    
    parser.add_argument(
        '--log-level',
        default='info',
        choices=['debug', 'info', 'warning', 'error'],
        help='Logging level (default: info)'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Create command
    create_parser = subparsers.add_parser('create', help='Create a spec from prompt')
    create_parser.add_argument('prompt', help='Feature description')
    create_parser.add_argument('--name', help='Spec name (optional)')
    create_parser.add_argument('--parallel', action='store_true', help='Enable parallel execution')
    
    # Execute command
    execute_parser = subparsers.add_parser('execute', help='Execute an existing spec')
    execute_parser.add_argument('spec_id', help='Spec ID')
    
    # Run command
    run_parser = subparsers.add_parser('run', help='Create and execute a spec')
    run_parser.add_argument('prompt', help='Feature description')
    run_parser.add_argument('--name', help='Spec name (optional)')
    run_parser.add_argument('--parallel', action='store_true', help='Enable parallel execution')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List all specs')
    
    # Show command
    show_parser = subparsers.add_parser('show', help='Show spec details')
    show_parser.add_argument('spec_id', help='Spec ID')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate spec quality')
    validate_parser.add_argument('spec_id', help='Spec ID')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Setup logging
    setup_logging(args.log_level)
    
    # Initialize system
    try:
        spec_manager = initialize_system(args.config)
    except Exception as e:
        print(f"❌ Failed to initialize system: {e}")
        return 1
    
    # Execute command
    try:
        commands = {
            'create': cmd_create,
            'execute': cmd_execute,
            'run': cmd_run,
            'list': cmd_list,
            'show': cmd_show,
            'validate': cmd_validate,
        }
        
        commands[args.command](args, spec_manager)
        return 0
        
    except Exception as e:
        print(f"❌ Command failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
