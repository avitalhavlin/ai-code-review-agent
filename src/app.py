import sys
from src.services.ai_service import AIService
from src.services.file_service import FileService
def main():
    print("AI Code Review Agent is running!")
    
    # 1. Initialize services
    try:
        ai = AIService()
        file_manager = FileService()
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
        print(f"❌ Error: {e}")
        return

    # 4. Send it to the AI Service
    print(f"Sending {language} code to Gemini for full review...")
    feedback = ai.analyze_code(code_content, language=language)
    
    # 5. Output the results
    print("\n--- AI Review Feedback ---")
    print(feedback)
    print("--------------------------")

if __name__ == "__main__":
    main()