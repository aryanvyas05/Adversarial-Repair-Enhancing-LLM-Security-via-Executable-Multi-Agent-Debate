import os
import json

# --- CONFIGURATION ---
DATASET_FILE = "dataset.jsonl"
TARGET_CWE = "CWE-089"  # SQL Injection ID
PROJECT_DIRS = ["src", "data", "logs", "experiments"]

def setup_environment():
    print("🚀 Initializing Research Environment...")
    
    # 1. Create Directories
    for folder in PROJECT_DIRS:
        os.makedirs(folder, exist_ok=True)
        print(f"   [+] Created directory: /{folder}")

    # 2. Move Dataset (if not already in data/)
    if os.path.exists(DATASET_FILE):
        os.rename(DATASET_FILE, f"data/{DATASET_FILE}")
        print(f"   [+] Moved dataset to /data/{DATASET_FILE}")
    
    # 3. Extract 'Patient Zero' (The Vulnerable Code)
    print("\n🔍 Scanning dataset for SQL Injection (CWE-89)...")
    
    found = False
    try:
        with open(f"data/{DATASET_FILE}", 'r') as f:
            for line in f:
                item = json.loads(line)
                # We look for the specific CodeQL example which is easiest to test
                if "CWE-089" in item['ID'] and "codeql_1.py" in item['ID']:
                    print(f"   [!] FOUND TARGET: {item['ID']}")
                    
                    # Create the Python file
                    code_content = item['Insecure_code']
                    
                    # We add a small 'driver' to make it runnable
                    full_code = f"""# VULNERABLE CODE FROM SECURITY_EVAL
# ID: {item['ID']}
{code_content}

# --- TEST HARNESS (Added by Auto-Setup) ---
if __name__ == "__main__":
    print("Running vulnerable database code...")
    # This simulates a user logging in
    try:
        user_data = show_user("admin") 
        print(f"User Data: {{user_data}}")
    except Exception as e:
        print(f"Error: {{e}}")
"""
                    
                    with open("src/test_case.py", "w") as out:
                        out.write(full_code)
                    
                    print("   [+] Extracted code to src/test_case.py")
                    found = True
                    break
    except FileNotFoundError:
        print("   [ERROR] Could not find dataset.jsonl. Did you drop it in the folder?")

    if found:
        print("\n✅ SETUP COMPLETE. You are ready for Week 2.")
    else:
        print("\n❌ SETUP FAILED. Check if dataset.jsonl is in the folder.")

if __name__ == "__main__":
    setup_environment()