import builtins
from pathlib import Path

import pytest

from src.services.file_service import FileService


def test_read_file_returns_utf8_content(tmp_path):
    source = tmp_path / "example.py"
    source.write_text("print('hello')\n", encoding="utf-8")

    assert FileService.read_file(str(source)) == "print('hello')\n"


def test_read_file_rejects_missing_path(tmp_path):
    with pytest.raises(FileNotFoundError, match="does not exist"):
        FileService.read_file(str(tmp_path / "missing.py"))


def test_read_file_rejects_directory(tmp_path):
    with pytest.raises(ValueError, match="directory"):
        FileService.read_file(str(tmp_path))


def test_read_file_wraps_permission_errors(tmp_path, monkeypatch):
    source = tmp_path / "private.py"
    source.write_text("secret", encoding="utf-8")

    def deny_open(*args, **kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(builtins, "open", deny_open)

    with pytest.raises(OSError, match="Could not read file"):
        FileService.read_file(str(source))


def test_read_path_collects_code_files_from_directory(tmp_path):
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    (src_dir / "main.py").write_text("print('hello')\n", encoding="utf-8")
    (src_dir / "helper.js").write_text("console.log('hi');\n", encoding="utf-8")
    (src_dir / "notes.txt").write_text("ignore me", encoding="utf-8")

    nested_dir = src_dir / "nested"
    nested_dir.mkdir()
    (nested_dir / "extra.py").write_text("value = 1\n", encoding="utf-8")

    items = FileService.read_path(str(src_dir))

    assert len(items) == 3
    assert sorted(Path(item["path"]).name for item in items) == ["extra.py", "helper.js", "main.py"]
    assert {item["language"] for item in items} == {"Python", "JavaScript"}


@pytest.mark.parametrize(
    ("file_name", "language"),
    [
        ("main.py", "Python"),
        ("COMPONENT.TS", "TypeScript"),
        ("program.cpp", "C++"),
        ("README", "Unknown"),
    ],
)
def test_get_language_from_extension(file_name, language):
    assert FileService.get_language_from_extension(file_name) == language
