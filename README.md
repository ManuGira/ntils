# ntils

A collection of tools and utilities for development workflows.

## Installation

This project uses `uv` for dependency management. No manual installation required!

```bash
# Run commands directly with uv
uv run dot2svg myfile.dot
uv run dot2png myfile.dot
```

## Available Commands

### Render Commands

Convert between different file formats:

- **`dot2svg`** - Convert DOT files to SVG using Graphviz
- **`dot2png`** - Convert DOT files to PNG using Graphviz
- **`svg2png`** - Convert SVG files to PNG using Inkscape
- **`puml2svg`** - Convert PlantUML files to SVG

#### Usage Examples

```bash
# Convert DOT to SVG
uv run dot2svg myfile.dot
uv run dot2svg myfile.dot output.svg

# Convert DOT to PNG
uv run dot2png myfile.dot

# Using the main ntils command
uv run ntils render dot2svg myfile.dot
```

## Using from Code

All CLI commands are also available as Python functions:

```python
from ntils.render import dot2svg, dot2png, svg2png

# Use them in your code
result = dot2svg("myfile.dot")
result = dot2png("myfile.dot", "output.png")
```

## Adding New CLI Commands

The project uses a custom `@cli_command` decorator that automatically creates CLI wrappers for functions. The CLI dynamically discovers all registered commands from `pyproject.toml`.

### Step 1: Decorate Your Function

Add the `@cli_command` decorator to any function you want to expose as a CLI:

```python
from ntils.cli_decorators import cli_command

@cli_command
def my_new_tool(input_file: str, output: str | None = None) -> str:
    """Does something awesome."""
    # Your implementation here
    return result
```

### Step 2: Register in pyproject.toml

Add an entry point in `pyproject.toml`:

```toml
[project.scripts]
my-tool = "ntils.mymodule:my_new_tool._cli"
```

### That's it! 

Your function is now available in three ways:
- ✅ As a standalone command: `uv run my-tool input.txt`
- ✅ Via the main CLI: `uv run ntils my-tool input.txt`
- ✅ From Python code: `from ntils.mymodule import my_new_tool`

The CLI automatically:
- 🔍 Discovers all commands from `pyproject.toml` (no manual registration needed!)
- 📚 Generates help text from function docstrings
- ✅ Validates that file paths exist (for parameters containing 'path' or 'file')
- 🎯 Handles optional parameters (parameters with default values)
- 💬 Shows usage information if arguments are missing
- 📝 Displays success/error messages
- 🗂️ Groups commands by module for better organization

## Development

For more detailed information about the CLI decorator system, see [docs/CLI_DECORATOR_GUIDE.md](docs/CLI_DECORATOR_GUIDE.md).
