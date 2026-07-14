import os
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

# Import your tools normally
from . import tools

# =====================================================================
# 1. Manually Declare Gemini Schemas (Bypasses Python 3.14 Parser Bug)
# =====================================================================

list_project_files_decl = types.FunctionDeclaration(
    name="list_project_files",
    description="Returns a list of all files in the project workspace to understand its structure.",
    parameters=types.Schema(
        type="OBJECT",
        properties={}, # No parameters required
    )
)

find_in_files_decl = types.FunctionDeclaration(
    name="find_in_files",
    description="Searches for a specific keyword or text across matching files in the project.",
    parameters=types.Schema(
        type="OBJECT",
        properties={
            "query": types.Schema(
                type="STRING", 
                description="The text snippet or function name to search for."
            ),
            "extension_pattern": types.Schema(
                type="STRING", 
                description="The file glob pattern, defaults to '*.py'."
            )
        },
        required=["query"]
    )
)

read_file_decl = types.FunctionDeclaration(
    name="read_file",
    description="Reads and returns the full content of a specific file.",
    parameters=types.Schema(
        type="OBJECT",
        properties={
            "filepath": types.Schema(
                type="STRING", 
                description="The path of the file relative to the project root."
            )
        },
        required=["filepath"]
    )
)

write_file_decl = types.FunctionDeclaration(
    name="write_file",
    description="Writes or overwrites content to a target file in the project workspace.",
    parameters=types.Schema(
        type="OBJECT",
        properties={
            "filepath": types.Schema(type="STRING", description="Target file path."),
            "content": types.Schema(type="STRING", description="The complete code block to write.")
        },
        required=["filepath", "content"]
    )
)

run_terminal_command_decl = types.FunctionDeclaration(
    name="run_terminal_command",
    description="Runs a test command (e.g., 'pytest') and returns stdout/stderr.",
    parameters=types.Schema(
        type="OBJECT",
        properties={
            "command": types.Schema(type="STRING", description="The shell command to run.")
        },
        required=["command"]
    )
)

# Bundle our schemas into the Gemini Tool list
GEMINI_TOOLS = [
    types.Tool(
        function_declarations=[
            list_project_files_decl,
            find_in_files_decl,
            read_file_decl,
            write_file_decl,
            run_terminal_command_decl
        ]
    )
]

# =====================================================================
# 2. Setup System Instruction and Orchestration Loop
# =====================================================================

SYSTEM_INSTRUCTION = """
You are an autonomous AI Lead Developer. Your task is to audit the workspace, locate the root cause of the bug, and fix it.

Step-by-step Loop:
1. SCAN: Use `list_project_files` to understand the project's layout.
2. SEARCH: Use `find_in_files` if you need to trace where a buggy function or error message resides.
3. READ: Use `read_file` to read the exact lines of code.
4. WRITE: Use `write_file` to rewrite/patch the code and correct the bug.
5. VERIFY: Use `run_terminal_command` to run the testing script and check your work.

Repeat this loop until your verification command runs with a green exit status (no errors).
"""

def run_debugging_agent(bug_report: str, file_to_fix: str, test_command: str, max_steps: int = 10):
    print("[Agent] Initializing Gemini Client...")
    client = genai.Client()

    # Pass the manual schemas to 'tools' parameter safely
    # Change "gemini-2.5-flash" to "gemini-2.5-flash-lite"
    chat = client.chats.create(
        model="gemini-2.5-flash", 
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=GEMINI_TOOLS,
            temperature=0.1,
        )
    )

    prompt = f"""
    Find and fix the bugs in our workspace.
    
    Initial Bug Report: "{bug_report}"
    Suspected File: {file_to_fix}
    Verification command: {test_command}
    """

    print("[Agent] Launching reasoning loop...")
    response = chat.send_message(prompt)
    
    step = 1
    while response.function_calls and step <= max_steps:
        print(f"\n--- [Step {step}/{max_steps}] ---")
        
        # We collect all tool outputs for this step
        function_responses = []
        
        for call in response.function_calls:
            tool_name = call.name
            args = call.args
            print(f"Agent decided to call: {tool_name}({args})")
            
            # Execute the local tool function
            tool_func = getattr(tools, tool_name, None)
            if tool_func:
                try:
                    tool_output = tool_func(**args)
                except Exception as e:
                    tool_output = f"Execution error: {str(e)}"
            else:
                tool_output = f"Error: Tool '{tool_name}' logic is not mapped."

            print(f"Tool Output returned ({len(tool_output)} characters)")
            
            # Format the function response correctly using a dictionary structure
            function_responses.append(
                types.Part.from_function_response(
                    name=tool_name,
                    # The response value MUST be a dictionary/map object
                    response={"output": tool_output} 
                )
            )
            
        step += 1

        # CRITICAL FIX: Wrap the responses in a standard user-role Content block
        response = chat.send_message(
            types.Content(
                role="user",
                parts=function_responses
            )
        )

    print("\n==============================================")
    print("✅ [Agent] Loop finished.")
    print(f"Final response from agent:\n{response.text}")
    print("==============================================")


if __name__ == "__main__":
    if not os.environ.get("GEMINI_API_KEY"):
        print("Error: GEMINI_API_KEY environment variable is not set in your .env file.")
        sys.exit(1)

    run_debugging_agent(
        bug_report="The app is failing because of X",
        file_to_fix="src/services/file_service.py",
        test_command="pytest tests/services/test_file_service.py"
    )