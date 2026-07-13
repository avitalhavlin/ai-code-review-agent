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
    def read_path(target_path: str) -> list[dict[str, str]]:
        """Read one file or all supported code files inside a directory."""
        path = Path(target_path)

        if not path.exists():
            raise FileNotFoundError(f"The path at {target_path} does not exist.")

        if path.is_file():
            return [{
                "path": str(path),
                "content": FileService.read_file(str(path)),
                "language": FileService.get_language_from_extension(str(path)),
            }]

        if not path.is_dir():
            raise ValueError(f"The path {target_path} is not a valid file or directory.")

        supported_extensions = {".py", ".js", ".ts", ".go", ".java", ".cpp", ".cs"}
        ignored_dirs = {".git", ".venv", "venv", "node_modules", "__pycache__"}
        items: list[dict[str, str]] = []

        for file_path in sorted(path.rglob("*")):
            if not file_path.is_file():
                continue
            if any(part in ignored_dirs for part in file_path.parts):
                continue
            if file_path.suffix.lower() not in supported_extensions:
                continue

            items.append({
                "path": str(file_path),
                "content": FileService.read_file(str(file_path)),
                "language": FileService.get_language_from_extension(str(file_path)),
            })

        return items

    @staticmethod
    def get_language_from_extension(file_path: str) -> str:
        """Guesses the programming language based on the file extension."""
        ext = Path(file_path).suffix.lower()
        mapping = {
            ".py": "Python",
            ".js": "JavaScript",
            ".ts": "TypeScript",
            ".go": "Go",
            ".java": "Java",
            ".cpp": "C++",
            ".cs": "C#",
        }
        return mapping.get(ext, "Unknown")
