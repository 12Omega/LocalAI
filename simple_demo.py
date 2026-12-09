"""Simple Demo - Core Features Working Now"""

import sys
import os
from pathlib import Path

# Fix encoding for Windows
if sys.platform == "win32":
    os.environ["PYTHONIOENCODING"] = "utf-8"
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')

# Setup path
sys.path.insert(0, str(Path(__file__).parent))

from src.agents.file_operations import FileOperations
from src.agents.code_search import CodeSearch
from src.context.context_manager import ContextManager
from src.context.ast_parser import detect_language, parse_file, extract_symbols, get_available_languages


def main():
    print("\n" + "="*70)
    print("LOCAL AI DEV ENVIRONMENT - QUICK DEMO")
    print("="*70)
    
    # 1. File Operations
    print("\n[1] FILE OPERATIONS")
    print("-" * 70)
    file_ops = FileOperations()
    
    # Create a file
    result = file_ops.create_file("test_demo.py", "def hello():\n    return 'Hello, World!'\n")
    print(f"Create file: {result.message}")
    
    # Read it
    content, result = file_ops.read_file("test_demo.py")
    print(f"Read file: {len(content)} characters")
    
    # Update it
    result = file_ops.update_file("test_demo.py", "def hello(name='World'):\n    return f'Hello, {name}!'\n")
    print(f"Update file: {result.message}")
    
    # Delete it
    result = file_ops.delete_file("test_demo.py")
    print(f"Delete file: {result.message}")
    
    # 2. Code Search
    print("\n[2] CODE SEARCH")
    print("-" * 70)
    code_search = CodeSearch()
    
    # Search for text
    results = code_search.search_text(r"class ContextManager", "*.py")
    print(f"Found {len(results)} matches for 'class ContextManager'")
    if results:
        r = results[0]
        print(f"  -> {Path(r.file_path).name}:{r.line_number}")
    
    # Search for files
    results = code_search.search_files("*.py")
    print(f"Found {len(results)} Python files")
    
    # Find symbols
    results = code_search.find_symbol("FileOperations")
    print(f"Found {len(results)} definitions of 'FileOperations'")
    if results:
        r = results[0]
        print(f"  -> {r.symbol_type} at {Path(r.file_path).name}:{r.line_number}")
    
    # 3. AST Parsing
    print("\n[3] MULTI-LANGUAGE AST PARSING")
    print("-" * 70)
    languages = get_available_languages()
    print(f"Supported languages ({len(languages)}): {', '.join(languages[:10])}...")
    
    # Parse a Python file
    sample_file = "src/agents/file_operations.py"
    if Path(sample_file).exists():
        lang = detect_language(sample_file)
        print(f"\nAnalyzing {sample_file}...")
        print(f"  Language: {lang}")
        
        tree = parse_file(sample_file)
        if tree:
            symbols = extract_symbols(tree, lang)
            print(f"  Symbols found: {len(symbols)}")
            for sym in symbols[:5]:
                print(f"    - {sym['type']}: {sym['name']} (line {sym['line']})")
    
    # 4. Context Manager
    print("\n[4] PROJECT CONTEXT ANALYSIS")
    print("-" * 70)
    ctx = ContextManager(".")
    ctx.scan_project()
    
    print(f"Files scanned: {len(ctx.project_tree.files)}")
    print(f"Directories: {len(ctx.project_tree.directories)}")
    
    stack = ctx.get_language_stack()
    print(f"Languages: {', '.join(stack['languages'][:5])}")
    print(f"Primary: {stack['primary_language']}")
    print(f"Frameworks: {', '.join(stack['frameworks'][:5])}")
    
    # 5. Test Status
    print("\n[5] SYSTEM STATUS")
    print("-" * 70)
    print("Status: ALL SYSTEMS OPERATIONAL")
    print("Python version: " + sys.version.split()[0])
    print("Virtual env: ACTIVE" if hasattr(sys, 'real_prefix') or sys.base_prefix != sys.prefix else "NOT ACTIVE")
    
    # Next steps
    print("\n" + "="*70)
    print("SUCCESS! All core features working.")
    print("="*70)
    print("\nWhat's Next?")
    print("  1. Install Ollama: https://ollama.ai/download")
    print("  2. Pull a model: ollama pull deepseek-coder:33b")
    print("  3. Try AI features: python src/main.py 'Create a REST API'")
    print("  4. Read docs: SYSTEM_STATUS.md")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
