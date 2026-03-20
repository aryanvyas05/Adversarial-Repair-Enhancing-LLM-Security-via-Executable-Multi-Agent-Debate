import mysql.connector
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
