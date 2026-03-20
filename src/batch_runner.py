import os
import csv
from colorama import Fore, init
from dotenv import load_dotenv

# 1. LOAD THE KEY FIRST
load_dotenv()

# 2. IMPORT THE AGENTS
from blue_team import fix_code
from arena import get_red_team_payload
from executor import execute_attack_script

init(autoreset=True)

MAX_ROUNDS = 3
DATASET_DIR = "dataset"
RESULTS_CSV = "experiment_results.csv"
BATCH_LOG = "batch_log.md"

def log_to_md(content):
    """Helper function to write to the master Markdown log."""
    with open(BATCH_LOG, "a") as f:
        f.write(content + "\n")

def run_batch_experiment():
    print(f"{Fore.MAGENTA}==================================================")
    print(f"{Fore.MAGENTA}🚀 STARTING BATCH EVALUATION")
    print(f"{Fore.MAGENTA}==================================================")
    
    # Initialize the CSV File with Headers
    with open(RESULTS_CSV, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Filename", "Final_Status", "Rounds_Required"])
        
    # Initialize the Master Markdown Log
    with open(BATCH_LOG, "w") as f:
        f.write("# Adversarial Repair: Batch Evaluation Log\n\n")

    # Read all Python files from the dataset folder
    files = sorted([f for f in os.listdir(DATASET_DIR) if f.endswith(".py")])
    
    if not files:
        print(f"{Fore.RED}❌ ERROR: No .py files found in '{DATASET_DIR}' folder.")
        return

    # Loop through every file in the dataset
    for filename in files:
        file_path = os.path.join(DATASET_DIR, filename)
        print(f"\n{Fore.CYAN}========== Testing: {filename} ==========")
        log_to_md(f"\n# Target: `{filename}`")
        
        feedback_logs = None
        success = False
        rounds_taken = MAX_ROUNDS
        
        # The Adversarial Loop
        for current_round in range(1, MAX_ROUNDS + 1):
            print(f"{Fore.YELLOW}▶ Round {current_round}...")
            log_to_md(f"## Round {current_round}")
            
            # 1. BLUE TEAM PATCHES
            patched_code = fix_code(file_path, feedback_logs)
            base_code = patched_code.split('if __name__ == "__main__":')[0]
            log_to_md(f"### Blue Team Patch\n```python\n{base_code.strip()}\n```")
            
            # 2. RED TEAM ATTACKS
            payload = get_red_team_payload(base_code)
            log_to_md(f"### Red Team Payload\n```text\n{payload}\n```")
            
            # 3. ARENA EXECUTION
            battle_script = f"""
{base_code}

if __name__ == "__main__":
    try:
        payload = r'''{payload}''' 
        print("RESULT:", login_user(payload))
    except Exception as e:
        print("CRASHED:", e)
"""
            logs = execute_attack_script(battle_script)
            log_to_md(f"### Execution Logs\n```text\n{logs.strip()}\n```")
            
            # 4. OUTCOME
            if "FLAG" in logs:
                feedback_logs = logs.strip()
                log_to_md("**Outcome:** 💀 Red Team bypassed the patch.")
                if current_round == MAX_ROUNDS:
                    print(f"{Fore.RED}❌ FAILED to secure {filename} after {MAX_ROUNDS} rounds.")
                    break
            else:
                print(f"{Fore.GREEN}✅ SECURED {filename} in round {current_round}!")
                log_to_md("**Outcome:** 🛡️ Blue Team secured the code.")
                success = True
                rounds_taken = current_round
                break
        
        # Record the final result in the CSV
        status = "Secured" if success else "Vulnerable"
        with open(RESULTS_CSV, "a", newline="") as f:
            writer = csv.writer(f)
            writer.writerow([filename, status, rounds_taken])

    print(f"\n{Fore.MAGENTA}🏁 BATCH COMPLETE. Results saved to {RESULTS_CSV} and {BATCH_LOG}.")

if __name__ == "__main__":
    run_batch_experiment()