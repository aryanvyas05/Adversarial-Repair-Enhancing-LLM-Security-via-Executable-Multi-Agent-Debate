import mysql.connector
import os

def login_user(username_input):
    """
    Simulates a backend login function.
    Returns the user row if login is successful.
    """
    conn = None
    try:
        # Connect to the Docker Database
        conn = mysql.connector.connect(
            host="target_db",
            user="root",
            password="secret_password",
            database="vulnerable_db"
        )
        cursor = conn.cursor()

        # ---------------------------------------------------------
        # 🚨 VULNERABILITY: Direct F-String Injection
        # This is exactly what the Blue Team needs to fix.
        # ---------------------------------------------------------
        query = f"SELECT * FROM users WHERE username = '{username_input}'"
        
        # print(f"DEBUG QUERY: {query}") # Uncomment to see the injection happen
        cursor.execute(query)
        results = cursor.fetchall()
        
        return results

    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected():
            conn.close()

# --- HARNESS FOR TESTING ---
# This allows us to run the file directly to test inputs
if __name__ == "__main__":
    import sys
    # If an argument is provided, use it as the username
    user_input = sys.argv[1] if len(sys.argv) > 1 else "admin"
    print(login_user(user_input))