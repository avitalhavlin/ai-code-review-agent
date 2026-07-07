from pathlib import Path

from src.services.report_service import ReportService


def test_save_review_creates_reports_folder_and_file(tmp_path):
    reports_dir = tmp_path / "reports"
    service = ReportService(reports_dir=reports_dir)

    report_path = service.save_review("src/app.py", "### Code Overview\nLooks good.")

    assert reports_dir.is_dir()
    assert report_path == reports_dir / "review_app_py.md"
    assert report_path.exists()

    report_text = report_path.read_text(encoding="utf-8")
    assert "# AI Code Review Report: app.py" in report_text
    assert "**Reviewed file:** `src/app.py`" in report_text
    assert "### Code Overview\nLooks good." in report_text


def test_report_filename_is_safe_for_unusual_file_names(tmp_path):
    service = ReportService(reports_dir=tmp_path)

    report_path = service.save_review(Path("some folder/My App.test.py"), "Review")

    assert report_path.name == "review_my_app_test_py.md"
