import sys
from src.services.ai_service import AIService
from src.services.file_service import FileService
from src.services.report_service import ReportService


def is_ai_error(feedback: str) -> bool:
    """Returns True when the AI service returned an error message instead of a review."""
    return feedback.strip().startswith("Error during AI analysis:")


def main():
    print("AI Code Review Agent is running!")
    
    # 1. Initialize services
    try:
        ai = AIService()
        file_manager = FileService()
        report_manager = ReportService()
    except Exception as e:
        print(f"Initialization Error: {e}")
        sys.exit(1)

    # 2. Ask the user for a file to review
    print("\n--------------------------------------------------")
    target_file = input("Enter the path to the file you want reviewed: ").strip()
    print("--------------------------------------------------")

    if not target_file:
        print("No file path provided. Exiting.")
        return

    # 3. Read the file content
    try:
        print(f"Reading file: {target_file}...")
        code_content = file_manager.read_file(target_file)
        language = file_manager.get_language_from_extension(target_file)
    except Exception as e:
        print(f"Error: {e}")
        return

    # 4. Send it to the AI Service
    print(f"Sending {language} code to Gemini for full review...")
    try:
        feedback = ai.analyze_code(code_content, language=language)
    except Exception as e:
        print(f"\nAI Review Error: {e}")
        print("No report was saved because the review did not complete successfully.")
        return

    if is_ai_error(feedback):
        print(f"\nAI Review Error: {feedback}")
        print("No report was saved because the review did not complete successfully.")
        return
    
    # 5. Output the results
    print("\n--- AI Review Feedback ---")
    print(feedback)
    print("--------------------------")

    # 6. Save a markdown copy of the review automatically
    try:
        report_path = report_manager.save_review(target_file, feedback)
        print(f"\nReview report saved to: {report_path}")
    except Exception as e:
        print(f"\nWarning: Could not save review report: {e}")

if __name__ == "__main__":
    main()
