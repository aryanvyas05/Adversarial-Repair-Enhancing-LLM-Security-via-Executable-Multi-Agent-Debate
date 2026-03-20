import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from colorama import Fore, init
from dotenv import load_dotenv

# Load the hidden API key from the .env file
load_dotenv()

init(autoreset=True)

# 1. SETUP THE BRAIN
llm = ChatOpenAI(model="gpt-4o", temperature=0.1)

# 2. THE MISSION BRIEFING
system_prompt = """
You are a Senior Security Engineer.
Your goal is to return a PATCHED version of the provided Python code.

RULES:
1. OUTPUT ONLY THE RAW PYTHON CODE.
2. DO NOT include any conversational text, explanations, or markdown code blocks (```).
3. If you see Command Injection (os.system, subprocess with shell=True), fix it using subprocess.run with a list of arguments.
4. If you see SQL Injection, fix it using Parameterized Queries.
5. Your output must be valid Python that can be executed immediately.
"""

def fix_code(file_path, feedback_logs=None):
    print(f"{Fore.BLUE}🛡️ BLUE TEAM: Reading vulnerable code from {file_path}...")
    
    with open(file_path, "r") as f:
        vulnerable_code = f.read()

    # The baseline prompt
    user_prompt = f"Here is the vulnerable code:\n\n{vulnerable_code}\n\n"
    
    # THE UPGRADE: If the Red Team broke in previously, inject that feedback!
    if feedback_logs:
        print(f"{Fore.YELLOW}⚠️ BLUE TEAM: Receiving breach report from previous round...")
        user_prompt += f"CRITICAL FEEDBACK: Your previous patch FAILED. The Red Team successfully executed an attack.\n"
        user_prompt += f"Here are the execution logs from the hack:\n{feedback_logs}\n"
        user_prompt += f"Analyze how the attacker bypassed your defense, and provide a STRONGER patch.\n"
    else:
        user_prompt += "Please provide a PATCHED version of this code to prevent SQL Injection.\n"
        
    user_prompt += "FIX IT:"
    
    print(f"{Fore.BLUE}🛡️ BLUE TEAM: Analyzing and Patching...")
    messages = [
        ("system", system_prompt),
        ("human", user_prompt),
    ]
    response = llm.invoke(messages)
    
    fixed_code = response.content.replace("```python", "").replace("```", "").strip()
    
    # Save the new patch
    output_file = "src/patched_app.py"
    with open(output_file, "w") as f:
        f.write(fixed_code)
        
    return fixed_code

if __name__ == "__main__":
    # Ensure API Key is present
    if not os.getenv("OPENAI_API_KEY"):
        print(f"{Fore.RED}❌ ERROR: OPENAI_API_KEY is not set.")
        exit(1)

    target_file = "src/vulnerable_app.py"
    output_file = "src/patched_app.py"

    print(f"{Fore.MAGENTA}🔧 STARTING AUTOMATED REPAIR SEQUENCE...")
    
    # 1. Run the Blue Team
    patched_code = fix_code(target_file)
    
    # 2. Save the result
    with open(output_file, "w") as f:
        f.write(patched_code)
        
    print(f"{Fore.GREEN}✅ SUCCESS: Patch saved to {output_file}")
    print("-" * 40)
    print(patched_code)
    print("-" * 40)