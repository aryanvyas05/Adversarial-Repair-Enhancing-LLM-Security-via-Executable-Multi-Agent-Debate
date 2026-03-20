import docker
import time

def test_killbox():
    print("🔌 Connecting to Docker Engine...")
    try:
        # 1. Connect to the Docker Application on your laptop
        client = docker.from_env()
        print("   [+] Connection Successful.")
        
        print("\n📦 Spawning a Test Container (The Kill Box)...")
        # 2. Run a container
        # image="python:3.9-slim": We download a tiny Linux OS with Python pre-installed
        # command: The code we want to run inside that tiny OS
        # detach=True: Run it in the background so our script doesn't freeze
        container = client.containers.run(
            image="python:3.9-slim",
            command='python -c "print(\'Hello from inside the isolated container!\')"',
            detach=True
        )
        
        print(f"   [+] Container Started. ID: {container.short_id}")
        
        # 3. Wait for the container to finish its job
        container.wait()
        
        # 4. Grab the logs (What did the container say?)
        logs = container.logs().decode("utf-8").strip()
        print(f"\n📝 CONTAINER OUTPUT:\n   '{logs}'")
        
        # 5. Destroy the container (Cleanup)
        container.remove()
        print("\n💥 Container Destroyed. Evidence removed.")
        
        if logs == "Hello from inside the isolated container!":
            print("\n✅ SUCCESS: You can now control Docker from Python.")
        else:
            print("\n❌ FAILURE: Output did not match.")

    except docker.errors.DockerException:
        print("\n❌ ERROR: Could not connect to Docker.")
        print("   Make sure Docker Desktop is open and running!")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")

if __name__ == "__main__":
    test_killbox()