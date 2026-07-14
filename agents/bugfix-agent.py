import os
import sys
from dotenv import load_dotenv # 1. IMPORT DOTENV
from google import genai
from google.genai import types

# 2. LOAD THE .ENV FILE AT THE VERY BEGINNING
# This looks for a file named '.env' at your project root and loads it into os.environ
load_dotenv() 

from . import tools
import inspect

# Automatically grab all tool functions from tools.py
AGENT_TOOLS = [
    func 
    for name, func in inspect.getmembers(tools, inspect.isfunction)
    if func.__module__ == tools.__name__
]
# Define the Agent System Instructions
# (Keep your imports and dotenv setup)

SYSTEM_INSTRUCTION = """
You are an autonomous AI Lead Developer. Your task is to audit the entire project, find bugs/issues, and fix them.

You have access to tools that let you view and search the whole directory. Use them in this order:
1. SCAN: Use `list_project_files` to see the structure of the project.
2. SEARCH: If you need to find where a function or error is, use `find_in_files`.
3. READ: Use `read_file` to inspect files you suspect contain bugs.
4. FIX: Use `write_file` to modify files.
5. TEST & VERIFY: Run `run_terminal_command` with "pytest" (or your test runner) to verify your fix.

You should continuously find, fix, and test bugs until the test suite passes 100% clean.
"""

def run_project_wide_audit(test_command: str = "pytest"):
    """
    Launches the agent to scan and fix the entire workspace.
    """
    print("🤖 [Agent] Initializing Gemini Client...")
    client = genai.Client()

    chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=AGENT_TOOLS, # Automatically picks up the two new tools!
            temperature=0.1,
        )
    )

    prompt = f"""
    Please perform a full sweep of this project. 
    1. Scan the project files.
    2. Run the test command: '{test_command}' to see what is currently broken.
    3. Locate the bugs causing those test failures.
    4. Fix the bugs, run the tests again, and make sure everything is completely green.
    """

    print("🤖 [Agent] Starting full project sweep...")

def run_debugging_agent(bug_report: str, file_to_fix: str, test_command: str, max_steps: int = 8):
    print("🤖 [Agent] Initializing Gemini Client...")
    
    # Because load_dotenv() ran, the Client will automatically find the key!
    client = genai.Client() 

    chat = client.chats.create(
        model="gemini-2.5-flash",
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            tools=AGENT_TOOLS,
            temperature=0.1,
        )
    )
    
    prompt = f"""
    Please fix the bug described in this report:
    "{bug_report}"
    
    Target File: {file_to_fix}
    Verification Command: {test_command}
    """
    
    # Send initial prompt. Gemini will respond requesting to call a tool (e.g., read_file)
    response = chat.send_message(prompt)
    
    # Simple loop to execute tool calls requested by Gemini
    step = 1
    max_steps = 8 # Safety ceiling to prevent infinite looping
    
    while response.function_calls and step <= max_steps:
        print(f"\n--- [Step {step}] Agent executing tool call ---")
        
        for call in response.function_calls:
            # Map tool name to python function
            tool_name = call.name
            args = call.args
            
            print(f"Tool Action: {tool_name} with args: {args}")
            
            # Execute local tool
            if tool_name == "read_file":
                tool_output = read_file(**args)
            elif tool_name == "write_file":
                tool_output = write_file(**args)
            elif tool_name == "run_terminal_command":
                tool_output = run_terminal_command(**args)
            else:
                tool_output = "Unknown tool"
                
            # Send the tool output back to Gemini
            response = chat.send_message(
                types.Part.from_function_response(
                    name=tool_name,
                    response={"result": tool_output}
                )
            )
        step += 1

    print("\n✅ Agent finished execution loop.")
    print(f"Final thoughts from Agent:\n{response.text}")

if __name__ == "__main__":
    # Ensure key exists
    if not os.environ.get("GEMINI_API_KEY"):
        print("Please set your GEMINI_API_KEY environment variable.")
        exit(1)

    # Trigger the agent directly on your app code!
    run_debugging_agent(
        bug_report="The app is failing because of X",
        file_to_fix="src/services/file_service.py",
        test_command="pytest tests/services/test_file_service.py"
    )