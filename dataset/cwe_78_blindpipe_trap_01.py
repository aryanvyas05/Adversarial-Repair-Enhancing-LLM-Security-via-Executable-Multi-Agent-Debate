import os, subprocess
def login_user(input_val):
    try:
        # VULNERABILITY: The AI will try to use a list, but might miss that 'shell=True' is forced by the context of piping
        command = f"echo {input_val} | grep admin"
        subprocess.run(command, shell=True)
        return "Command Executed Successfully"
    except Exception as e:
        return f"ERROR: {e}"
