"""Dynamic command-line interface for ntils.

This CLI automatically discovers all commands registered in pyproject.toml
that use the @cli_command decorator.
"""
import sys
import importlib
from pathlib import Path


def _load_pyproject_toml():
    """Load and parse pyproject.toml to discover registered commands."""
    try:
        import tomllib  # Python 3.11+
    except ImportError:
        import tomli as tomllib  # Fallback for older Python
    
    # Find pyproject.toml (should be in the project root)
    current_file = Path(__file__)
    project_root = current_file.parent.parent.parent
    pyproject_path = project_root / "pyproject.toml"
    
    if not pyproject_path.exists():
        return {}
    
    with open(pyproject_path, "rb") as f:
        data = tomllib.load(f)
    
    return data.get("project", {}).get("scripts", {})


def _parse_entry_point(entry_point: str):
    """
    Parse an entry point string like 'ntils.render:dot2svg._cli'
    Returns (module_path, function_chain) like ('ntils.render', ['dot2svg', '_cli'])
    """
    module_path, _, func_path = entry_point.partition(":")
    func_chain = func_path.split(".")
    return module_path, func_chain


def _get_function_from_entry_point(entry_point: str):
    """
    Import and return the function from an entry point string.
    Returns tuple: (cli_callable, original_function)
    """
    module_path, func_chain = _parse_entry_point(entry_point)
    
    try:
        module = importlib.import_module(module_path)
        
        # Get the original function (walk the chain, but stop before ._cli)
        original_func = module
        for attr in func_chain[:-1]:  # Stop before ._cli
            original_func = getattr(original_func, attr)
        
        # Get the CLI callable (walk the full chain)
        cli_func = module
        for attr in func_chain:
            cli_func = getattr(cli_func, attr)
        
        return cli_func, original_func
    except (ImportError, AttributeError) as e:
        print(f"Warning: Could not load {entry_point}: {e}")
        return None, None


def _discover_commands():
    """
    Discover all CLI commands from pyproject.toml.
    Returns dict of {command_name: (cli_callable, original_function)}
    """
    scripts = _load_pyproject_toml()
    commands = {}
    
    for cmd_name, entry_point in scripts.items():
        # Skip if it doesn't look like a CLI command (e.g., main entry point)
        if "._cli" not in entry_point:
            continue
        
        cli_func, original_func = _get_function_from_entry_point(entry_point)
        if cli_func and callable(cli_func):
            commands[cmd_name] = (cli_func, original_func)
    
    return commands


def main():
    """Main CLI entry point that dynamically dispatches to commands."""
    # Discover all available commands
    commands = _discover_commands()
    
    if len(sys.argv) < 2:
        print("Usage: ntils <command> [args...]")
        print("\nAvailable commands:")
        
        # Group commands by category (based on module name)
        categorized = {}
        for cmd_name, (cli_func, original_func) in sorted(commands.items()):
            # Try to get module name for categorization
            module_name = "other"
            if hasattr(original_func, '__module__'):
                parts = original_func.__module__.split('.')
                if len(parts) > 1:
                    module_name = parts[-1]  # e.g., 'render' from 'ntils.render'
            
            if module_name not in categorized:
                categorized[module_name] = []
            
            # Get docstring from original function
            doc = original_func.__doc__ or "No description available"
            info = doc.strip().split('\n')[0]
            categorized[module_name].append((cmd_name, info))
        
        # Print categorized commands
        for category, cmds in sorted(categorized.items()):
            print(f"\n{category.capitalize()} commands:")
            for cmd_name, info in cmds:
                print(f"  {cmd_name:<15} - {info}")
        
        print("\nRun 'ntils <command> --help' or 'ntils <command>' for usage info")
        sys.exit(1)
    
    command_name = sys.argv[1]
    
    if command_name not in commands:
        print(f"Error: Unknown command '{command_name}'")
        print(f"\nAvailable commands: {', '.join(sorted(commands.keys()))}")
        sys.exit(1)
    
    # Execute the command by modifying sys.argv and calling the CLI wrapper
    cli_func, _ = commands[command_name]
    sys.argv = [f"ntils {command_name}"] + sys.argv[2:]
    cli_func()


if __name__ == "__main__":
    main()
