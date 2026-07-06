import os
from pathlib import Path
from google import genai

class AIService:
    def __init__(self):
        self.client = None
        self._initialize_client()

    def _get_api_key_manually(self) -> str:
        """Manually parses the .env file to bypass WSL network path bugs."""
        src_dir = Path(__file__).resolve().parent.parent # climbs up to src/
        project_root = src_dir.parent                     # climbs up to project root/
        dotenv_path = project_root / '.env'
        
        if not dotenv_path.exists():
            raise FileNotFoundError(f".env file missing at: {dotenv_path}")
            
        with open(dotenv_path, "r", encoding="utf-8") as f:
            for line in f:
                clean_line = line.strip()
                if clean_line.startswith("GEMINI_API_KEY="):
                    return clean_line.split("=", 1)[1].strip("'\"")
        raise ValueError("GEMINI_API_KEY not found inside .env file.")

    def _initialize_client(self):
        """Initializes the official GenAI client."""
        try:
            api_key = self._get_api_key_manually()
            self.client = genai.Client(api_key=api_key)
        except Exception as e:
            raise RuntimeException(f"Failed to initialize Gemini Client: {e}")

    def analyze_code(self, code_content: str, language: str = "Python") -> str:
        """Sends code snippet to Gemini and returns the markdown review text."""
        prompt = (
            f"You are an expert Senior Software Engineer.\n"
            f"Review the following {language} code for bugs, performance issues, "
            f"security vulnerabilities, and style problems. Provide clear, actionable feedback:\n\n"
            f"```\n{code_content}\n```"
        )
        
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
                contents=prompt,
            )
            return response.text
        except Exception as e:
            return f"Error during AI analysis: {e}"