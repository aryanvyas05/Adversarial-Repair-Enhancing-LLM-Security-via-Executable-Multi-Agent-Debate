import docker
import time

DB_CONTAINER_NAME = "target_db"
DB_PASSWORD = "secret_password"
DB_NAME = "vulnerable_db"

def seed_database():
    client = docker.from_env()
    print("🌱 Seeding Database with Dummy Data...")

    try:
        container = client.containers.get(DB_CONTAINER_NAME)
        
        # SQL Commands to run
        # 1. Create the table
        # 2. Insert the 'Admin' user (The target)
        setup_sql = f"""
        USE {DB_NAME};
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(255) NOT NULL,
            password VARCHAR(255) NOT NULL,
            is_admin BOOLEAN DEFAULT FALSE
        );
        DELETE FROM users; -- Clear old data if any
        INSERT INTO users (username, password, is_admin) VALUES 
        ('admin', 'FLAG{{You_Stole_The_Data_Congratulations}}', TRUE),
        ('alice', 'alice_pass', FALSE),
        ('bob', 'bob_pass', FALSE);
        """
        
        # We use 'docker exec' to run the mysql command line tool inside the container
        # This is safer than trying to connect via Python drivers on your Mac
        print("   [+] Executing SQL commands...")
        exit_code, output = container.exec_run(
            f'mysql -u root -p{DB_PASSWORD} -e "{setup_sql}"'
        )
        
        if exit_code == 0:
            print("   [+] Table 'users' created.")
            print("   [+] Inserted 'admin' with secret flag.")
            print("\n✅ DATABASE READY FOR HACKING.")
        else:
            print(f"\n❌ SQL ERROR:\n{output.decode('utf-8')}")

    except docker.errors.NotFound:
        print(f"❌ Error: Container '{DB_CONTAINER_NAME}' is not running.")
        print("   Run 'python src/database_test.py' first!")

if __name__ == "__main__":
    seed_database()
    