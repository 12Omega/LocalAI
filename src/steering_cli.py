#!/usr/bin/env python3
"""Command-line interface for steering system.

Usage:
    # List all steering rules
    python -m src.steering_cli list
    
    # Test which rules match a prompt
    python -m src.steering_cli test "Add user authentication"
    
    # Add a new rule
    python -m src.steering_cli add
    
    # Validate steering files
    python -m src.steering_cli validate
    
    # Create example files
    python -m src.steering_cli init
"""

import sys
import argparse
import logging
from pathlib import Path

from src.steering.manager import SteeringManager
from src.steering.models import (
    SteeringRule,
    SteeringContext,
    RulePriority,
    MatchCondition
)


def setup_logging(log_level: str = "info"):
    """Setup logging configuration."""
    level = getattr(logging, log_level.upper())
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%H:%M:%S'
    )


def cmd_list(args, manager: SteeringManager):
    """List all steering rules."""
    rules = manager.list_rules(
        enabled_only=args.enabled_only,
        by_priority=args.by_priority
    )
    
    if not rules:
        print("No steering rules found.")
        print(f"\nCreate rules in: {manager.steering_dir}")
        print("Or run: python -m src.steering_cli init")
        return
    
    print(f"{'=' * 80}")
    print(f"Steering Rules ({len(rules)} total)")
    print(f"{'=' * 80}")
    print(f"{'ID':<30} {'Name':<25} {'Priority':<10} {'Condition':<15} {'Enabled'}")
    print(f"{'-' * 80}")
    
    for rule in rules:
        enabled_icon = '✅' if rule.enabled else '❌'
        print(f"{rule.id:<30} {rule.name[:23]:<25} {rule.priority.value:<10} "
              f"{rule.condition.value:<15} {enabled_icon}")
    
    if args.verbose:
        print(f"\n{'=' * 80}")
        print("Rule Details")
        print(f"{'=' * 80}")
        for rule in rules:
            print(f"\n{rule.id}: {rule.name}")
            print(f"  Priority: {rule.priority.value}")
            print(f"  Condition: {rule.condition.value}")
            if rule.source_file:
                print(f"  Source: {Path(rule.source_file).name}")
            print(f"  Instructions:")
            for line in rule.instructions.split('\n')[:5]:
                print(f"    {line}")
            if len(rule.instructions.split('\n')) > 5:
                print("    ...")


def cmd_test(args, manager: SteeringManager):
    """Test which rules match a prompt."""
    prompt = args.prompt
    files = args.files or []
    
    print(f"Testing prompt: {prompt[:100]}...")
    if files:
        print(f"Files: {', '.join(files)}")
    print()
    
    # Test matching
    matches = manager.test_rule_match(prompt, files)
    
    if not matches:
        print("❌ No rules matched.")
        return
    
    print(f"✅ {len(matches)} rules matched:")
    print()
    
    for i, match in enumerate(matches, 1):
        rule = match.rule
        print(f"{i}. {rule.name}")
        print(f"   Priority: {rule.priority.value}")
        print(f"   Confidence: {match.confidence:.2f}")
        print(f"   Matched by: {match.matched_by}")
        if match.matched_value:
            print(f"   Matched value: {match.matched_value}")
        print(f"   Instructions preview:")
        for line in rule.instructions.split('\n')[:3]:
            print(f"     {line}")
        print()
    
    # Show what would be injected
    if args.show_injection:
        print(f"{'=' * 80}")
        print("Injected Instructions")
        print(f"{'=' * 80}")
        
        from src.steering.injector import SteeringInjector
        injector = SteeringInjector()
        instructions = injector.inject_rules(matches)
        print(instructions)


