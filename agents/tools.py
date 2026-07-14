import os
import subprocess
import fnmatch

def list_project_files(exclude_dirs=None) -> str:
    """
    Returns a tree-like list of all files in the project.
    Use this to understand the workspace structure and find which files exist.
    """
    if exclude_dirs is None:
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
        
    return f"Search results for '{query}':\n" + "\n".join(results[:50]) # Limit to 50 results to prevent context bloat

def read_file(filepath: str) -> str:
    """Reads a file. Filepath should be relative to project root (e.g. 'src/services/file_service.py')"""
    # Guardrail: Prevent the agent from escaping your project directory
    normalized_path = os.path.normpath(filepath)
    if normalized_path.startswith("..") or os.path.isabs(normalized_path):
        return "Error: You can only read files within the active project workspace."
        
    with open(normalized_path, 'r', encoding='utf-8') as f:
        return f.read()

def write_file(filepath: str, content: str) -> str:
    """Writes code back to the application."""
    normalized_path = os.path.normpath(filepath)
    if normalized_path.startswith("..") or os.path.isabs(normalized_path):
        return "Error: You can only write files within the active project workspace."

    with open(normalized_path, 'w', encoding='utf-8') as f:
        f.write(content)
    return f"Successfully updated {filepath}"
def run_terminal_command(command: str) -> str:
    """Runs a terminal command (like 'pytest' or 'python script.py') and returns output."""
    try:
        # Run command safely in the current workspace directory
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=30
        )
        return f"STDOUT:\n{result.stdout}\n\nSTDERR:\n{result.stderr}"
    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 30 seconds."