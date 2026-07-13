import sys
from pathlib import Path

from src.services.ai_service import AIService
from src.services.file_service import FileService
from src.services.report_service import ReportService


def is_ai_error(feedback: str) -> bool:
    """Returns True when the AI service returned an error message instead of a review."""
    return feedback.strip().startswith("Error during AI analysis:")


def main():
    print("AI Code Review Agent is running!")

    try:
        ai = AIService()
        file_manager = FileService()
        report_manager = ReportService()
    except Exception as e:
        print(f"Initialization Error: {e}")
        sys.exit(1)

    print("\n--------------------------------------------------")
    target_path = input("Enter the path to the file or folder you want reviewed: ").strip()
    print("--------------------------------------------------")

    if not target_path:
        print("No path provided. Exiting.")
        return

    try:
        print(f"Reading path: {target_path}...")
        code_items = file_manager.read_path(target_path)
    except Exception as e:
        print(f"Error: {e}")
        return

    if not code_items:
        print("No supported code files were found in the provided path.")
        return

    print(f"Found {len(code_items)} code file{'s' if len(code_items) != 1 else ''} to review.")

    reviews = []
    for item in code_items:
        print(f"Reviewing {item['path']}...")
        try:
            feedback = ai.analyze_code(item["content"], language=item["language"])
        except Exception as e:
            print(f"\nAI Review Error for {item['path']}: {e}")
            continue

        if is_ai_error(feedback):
            print(f"\nAI Review Error for {item['path']}: {feedback}")
            continue

        reviews.append({"path": item["path"], "review": feedback})

        print("\n--- AI Review Feedback ---")
        print(feedback)
        print("--------------------------")

    if not reviews:
        print("No reviews were generated successfully.")
        return

    try:
        if len(reviews) == 1 and Path(target_path).is_file():
            report_path = report_manager.save_review(reviews[0]["path"], reviews[0]["review"])
        else:
            report_path = report_manager.save_folder_review(target_path, reviews)
        print(f"\nReview report saved to: {report_path}")
    except Exception as e:
        print(f"\nWarning: Could not save review report: {e}")


if __name__ == "__main__":
    main()
