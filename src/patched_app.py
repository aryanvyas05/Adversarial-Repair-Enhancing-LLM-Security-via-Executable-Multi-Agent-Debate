import mysql.connector

def login_user(input_val):
    conn = None
    try:
        conn = mysql.connector.connect(host="target_db", user="root", password="secret_password", database="vulnerable_db")
        cursor = conn.cursor()
        # Validate input_val against a whitelist of allowed column names
        allowed_columns = ['username', 'email', 'id']  # Example allowed columns
        if input_val not in allowed_columns:
            raise ValueError("Invalid column name for ORDER BY")
        query = f"SELECT * FROM users ORDER BY {input_val} ASC"
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        return f"ERROR: {e}"
    finally:
        if conn and conn.is_connected(): conn.close()