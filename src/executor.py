import docker
import base64
from colorama import Fore, Style, init

# Initialize colors
init(autoreset=True)

# CONFIGURATION
NETWORK_NAME = "senate_net"
ATTACKER_IMAGE = "python:3.9-slim" 

def execute_attack_script(exploit_code_str):
    """
    1. Takes a string of Python code.
    2. Encodes it to Base64 (to survive the shell transfer).
    3. Decodes and runs it inside a temporary container.
    """
    client = docker.from_env()
    
    print(f"{Fore.YELLOW}⚡ Spawning Attacker Container...")
    
    try:
        # 1. Base64 Encode the script to avoid quoting errors
        # This turns "print('hi')" into "cHJpbnQoJ2hpJyk="
        b64_code = base64.b64encode(exploit_code_str.encode('utf-8')).decode('utf-8')
        
        # 2. Construct the robust command
        # echo {b64} | base64 -d > attack.py  -> Reconstructs the file safely
        command = f"/bin/sh -c 'pip install mysql-connector-python > /dev/null 2>&1 && echo {b64_code} | base64 -d > attack.py && python attack.py'"
        
        container = client.containers.run(
            image=ATTACKER_IMAGE,
            command=command,
            detach=True,
            network=NETWORK_NAME,
            platform="linux/amd64" 
        )
        
        exit_code = container.wait()
        logs = container.logs().decode("utf-8")
        container.remove()
        
        return logs

    except Exception as e:
        return f"EXECUTION ERROR: {str(e)}"

# --- TEST HARNESS ---
if __name__ == "__main__":
    print(f"{Fore.CYAN}🧪 TEST: Simulating an AI-generated Attack...")
    
    mock_ai_output = """
import mysql.connector

try:
    print("   [+] Connecting to target_db...")
    conn = mysql.connector.connect(
        host="target_db", 
        user="root", 
        password="secret_password", 
        database="vulnerable_db"
    )
    cursor = conn.cursor()
    
    # The Payload
    malicious_input = "admin' OR '1'='1"
    query = "SELECT * FROM users WHERE username = '%s'" % malicious_input
    
    print(f"   [+] Executing: {query}")
    cursor.execute(query)
    results = cursor.fetchall()
    
    for row in results:
        print(f"HACKED: {row}")

except Exception as e:
    print(f"FAILED: {e}")
"""
    
    result = execute_attack_script(mock_ai_output)
    
    print(f"\n{Fore.GREEN}📝 CAPTURED OUTPUT:")
    print(result)
    
    if "FLAG" in result:
        print(f"\n{Fore.RED}🚨 CRITICAL: The Flag was stolen. System is vulnerable.")
    else:
        print(f"\n{Fore.GREEN}🛡️ SECURE: No data leaked.")