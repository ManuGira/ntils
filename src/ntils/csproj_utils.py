from typing import Optional
import os
import re
import subprocess
from . import file_utils


def dotnet_build(path: str) -> None:
    """
    Build the solution or project using dotnet CLI.
    Args:
        path (str): Path to the solution (.sln) or project (.csproj) file.
    """
    try:
        print(f"Building {path}...")
        subprocess.run(
            ["dotnet", "build", path, "--configuration", "Debug"],
            check=True,
        )
        print("Build completed successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Build failed: {e}")
        exit(1)

def dotnet_build_if_needed(csproj_path: str, crc32_file_path: Optional[str] = None):
    """
    Builds the csproj file using dotnet build if there are changes in the project directory.
    Uses a CRC32 checksum to detect changes.
    Returns the path to the CRC32 file used.

    Args:
        csproj_path (str): Path to the .csproj file.
        crc32_file_path (Optional[str]): Path to the file storing the previous CRC32 checksum.
                                        If None, defaults to .crc32_<csproj_folder>.txt
    """
    csproj_folder_path = os.path.dirname(csproj_path)
    csproj_folder = os.path.basename(csproj_folder_path)

    if crc32_file_path is None:
        crc32_file_path = f".{csproj_folder}.crc32.txt"

    if file_utils.compare_crc32(csproj_folder_path, crc32_file_path):
        print(f"No changes detected in {csproj_folder}, skipping build.")
        return crc32_file_path

    dotnet_build(csproj_path)
    current_crc32 = file_utils.compute_folder_crc32(csproj_folder_path)
    with open(crc32_file_path, "w", encoding="utf-8") as f:
        f.write(f"{current_crc32:08x}")

    return crc32_file_path

def get_assembly_name(csproj_path: str) -> str:
    csproj_name = os.path.splitext(os.path.basename(csproj_path))[0]
    with open(csproj_path, "r", encoding="utf-8") as f:
        content = f.read()
    match = re.search(r"<AssemblyName>(.*?)</AssemblyName>", content, re.IGNORECASE)
    if match is None:
        return csproj_name

    assembly_name = match.group(1).strip()
    return assembly_name

def get_target_frameworks(csproj_path: str) -> list[str]:
    """
    Reads the csproj file and finds the value enclosed in <TargetFramework>...</TargetFramework>
    Multiple frameworks can be specified separated by semicolons.
    """
    with open(csproj_path, "r", encoding="utf-8") as f:
        content = f.read()
    match = re.search(r"<TargetFramework>(.*?)</TargetFramework>", content, re.IGNORECASE)
    if match is None:
        return []

    target_frameworks = match.group(1).strip()
    target_frameworks = target_frameworks.split(";")
    return target_frameworks


def get_exe_path(csproj_path: str) -> Optional[str]:
    csproj_folder = os.path.dirname(csproj_path)
    assembly_name = get_assembly_name(csproj_path)

    target_frameworks = get_target_frameworks(csproj_path)
    if not target_frameworks:
        print(f"No TargetFramework found in {csproj_path}")
        return None

    target_framework = target_frameworks[0]
    exe_path = f"{csproj_folder}\\bin\\Debug\\{target_framework}\\{assembly_name}.exe"
    return exe_path


def run_exe(csproj_path: str, args: Optional[list[str]] = None) -> None:
    try:
        if args is None:
            args = []

        app_name = os.path.splitext(os.path.basename(csproj_path))[0]
        exe_path = get_exe_path(csproj_path)

        print(f"Running {app_name}: {exe_path}")
        subprocess.run([exe_path] + args, check=True)
        print(f"{app_name} executed successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Failed to run UMLGenerator: {e}")
        exit(1)


def run(csproj_parth, args: Optional[list[str]] = None, crc32_file_path:Optional[str]=None) -> None:
    """
    Builds the csproj if needed and runs the resulting executable with the specified arguments.
    Args:
        csproj_parth (str): Path to the .csproj file.
        args (Optional[list[str]]): List of arguments to pass to the executable.
        crc32_file_path (Optional[str]): Path to the file storing the previous CRC32 checksum.
                                        If None, defaults to .crc32_<csproj_folder>.txt
    """
    dotnet_build_if_needed(csproj_parth, crc32_file_path)
    run_exe(csproj_parth, args)

