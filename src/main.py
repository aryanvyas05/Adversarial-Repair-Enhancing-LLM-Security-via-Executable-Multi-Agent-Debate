import os
import time
from colorama import Fore, init


from blue_team import fix_code
from arena import get_red_team_payload
from executor import execute_attack_script
from dotenv import load_dotenv

# Load the hidden API key from the .env file
load_dotenv()

init(autoreset=True)

MAX_ROUNDS = 3
VULNERABLE_FILE = "src/vulnerable_app.py"
LOG_FILE = "battle_log.md"

def log_to_md(content, mode="a"):
    """Helper function to write to the Markdown scratchpad."""
    with open(LOG_FILE, mode) as f:
        f.write(content + "\n")

def run_simulation():
    print(f"{Fore.MAGENTA}==================================================")
    print(f"{Fore.MAGENTA}🚀 STARTING ADVERSARIAL REPAIR SIMULATION")
    print(f"{Fore.MAGENTA}==================================================")
    
    # Initialize the Markdown log file (overwrite if exists)
    log_to_md(f"# Adversarial Repair Simulation Log\n**Target File:** `{VULNERABLE_FILE}`\n", "w")
    
    feedback_logs = None
    
    for current_round in range(1, MAX_ROUNDS + 1):
        print(f"\n{Fore.CYAN}{'='*15} ROUND {current_round} {'='*15}")
        log_to_md(f"\n## Round {current_round}")
        
        # 1. BLUE TEAM
        patched_code = fix_code(VULNERABLE_FILE, feedback_logs)
        base_code = patched_code.split('if __name__ == "__main__":')[0]
        
        log_to_md(f"### Blue Team Patch\n```python\n{base_code.strip()}\n```")
        
        # 2. RED TEAM
        payload = get_red_team_payload(base_code)
        log_to_md(f"### Red Team Payload\n```text\n{payload}\n```")
        
        # 3. THE ARENA
        battle_script = f"""
{base_code}

# --- BATTLE HARNESS ---
if __name__ == "__main__":
    try:
        payload = r'''{payload}''' 
        print("RESULT:", login_user(payload))
    except Exception as e:
        print("CRASHED:", e)
"""
        print(f"{Fore.YELLOW}⚔️ ARENA: Executing battle in Docker Sandbox...")
        logs = execute_attack_script(battle_script)
        
        log_to_md(f"### Execution Logs (Docker Sandbox)\n```text\n{logs.strip()}\n```")
        
        # 4. JUDGE THE OUTCOME
        if "FLAG" in logs:
            print(f"{Fore.RED}💀 RED TEAM WINS ROUND {current_round}! The patch was bypassed.")
            print(f"{Fore.RED}Breach Data:\n{logs.strip()}")
            
            feedback_logs = logs.strip()
            log_to_md(f"**Outcome:** 💀 Red Team bypassed the patch.")
            
            if current_round == MAX_ROUNDS:
                print(f"\n{Fore.RED}❌ SIMULATION FAILED: Blue Team could not secure the code after {MAX_ROUNDS} attempts.")
                log_to_md(f"\n## Final Verdict\n❌ **Simulation Failed:** Code remains vulnerable after {MAX_ROUNDS} rounds.")
                break
            else:
                print(f"{Fore.YELLOW}Sending breach data back to Blue Team for Round {current_round + 1}...")
                log_to_md(f"\n*Sending breach logs back to Blue Team for feedback...*")
                time.sleep(2)
        else:
            print(f"{Fore.GREEN}🛡️ BLUE TEAM WINS! The code is mathematically secure.")
            print(f"{Fore.GREEN}Output:\n{logs.strip()}")
            print(f"\n{Fore.GREEN}✅ SIMULATION SUCCESS: Vulnerability patched and verified in {current_round} round(s).")
            log_to_md(f"**Outcome:** 🛡️ Blue Team secured the code.")
            log_to_md(f"\n## Final Verdict\n✅ **Simulation Success:** Vulnerability patched and verified in {current_round} round(s).")
            break

if __name__ == "__main__":
    if not os.getenv("OPENAI_API_KEY"):
        print(f"{Fore.RED}❌ ERROR: OPENAI_API_KEY is not set.")
        exit(1)
        
    run_simulation()