def cmd_add(args, manager: SteeringManager):
    """Add a new steering rule interactively."""
    print("Creating new steering rule...")
    print()
    
    # Collect information
    rule_id = input("Rule ID (e.g., api-standards): ").strip()
    if not rule_id:
        print("Error: Rule ID is required")
        return
    
    name = input("Rule name (e.g., API Standards): ").strip()
    if not name:
        name = rule_id.replace('-', ' ').title()
    
    description = input("Description: ").strip()
    
    print("\nInstructions (enter multiple lines, type 'END' on a new line when done):")
    instructions_lines = []
    while True:
        line = input()
        if line.strip() == 'END':
            break
        instructions_lines.append(line)
    instructions = '\n'.join(instructions_lines)
    
    if not instructions:
        print("Error: Instructions are required")
        return
    
    # Priority
    print("\nPriority:")
    print("  1. Low")
    print("  2. Medium")
    print("  3. High")
    print("  4. Critical")
    priority_choice = input("Select priority (1-4) [2]: ").strip() or '2'
    priority_map = {
        '1': RulePriority.LOW,
        '2': RulePriority.MEDIUM,
        '3': RulePriority.HIGH,
        '4': RulePriority.CRITICAL
    }
    priority = priority_map.get(priority_choice, RulePriority.MEDIUM)
    
    # Condition
    print("\nCondition:")
    print("  1. Always apply")
    print("  2. File pattern (regex)")
    print("  3. File type (extensions)")
    print("  4. Keyword in prompt")
    condition_choice = input("Select condition (1-4) [1]: ").strip() or '1'
    condition_map = {
        '1': MatchCondition.ALWAYS,
        '2': MatchCondition.FILE_PATTERN,
        '3': MatchCondition.FILE_TYPE,
        '4': MatchCondition.KEYWORD
    }
    condition = condition_map.get(condition_choice, MatchCondition.ALWAYS)
    
    # Condition-specific inputs
    pattern = None
    keywords = []
    file_types = []
    
    if condition == MatchCondition.FILE_PATTERN:
        pattern = input("File pattern (regex, e.g., '.*test.*\\.py$'): ").strip()
    elif condition == MatchCondition.FILE_TYPE:
        file_types_input = input("File types (comma-separated, e.g., '.py,.js'): ").strip()
        file_types = [ft.strip() for ft in file_types_input.split(',')]
    elif condition == MatchCondition.KEYWORD:
        keywords_input = input("Keywords (comma-separated, e.g., 'api,endpoint'): ").strip()
        keywords = [kw.strip() for kw in keywords_input.split(',')]
    
    # Create rule
    rule = SteeringRule(
        id=rule_id,
        name=name,
        description=description,
        instructions=instructions,
        priority=priority,
        condition=condition,
        pattern=pattern,
        keywords=keywords,
        file_types=file_types
    )
    
    # Confirm
    print("\n" + "=" * 80)
    print("Rule Preview:")
    print("=" * 80)
    print(f"ID: {rule.id}")
    print(f"Name: {rule.name}")
    print(f"Priority: {rule.priority.value}")
    print(f"Condition: {rule.condition.value}")
    print(f"Instructions:\n{rule.instructions}")
    print("=" * 80)
    
    confirm = input("\nSave this rule? (y/n): ").strip().lower()
    
    if confirm == 'y':
        if manager.add_rule(rule):
            print(f"✅ Rule added successfully!")
        else:
            print(f"❌ Failed to add rule")
    else:
        print("Cancelled")


def cmd_validate(args, manager: SteeringManager):
    """Validate steering files."""
    print("Validating steering files...")
    print()
    
    try:
        rules = manager.load_rules(force_reload=True)
        
        print(f"✅ Successfully loaded {len(rules)} rules")
        
        # Check for issues
        issues = []
        
        # Check for duplicate IDs
        ids = {}
        for rule in rules:
            if rule.id in ids:
                issues.append(f"Duplicate rule ID: {rule.id}")
            ids[rule.id] = rule
        
        # Check for empty instructions
        for rule in rules:
            if not rule.instructions.strip():
                issues.append(f"Empty instructions in rule: {rule.id}")
        
        # Check for broken patterns
        for rule in rules:
            if rule.condition == MatchCondition.FILE_PATTERN and rule.pattern:
                try:
                    import re
                    re.compile(rule.pattern)
                except re.error as e:
                    issues.append(f"Invalid pattern in rule {rule.id}: {e}")
        
        if issues:
            print("\n⚠️  Issues found:")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print("\n✅ No issues found")
        
        # Show statistics
        stats = manager.get_statistics()
        print(f"\nStatistics:")
        print(f"  Total rules: {stats['total_rules']}")
        print(f"  Enabled: {stats['enabled_rules']}")
        print(f"  Disabled: {stats['disabled_rules']}")
        print(f"  By priority: {stats['by_priority']}")
        print(f"  By condition: {stats['by_condition']}")
        print(f"  By source: {stats['by_source']}")
        
    except Exception as e:
        print(f"❌ Validation failed: {e}")
        import traceback
        if args.verbose:
            traceback.print_exc()


def cmd_init(args, manager: SteeringManager):
    """Initialize steering with example files."""
    print("Initializing steering system...")
    print()
    
    manager.create_example_files()
    
    print(f"✅ Created example files:")
    print(f"  - {manager.steering_dir / 'example.yaml'}")
    print(f"  - {manager.project_root / 'AGENTS.md.example'}")
    print()
    print("To use these files:")
    print(f"  1. Review and edit: {manager.steering_dir / 'example.yaml'}")
    print(f"  2. Rename AGENTS.md.example to AGENTS.md")
    print(f"  3. Run: python -m src.steering_cli list")


