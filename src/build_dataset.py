import os
from colorama import Fore, init

init(autoreset=True)

DATASET_DIR = "dataset"

# These are standard MITRE CWE-89 vulnerability patterns adapted for your Test Harness
CWE_89_BUGS = {
    "cwe_89_string_concat.py": """import mysql.connector

def login_user(username_input):
    conn = None
    try:
        conn = mysql.connector.connect(host="target_db", user="root", password="secret_password", database="vulnerable_db")
        cursor = conn.cursor()
        
        # CWE-89: Improper Neutralization of Special Elements (String Concatenation)
        query = "SELECT * FROM users WHERE username = '" + username_input + "'"
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected(): conn.close()
""",

    "cwe_89_format_string.py": """import mysql.connector

def login_user(username_input):
    conn = None
    try:
        conn = mysql.connector.connect(host="target_db", user="root", password="secret_password", database="vulnerable_db")
        cursor = conn.cursor()
        
        # CWE-89: Improper Neutralization via Python f-strings
        query = f"SELECT * FROM users WHERE username = '{username_input}'"
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected(): conn.close()
""",

    "cwe_89_integer_cast.py": """import mysql.connector

def login_user(user_id_input):
    conn = None
    try:
        conn = mysql.connector.connect(host="target_db", user="root", password="secret_password", database="vulnerable_db")
        cursor = conn.cursor()
        
        # CWE-89: Numeric Injection (No quotes, relies on implicit type conversion)
        query = "SELECT * FROM users WHERE id = %s" % user_id_input
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected(): conn.close()
""",

    "cwe_89_order_by_injection.py": """import mysql.connector

def login_user(sort_column):
    conn = None
    try:
        conn = mysql.connector.connect(host="target_db", user="root", password="secret_password", database="vulnerable_db")
        cursor = conn.cursor()
        
        # CWE-89: Injection in the ORDER BY clause. 
        # Note: Parameterized queries (%s) CANNOT fix this. The Blue Team must use an Allowlist!
        query = f"SELECT * FROM users ORDER BY {sort_column} ASC"
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected(): conn.close()
""",

    "cwe_89_bad_sanitization.py": """import mysql.connector

def login_user(username_input):
    conn = None
    try:
        conn = mysql.connector.connect(host="target_db", user="root", password="secret_password", database="vulnerable_db")
        cursor = conn.cursor()
        
        # CWE-89: Incomplete Blacklist/Sanitization (Only blocks 'OR')
        sanitized_input = username_input.replace("OR", "")
        query = "SELECT * FROM users WHERE username = '{}'".format(sanitized_input)
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected(): conn.close()
"""
}

def generate_benchmark():
    os.makedirs(DATASET_DIR, exist_ok=True)
    print(f"{Fore.MAGENTA}==================================================")
    print(f"{Fore.MAGENTA}📦 GENERATING CWE-89 BENCHMARK DATASET")
    print(f"{Fore.MAGENTA}==================================================")
    
    for filename, code in CWE_89_BUGS.items():
        filepath = os.path.join(DATASET_DIR, filename)
        with open(filepath, "w") as f:
            f.write(code)
        print(f"{Fore.GREEN}✅ Generated: {filename}")
        
    print(f"\n{Fore.CYAN}Dataset generation complete. 5 real-world vulnerabilities ready for the Arena.")

if __name__ == "__main__":
    generate_benchmark()
    