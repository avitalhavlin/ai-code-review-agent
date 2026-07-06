import os
from pathlib import Path

class FileService:
    @staticmethod
    def read_file(file_path: str) -> str:
        """Safely reads the contents of a local file."""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"The file at {file_path} does not exist.")
            
        if not path.is_file():
            raise ValueError(f"The path {file_path} is a directory, not a file.")
            
        try:
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception as e:
            raise IOError(f"Could not read file {file_path}: {e}")

    @staticmethod
    def get_language_from_extension(file_path: str) -> str:
        """Guesses the programming language based on the file extension."""
        ext = Path(file_path).suffix.lower()
        mapping = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.go': 'Go',
            '.java': 'Java',
            '.cpp': 'C++',
            '.cs': 'C#'
        }
        return mapping.get(ext, 'Unknown')