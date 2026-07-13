from datetime import datetime
from pathlib import Path
import re


class ReportService:
    def __init__(self, reports_dir: str | Path | None = None):
        project_root = Path(__file__).resolve().parents[2]
        self.reports_dir = Path(reports_dir) if reports_dir else project_root / "reports"

    def save_review(self, reviewed_file_path: str, review_markdown: str) -> Path:
        """Saves a code review as a markdown file and returns the report path."""
        self.reports_dir.mkdir(parents=True, exist_ok=True)

        report_path = self.reports_dir / self._build_report_filename(reviewed_file_path)
        report_path.write_text(
            self._build_report_content(reviewed_file_path, review_markdown),
            encoding="utf-8",
        )
        return report_path

    def save_folder_review(self, reviewed_path: str, reviews: list[dict[str, str]]) -> Path:
        """Saves a consolidated review for every file in a folder."""
        self.reports_dir.mkdir(parents=True, exist_ok=True)

        report_path = self.reports_dir / self._build_report_filename(reviewed_path)
        report_path.write_text(
            self._build_folder_report_content(reviewed_path, reviews),
            encoding="utf-8",
        )
        return report_path

    @staticmethod
    def _build_report_filename(reviewed_file_path: str) -> str:
        source_name = Path(reviewed_file_path).name
        safe_name = re.sub(r"[^A-Za-z0-9]+", "_", source_name).strip("_").lower()
        if not safe_name:
            safe_name = "untitled"
        return f"review_{safe_name}.md"

    @staticmethod
    def _build_report_content(reviewed_file_path: str, review_markdown: str) -> str:
        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        reviewed_file_name = Path(reviewed_file_path).name

        return (
            f"# AI Code Review Report: {reviewed_file_name}\n\n"
            f"**Reviewed file:** `{reviewed_file_path}`\n\n"
            f"**Generated at:** {generated_at}\n\n"
            "---\n\n"
            f"{review_markdown.strip()}\n"
        )

    @staticmethod
    def _build_folder_report_content(reviewed_path: str, reviews: list[dict[str, str]]) -> str:
        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        reviewed_name = Path(reviewed_path).name or reviewed_path

        sections = []
        for index, review_item in enumerate(reviews, 1):
            sections.append(
                f"## {index}) {review_item['path']}\n\n{review_item['review'].strip()}\n"
            )

        body = "\n\n".join(sections)
        return (
            f"# AI Code Review Report: {reviewed_name}\n\n"
            f"**Reviewed path:** `{reviewed_path}`\n\n"
            f"**Generated at:** {generated_at}\n\n"
            "---\n\n"
            f"{body}\n"
        )
