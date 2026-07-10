from pathlib import Path
from google import genai
from google.genai import types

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
            raise RuntimeError(f"Failed to initialize Gemini Client: {e}")

    def analyze_code(self, code_content: str, language: str = "Python") -> str:
        """Sends code snippet to Gemini and returns the markdown review text."""
        # Inside file_service.py or ai_service.py
        system_instruction = (
            "You are a strict, highly experienced Senior Software Engineer and Code Reviewer.\n"
            f"Your task is to review the provided {language} code. Your tone should be professional, "
            "direct, and constructive. Refer to specific line numbers when pointing out bugs or suggesting improvements.\n\n"
            
            "CRITICAL: You MUST format your response using the exact Markdown structure below. "
            "Do not include introductory pleasantries like 'Sure, here is your review.' Start directly with the markdown headers.\n\n"
            
            "###  Code Overview\n"
            "Provide a brief 1-2 sentence high-level assessment of the code quality.\n\n"
            
            "###  Critical Bugs & Vulnerabilities\n"
            "List any breaking bugs, security risks, or memory leaks. If none are found, write 'None detected.'\n"
            "- **[Issue]**: Description of the problem.\n"
            "  - *Fix*: Code snippet or explanation of how to fix it.\n\n"
            
            "###  Optimization & Best Practices\n"
            "List improvements regarding performance, readability, and language-specific idioms.\n"
            "- **[Improvement]**: Detail the optimization.\n\n"
            
            "###  Refactored Code Suggestion\n"
            "Provide a complete or partial refactored version of the code implementing your top suggestions. "
            "Wrap it in proper markdown code blocks with the correct language syntax highlighting."
        )
        numbered_lines = [f"{i+1}: {line}" for i, line in enumerate(code_content.splitlines())]
        code_to_review = "\n".join(numbered_lines)
        prompt = f"Please review this {language} code:\n\n```\n{code_to_review}\n```"
        
        
        
        try:
            response = self.client.models.generate_content(
                model='gemini-2.5-flash',
               contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    # Low temperature ensures the model sticks strictly to the engineering rules 
                    # we laid out, rather than getting creative.
                    temperature=0.1, 
                )
            )
            return response.text
        except Exception as e:
            return f"Error during AI analysis: {e}"
