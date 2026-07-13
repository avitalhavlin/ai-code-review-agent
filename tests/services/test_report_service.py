from src.services.report_service import ReportService


def test_build_report_filename_sanitizes_source_name():
    assert ReportService._build_report_filename("C:/work/My File!.py") == "review_my_file_py.md"


def test_build_report_filename_uses_fallback_for_blank_name():
    assert ReportService._build_report_filename("!!!") == "review_untitled.md"


def test_save_review_creates_report_with_metadata(tmp_path):
    reports_dir = tmp_path / "generated" / "reports"
    service = ReportService(reports_dir)

    report_path = service.save_review("src/example.py", "  ## Findings\n\nAll good.  ")

    assert report_path == reports_dir / "review_example_py.md"
    content = report_path.read_text(encoding="utf-8")
    assert "# AI Code Review Report: example.py" in content
    assert "**Reviewed file:** `src/example.py`" in content
    assert content.endswith("## Findings\n\nAll good.\n")


def test_save_folder_review_creates_combined_report(tmp_path):
    reports_dir = tmp_path / "generated" / "reports"
    service = ReportService(reports_dir)

    reviews = [
        {"path": "src/example.py", "review": "## Findings\n\nAll good."},
        {"path": "src/other.py", "review": "## Findings\n\nNeeds work."},
    ]

    report_path = service.save_folder_review("src", reviews)

    assert report_path == reports_dir / "review_src.md"
    content = report_path.read_text(encoding="utf-8")
    assert "# AI Code Review Report: src" in content
    assert "## 1) src/example.py" in content
    assert "## 2) src/other.py" in content
