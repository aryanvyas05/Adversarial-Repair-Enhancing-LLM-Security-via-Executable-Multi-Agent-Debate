import docker
import time
import sys

# CONFIGURATION
NETWORK_NAME = "senate_net"
DB_CONTAINER_NAME = "target_db"
DB_PASSWORD = "secret_password"
DB_NAME = "vulnerable_db"

def setup_database_env():
    client = docker.from_env()
    
    try:
        # 1. CLEANUP (Kill any old containers from previous runs)
        print("🧹 Cleaning up old containers...")
        try:
            old_db = client.containers.get(DB_CONTAINER_NAME)
            old_db.remove(force=True)
            print("   [+] Removed old database.")
        except docker.errors.NotFound:
            pass

        # 2. CREATE NETWORK (The Virtual Wi-Fi)
        try:
            network = client.networks.get(NETWORK_NAME)
            print(f"   [+] Found existing network: {NETWORK_NAME}")
        except docker.errors.NotFound:
            network = client.networks.create(NETWORK_NAME, driver="bridge")
            print(f"   [+] Created new network: {NETWORK_NAME}")

        # 3. START MYSQL (The Database Server)
        print("\n🚀 Starting MySQL Server (Platform: linux/amd64)...")
        db_container = client.containers.run(
            image="mysql:5.7",
            name=DB_CONTAINER_NAME,
            detach=True,
            network=NETWORK_NAME,
            platform="linux/amd64",  # Crucial for M1/M2 Macs
            environment={
                "MYSQL_ROOT_PASSWORD": DB_PASSWORD,
                "MYSQL_DATABASE": DB_NAME
            },
            ports={'3306/tcp': 3306} # Expose port just in case we need to debug from laptop
        )
        print(f"   [+] MySQL Container ID: {db_container.short_id}")
        
        # 4. WAIT FOR MYSQL (It takes ~15 seconds to boot)
        print("⏳ Waiting 20 seconds for Database to initialize...")
        time.sleep(20) 

        # 5. TEST CONNECTION (The Client)
        print("\n🔌 Testing Connection from a separate Python container...")
        # We try to connect using the container name 'target_db' as the hostname
        test_command = f"""
import socket
try:
    # Try to resolve the hostname 'target_db'
    ip = socket.gethostbyname('{DB_CONTAINER_NAME}')
    print(f'SUCCESS: Found database at {{ip}}')
except Exception as e:
    print(f'FAILURE: Could not find database. Error: {{e}}')
"""
        client_container = client.containers.run(
            image="python:3.9-slim",
            command=["python", "-c", test_command],
            detach=True,
            network=NETWORK_NAME # MUST be on the same network
        )
        
        client_container.wait()
        logs = client_container.logs().decode("utf-8").strip()
        print(f"📝 CONNECTION RESULT:\n   {logs}")
        
        client_container.remove()

        # NOTE: We do NOT remove the DB container yet. We want to keep it running to inspect it.
        print(f"\n✅ DATABASE IS UP AND RUNNING.")
        print(f"   To stop it later, run: docker rm -f {DB_CONTAINER_NAME}")

    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}")

if __name__ == "__main__":
    setup_database_env()