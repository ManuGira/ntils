"""Decorators to automatically generate CLI commands from functions."""
import sys
import functools
from pathlib import Path
from typing import Callable, Any


def cli_command(func: Callable) -> Callable:
    """
    Decorator that makes a function available as a CLI command.
    
    The function remains callable from code, but also gets a `_cli` method
    that can be used as a CLI entry point.
    
    Features:
    - Automatically generates help text from docstring
    - Validates that file paths exist (for parameters containing 'path' or 'file')
    - Handles optional parameters
    - Shows success/error messages
    - Preserves the original function for code use
    
    Example:
        @cli_command
        def dot2svg(dot_path: str, dst_path: str | None = None) -> str:
            '''Convert DOT file to SVG.'''
            # implementation
            return output_path
    
    Usage from CLI:
        # The decorator creates a _cli method automatically
        dot2svg._cli()  # Call this from CLI entry point
    
    Usage from code:
        # Original function still works normally
        result = dot2svg("file.dot")
    """
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        """Preserve original function behavior."""
        return func(*args, **kwargs)
    
    def cli_wrapper():
        """CLI entry point for the decorated function."""
        import inspect
        
        # Get function signature
        sig = inspect.signature(func)
        params = list(sig.parameters.values())
        
        # Extract docstring for help
        doc = func.__doc__ or f"Run {func.__name__}"
        help_text = doc.strip().split('\n')[0]  # First line of docstring
        
        # Build usage string
        usage_parts = [func.__name__]
        required_count = 0
        optional_count = 0
        
        for param in params:
            param_name = param.name.replace('_', '-')
            if param.default == inspect.Parameter.empty:
                usage_parts.append(f"<{param_name}>")
                required_count += 1
            else:
                usage_parts.append(f"[{param_name}]")
                optional_count += 1
        
        usage = f"Usage: {' '.join(usage_parts)}"
        
        # Check if we have enough arguments
        args_provided = len(sys.argv) - 1
        if args_provided < required_count:
            print(usage)
            if help_text:
                print(f"\n{help_text}")
            sys.exit(1)
        
        # Parse arguments
        func_args = []
        for i, param in enumerate(params):
            if i + 1 < len(sys.argv):
                arg_value = sys.argv[i + 1]
                
                # Validate file/path arguments exist (for required params only)
                if param.default == inspect.Parameter.empty:
                    if 'path' in param.name.lower() or 'file' in param.name.lower():
                        if not Path(arg_value).exists():
                            print(f"Error: File not found: {arg_value}")
                            sys.exit(1)
                
                func_args.append(arg_value)
            elif param.default != inspect.Parameter.empty:
                func_args.append(param.default)
            else:
                print(f"Error: Missing required argument: {param.name}")
                print(usage)
                sys.exit(1)
        
        # Execute the function
        try:
            result = func(*func_args)
            print(f"Success: {result}")
            return result
        except Exception as e:
            print(f"Error: {e}")
            import traceback
            traceback.print_exc()
            sys.exit(1)
    
    # Attach the CLI wrapper to the original function
    wrapper._cli = cli_wrapper
    
    return wrapper


def register_cli_commands(*functions: Callable) -> dict[str, Callable]:
    """
    Register multiple CLI commands and return a dictionary of command names to CLI wrappers.
    
    Args:
        *functions: Functions decorated with @cli_command
    
    Returns:
        Dictionary mapping command names to their CLI wrapper functions
    
    Example:
        # In your module:
        @cli_command
        def dot2svg(dot_path: str, dst_path: str | None = None) -> str:
            pass
        
        @cli_command  
        def dot2png(dot_path: str, dst_path: str | None = None) -> str:
            pass
        
        # In cli.py:
        from ntils import render
        COMMANDS = register_cli_commands(render.dot2svg, render.dot2png)
    """
    commands = {}
    for func in functions:
        if hasattr(func, '_cli'):
            commands[func.__name__] = func._cli
        else:
            raise ValueError(f"Function {func.__name__} is not decorated with @cli_command")
    return commands
