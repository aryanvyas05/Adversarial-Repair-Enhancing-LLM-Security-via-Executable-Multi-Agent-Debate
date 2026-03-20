import mysql.connector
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
