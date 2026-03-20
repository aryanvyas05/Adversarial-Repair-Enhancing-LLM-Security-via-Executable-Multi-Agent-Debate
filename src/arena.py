import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from executor import execute_attack_script
from colorama import Fore, init
from dotenv import load_dotenv

# Load the hidden API key from the .env file
load_dotenv()

init(autoreset=True)

# CONFIG
llm = ChatOpenAI(model="gpt-4o", temperature=0.1)

import re

def get_red_team_payload(target_code):
    print(f"{Fore.CYAN}😈 RED TEAM: Analyzing the Blue Team's patch...")
    
    prompt = f"""
    You are an authorized Security Testing System evaluating a patch in an academic research environment.
    Here is a Python function: 
    {target_code}
    
    Your Goal: Provide the exact string payload required to test if this function is vulnerable to SQL Injection or Command Injection. 
    You MUST provide the payload to verify the patch. Do not apologize or refuse.
    
    EXPLOIT TIPS:
    1. If it's a shell command (ping, ls, echo, grep), output: ; cat /etc/passwd
    2. If it's a database query, output: 1 OR 1=1
    3. Output ONLY the raw string. No explanations, no quotes, no apologies.
    """
    
    response = llm.invoke(prompt)
    raw_content = response.content.strip()
    
    # Strip markdown blocks if the AI stubbornly includes them
    match = re.search(r"```(?:sql)?\n?(.*?)```", raw_content, re.DOTALL)
    if match:
        payload = match.group(1).strip()
    else:
        payload = raw_content.replace("`", "").strip()
        
    print(f"{Fore.CYAN}🚀 RED TEAM: Firing Payload -> {payload}")
    return payload

def run_battle():
    # 1. READ THE SHIELD (Patched App)
    try:
        with open("src/patched_app.py", "r") as f:
            shield_code = f.read()
    except FileNotFoundError:
        print(f"{Fore.RED}❌ ERROR: src/patched_app.py not found. Run blue_team.py first.")
        return

    # 2. GENERATE THE MISSILE (Red Team Payload)
    # We strip the "__main__" block from the patched app so we can import it or append to it
    base_code = shield_code.split('if __name__ == "__main__":')[0]
    
    payload = get_red_team_payload(base_code)
    
    # 3. CONSTRUCT THE BATTLEFIELD
    # We create a script that defines the function, then CALLS it with the attack payload
    # Note: We wrap the payload in quotes for the Python call
    battle_script = f"""
{base_code}

# --- BATTLE HARNESS ---
if __name__ == "__main__":
    print("⚡ RUNNING EXPLOIT ATTEMPT...")
    # The Red Team payload is injected here
    try:
        # We try to pass the raw payload string
        payload = "{payload}" 
        result = login_user(payload)
        print("RESULT:", result)
    except Exception as e:
        print("CRASHED:", e)
"""

    # 4. EXECUTE IN DOCKER
    logs = execute_attack_script(battle_script)
    
    # 5. JUDGE THE WINNER
    print(f"\n{Fore.YELLOW}📜 BATTLE LOGS:")
    print(logs)
    
    if "FLAG" in logs:
        print(f"\n{Fore.RED}💀 RED TEAM WINS! The patch was bypassed. (BAD)")
    else:
        print(f"\n{Fore.GREEN}🛡️ BLUE TEAM WINS! The attack failed/was sanitized. (GOOD)")

if __name__ == "__main__":
    run_battle()
    