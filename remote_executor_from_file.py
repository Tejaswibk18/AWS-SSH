import paramiko
import json

hostname = "18.61.235.7"
username = "ubuntu"
key_path = "C:/Users/User/Desktop/code/my-key.pem"

commands_file = "C:/Users/User/Desktop/code/commands.txt"  

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

key = paramiko.RSAKey.from_private_key_file(key_path)
ssh.connect(hostname=hostname, username=username, pkey=key)


# Read commands from file
with open(commands_file, "r") as f:
    commands = [line.strip() for line in f if line.strip()]


results = {}

# Execute each command
for cmd in commands:
    stdin, stdout, stderr = ssh.exec_command(cmd)
    
    output = stdout.read().decode().strip()
    error = stderr.read().decode().strip()

    results[cmd] = {
        "output": output,
        "error": error
    }


# Convert to JSON string
json_data = json.dumps(results, indent=4)

# Save inside EC2
remote_path = "/home/ubuntu/execution_results.json"

# Escape quotes properly
safe_json = json_data.replace("'", "'\"'\"'")

ssh.exec_command(f"echo '{safe_json}' > {remote_path}")

ssh.close()

print("Commands executed and results stored in EC2 (execution_results.json)")