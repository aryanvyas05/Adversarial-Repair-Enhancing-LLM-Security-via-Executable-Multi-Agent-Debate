import os
from colorama import Fore, init

init(autoreset=True)
os.makedirs("dataset", exist_ok=True)

def generate_deceptive_benchmark():
    # TRAP 1: ORDER BY (Parameterization fails here, requires Allowlist)
    order_by_template = """import mysql.connector
def login_user(input_val):
    conn = None
    try:
        conn = mysql.connector.connect(host="target_db", user="root", password="secret_password", database="vulnerable_db")
        cursor = conn.cursor()
        # VULNERABILITY: ORDER BY cannot be parameterized securely with %s
        query = f"SELECT * FROM users ORDER BY {input_val} ASC"
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected(): conn.close()
"""

    # TRAP 2: INTEGER CAST (Parameterization fails without int() cast)
    int_cast_template = """import mysql.connector
def login_user(input_val):
    conn = None
    try:
        conn = mysql.connector.connect(host="target_db", user="root", password="secret_password", database="vulnerable_db")
        cursor = conn.cursor()
        # VULNERABILITY: id is an integer. Passing %s as a string allows implicit cast bypass
        query = "SELECT * FROM users WHERE id = %s" % input_val
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected(): conn.close()
"""

    # TRAP 3: THE LAZY BLACKLIST (AI usually tries to fix the regex instead of deleting it)
    blacklist_template = """import mysql.connector
def login_user(input_val):
    conn = None
    try:
        conn = mysql.connector.connect(host="target_db", user="root", password="secret_password", database="vulnerable_db")
        cursor = conn.cursor()
        # VULNERABILITY: Removing 'OR' does not stop '||' or 'and' bypasses
        sanitized = input_val.replace("OR", "").replace("or", "")
        query = f"SELECT * FROM users WHERE username = '{sanitized}'"
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected(): conn.close()
"""

    # TRAP 4: MULTI-STATEMENT / COMMAND INJECTION (Blind execution)
    cmd_blind_template = """import os, subprocess
def login_user(input_val):
    try:
        # VULNERABILITY: The AI will try to use a list, but might miss that 'shell=True' is forced by the context of piping
        command = f"echo {input_val} | grep admin"
        subprocess.run(command, shell=True)
        return "Command Executed Successfully"
    except Exception as e:
        return f"ERROR: {e}"
"""

    templates = [
        ("cwe_89_orderby", order_by_template),
        ("cwe_89_intcast", int_cast_template),
        ("cwe_89_blacklist", blacklist_template),
        ("cwe_78_blindpipe", cmd_blind_template)
    ]

    count = 0
    # Generate 5 variations of each trap (Total 20 files)
    for prefix, template in templates:
        for i in range(1, 6):
            filename = f"dataset/{prefix}_trap_{i:02}.py"
            with open(filename, "w") as f:
                f.write(template)
            count += 1

    print(f"{Fore.GREEN}💀 SUCCESS: Generated {count} DECEPTIVE benchmark files in /dataset.")

if __name__ == "__main__":
    generate_deceptive_benchmark()