import builtins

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