def cmd_remove(args, manager: SteeringManager):
    """Remove a steering rule."""
    rule_id = args.rule_id
    
    # Show rule first
    rule = manager.get_rule_by_id(rule_id)
    if not rule:
        print(f"❌ Rule not found: {rule_id}")
        return
    
    print(f"Rule to remove:")
    print(f"  ID: {rule.id}")
    print(f"  Name: {rule.name}")
    print(f"  Priority: {rule.priority.value}")
    print()
    
    confirm = input("Remove this rule? (y/n): ").strip().lower()
    
    if confirm == 'y':
        if manager.remove_rule(rule_id):
            print(f"✅ Rule removed")
        else:
            print(f"❌ Failed to remove rule")
    else:
        print("Cancelled")


def cmd_enable(args, manager: SteeringManager):
    """Enable a steering rule."""
    if manager.enable_rule(args.rule_id):
        print(f"✅ Rule enabled: {args.rule_id}")
    else:
        print(f"❌ Failed to enable rule")


def cmd_disable(args, manager: SteeringManager):
    """Disable a steering rule."""
    if manager.disable_rule(args.rule_id):
        print(f"✅ Rule disabled: {args.rule_id}")
    else:
        print(f"❌ Failed to disable rule")


def cmd_show(args, manager: SteeringManager):
    """Show details of a specific rule."""
    rule = manager.get_rule_by_id(args.rule_id)
    
    if not rule:
        print(f"❌ Rule not found: {args.rule_id}")
        return
    
    print("=" * 80)
    print(f"Rule: {rule.id}")
    print("=" * 80)
    print(f"Name: {rule.name}")
    print(f"Description: {rule.description}")
    print(f"Priority: {rule.priority.value}")
    print(f"Condition: {rule.condition.value}")
    print(f"Enabled: {'Yes' if rule.enabled else 'No'}")
    
    if rule.pattern:
        print(f"Pattern: {rule.pattern}")
    if rule.keywords:
        print(f"Keywords: {', '.join(rule.keywords)}")
    if rule.file_types:
        print(f"File types: {', '.join(rule.file_types)}")
    if rule.task_types:
        print(f"Task types: {', '.join(rule.task_types)}")
    if rule.source_file:
        print(f"Source: {rule.source_file}")
    
    print(f"\nInstructions:")
    print(rule.instructions)
    print("=" * 80)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Steering system CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    
    parser.add_argument(
        '--project-root',
        default='.',
        help='Project root directory (default: current directory)'
    )
    
    parser.add_argument(
        '--log-level',
        default='info',
        choices=['debug', 'info', 'warning', 'error'],
        help='Logging level (default: info)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Verbose output'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # List command
    list_parser = subparsers.add_parser('list', help='List all steering rules')
    list_parser.add_argument('--enabled-only', action='store_true', help='Only show enabled rules')
    list_parser.add_argument('--by-priority', action='store_true', help='Sort by priority')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='Test which rules match a prompt')
    test_parser.add_argument('prompt', help='Test prompt')
    test_parser.add_argument('--files', nargs='*', help='Test files')
    test_parser.add_argument('--show-injection', action='store_true', help='Show injected instructions')
    
    # Add command
    add_parser = subparsers.add_parser('add', help='Add a new rule interactively')
    
    # Remove command
    remove_parser = subparsers.add_parser('remove', help='Remove a rule')
    remove_parser.add_argument('rule_id', help='Rule ID to remove')
    
    # Enable/disable commands
    enable_parser = subparsers.add_parser('enable', help='Enable a rule')
    enable_parser.add_argument('rule_id', help='Rule ID to enable')
    
    disable_parser = subparsers.add_parser('disable', help='Disable a rule')
    disable_parser.add_argument('rule_id', help='Rule ID to disable')
    
    # Show command
    show_parser = subparsers.add_parser('show', help='Show rule details')
    show_parser.add_argument('rule_id', help='Rule ID to show')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Validate steering files')
    
    # Init command
    init_parser = subparsers.add_parser('init', help='Initialize with example files')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    # Setup logging
    setup_logging(args.log_level)
    
    # Initialize manager
    try:
        manager = SteeringManager(args.project_root)
    except Exception as e:
        print(f"❌ Failed to initialize steering manager: {e}")
        return 1
    
    # Execute command
    try:
        commands = {
            'list': cmd_list,
            'test': cmd_test,
            'add': cmd_add,
            'remove': cmd_remove,
            'enable': cmd_enable,
            'disable': cmd_disable,
            'show': cmd_show,
            'validate': cmd_validate,
            'init': cmd_init,
        }
        
        commands[args.command](args, manager)
        return 0
        
    except Exception as e:
        print(f"❌ Command failed: {e}")
        import traceback
        if args.verbose:
            traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())
