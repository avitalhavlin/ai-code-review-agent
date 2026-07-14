import os
import subprocess
import fnmatch
from typing import List, Optional  # Use legacy typing for 100% SDK compatibility

def list_project_files() -> str:
    """
    Returns a list of all files in the project.
    Use this to understand the workspace structure and find which files exist.
    """
    exclude_dirs = [".git", "__pycache__", ".venv", "venv", "node_modules", "build", "dist"]
        
    project_files = []
    for root, dirs, files in os.walk("."):
        # Skip excluded directories
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        
        for file in files:
            # Skip compiled python files
            if file.endswith((".pyc", ".pyo")):
                continue
            rel_path = os.path.relpath(os.path.join(root, file), ".")
            project_files.append(rel_path)
            
    if not project_files:
        return "No files found in the project directory."
        
    return "Files found in this project:\n" + "\n".join(project_files)


def find_in_files(query: str, extension_pattern: str = "*.py") -> str:
    """
    Searches for a specific text string or keyword across all matching files in the project.
    Use this to find where a variable, function, or bug keyword is referenced.
    """
    results = []
    exclude_dirs = [".git", "__pycache__", ".venv", "venv"]
    
    for root, dirs, files in os.walk("."):
        dirs[:] = [d for d in dirs if d not in exclude_dirs]
        for file in fnmatch.filter(files, extension_pattern):
            full_path = os.path.join(root, file)
            try:
                with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                    for line_num, line in enumerate(f, 1):
                        if query in line:
                            clean_line = line.strip()
                            results.append(f"{full_path}:{line_num} -> {clean_line}")
            except Exception as e:
                continue
                
    if not results:
        return f"No occurrences of '{query}' found."
        
    return f"Search results for '{query}':\n" + "\n".join(results[:50])


def read_file(filepath: str) -> str:
    """
    Reads the content of a file in the workspace.
    Use this to inspect the source code of a file that needs fixing.
    """
    normalized_path = os.path.normpath(filepath)
    if normalized_path.startswith("..") or os.path.isabs(normalized_path):
        return "Error: You can only read files within the active project workspace."
        
    try:
        with open(normalized_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: File '{filepath}' not found."
    except Exception as e:
        return f"Error reading file: {str(e)}"


def write_file(filepath: str, content: str) -> str:
    """
    Writes or overwrites content to a file in the workspace.
    Use this to apply bug fixes or write tests.
    """
    normalized_path = os.path.normpath(filepath)
    if normalized_path.startswith("..") or os.path.isabs(normalized_path):
        return "Error: You can only write files within the active project workspace."

    try:
        os.makedirs(os.path.dirname(normalized_path), exist_ok=True)
        with open(normalized_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully wrote/updated {filepath}"
    except Exception as e:
        return f"Error writing file: {str(e)}"


def run_terminal_command(command: str) -> str:
    """
    Runs a terminal command (like 'pytest' or 'python -m pytest') and returns output.
    Use this to check if your fixes resolved the bug or passed tests.
    """
    forbidden = ["rm ", "rmdir", "del ", "format", "mkfs"]
    if any(f in command.lower() for f in forbidden):
        return "Error: Run command rejected. Destructive commands are not allowed."

    try:
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=30
        )
        output = []
        if result.stdout:
            output.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output.append(f"STDERR:\n{result.stderr}")
        
        return "\n\n".join(output) if output else "Command executed successfully with no output."
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 30 seconds."
    except Exception as e:
        return f"Error executing command: {str(e)}"