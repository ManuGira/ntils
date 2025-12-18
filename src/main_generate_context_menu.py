"""
Generate Windows Registry entries for ntils context menu integration.

This script creates .reg files that add ntils commands to the Windows Explorer
right-click context menu.
"""
import sys
from pathlib import Path


def get_ntils_path():
    """Get the absolute path to the ntils project."""
    script_path = Path(__file__).resolve()
    return script_path.parent.parent


def find_uv_executable():
    """Find the uv executable path."""
    import shutil
    
    # Try to find uv in PATH
    uv_path = shutil.which('uv')
    if uv_path:
        return Path(uv_path)
    
    # Common installation locations
    common_paths = [
        Path.home() / 'scoop' / 'shims' / 'uv.exe',
        Path.home() / '.cargo' / 'bin' / 'uv.exe',
        Path.home() / 'AppData' / 'Local' / 'Programs' / 'uv' / 'uv.exe',
    ]
    
    for path in common_paths:
        if path.exists():
            return path
    
    return None


def generate_context_menu_reg(output_path: Path = None):
    """Generate a .reg file for Windows context menu integration."""
    ntils_path = get_ntils_path()
    
    if output_path is None:
        output_path = ntils_path / "src"  / "ntils_ContextMenu.reg"
    
    # Find uv executable
    uv_path = find_uv_executable()
    if not uv_path:
        raise FileNotFoundError("Could not find uv.exe. Please ensure uv is installed.")
    
    # For registry format, we need to escape backslashes
    ntils_path_str = str(ntils_path).replace("\\", "\\\\")
    uv_path_str = str(uv_path).replace("\\", "\\\\")
    
    # Simple approach: Create individual menu items with ntils prefix
    # This avoids the complexity of cascading menus
    reg_content = f"""Windows Registry Editor Version 5.00

; ntils Context Menu Integration (Current User - No Admin Required)
; Right-click on files to access ntils commands
; Uses HKEY_CURRENT_USER for non-admin installation

; ntils: DOT to SVG
[HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.dot2svg]
@="ntils: DOT → SVG"
"Icon"="imageres.dll,-109"

[HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.dot2svg\\command]
@="\\"{uv_path_str}\\" run --project \\"{ntils_path_str}\\" dot2svg \\"%1\\""

; ntils: DOT to PNG
[HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.dot2png]
@="ntils: DOT → PNG"
"Icon"="imageres.dll,-109"

[HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.dot2png\\command]
@="\\"{uv_path_str}\\" run --project \\"{ntils_path_str}\\" dot2png \\"%1\\""

; ntils: SVG to PNG
[HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.svg2png]
@="ntils: SVG → PNG"
"Icon"="imageres.dll,-109"

[HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.svg2png\\command]
@="\\"{uv_path_str}\\" run --project \\"{ntils_path_str}\\" svg2png \\"%1\\""

; ntils: PlantUML to SVG
[HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.puml2svg]
@="ntils: PlantUML → SVG"
"Icon"="imageres.dll,-109"

[HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.puml2svg\\command]
@="\\"{uv_path_str}\\" run --project \\"{ntils_path_str}\\" puml2svg \\"%1\\""
"""
    print("writing...")
    with open(output_path, 'w', encoding='utf-16le') as f:
        # Write BOM for UTF-16 LE (required by .reg files)
        f.write('\ufeff')
        f.write(reg_content)
    
    print(f"✅ Generated: {output_path}")
    return output_path


def generate_uninstall_reg(output_path: Path = None):
    """Generate a .reg file to remove the context menu integration."""
    ntils_path = get_ntils_path()
    
    if output_path is None:
        output_path = ntils_path / "src" / "ntils_ContextMenu_Uninstall.reg"
    
    reg_content = """Windows Registry Editor Version 5.00

; Remove ntils Context Menu Integration (Current User)

[-HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.dot2svg]
[-HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.dot2png]
[-HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.svg2png]
[-HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils.puml2svg]
[-HKEY_CURRENT_USER\\Software\\Classes\\*\\shell\\ntils]
"""
    
    with open(output_path, 'w', encoding='utf-16le') as f:
        f.write('\ufeff')
        f.write(reg_content)
    
    print(f"✅ Generated: {output_path}")
    return output_path


def main():
    """Generate registry files for context menu integration."""
    print("ntils Context Menu Generator")
    print("=" * 50)
    
    try:
        uv_path = find_uv_executable()
        if uv_path:
            print(f"Found uv: {uv_path}")
        else:
            print("❌ Error: Could not find uv.exe")
            print("Please ensure uv is installed and in your PATH")
            sys.exit(1)
        
        install_file = generate_context_menu_reg()
        uninstall_file = generate_uninstall_reg()
        
        print("\n" + "=" * 50)
        print("✅ Registry files generated successfully!")
        print("\nTo install the context menu:")
        print(f"  1. Double-click: {install_file.name}")
        print("  2. Click 'Yes' to allow registry changes")
        print("  3. Right-click any file to see the ntils menu")
        
        print("\nTo uninstall:")
        print(f"  1. Double-click: {uninstall_file.name}")
        print("  2. Click 'Yes' to confirm")
        
        print("\n✅ No Administrator privileges required!")
        print("   (Uses HKEY_CURRENT_USER for current user only)")
        
        print("\n⚠️  You may need to restart Windows Explorer to see changes:")
        print("   Task Manager → Windows Explorer → Right-click → Restart")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()