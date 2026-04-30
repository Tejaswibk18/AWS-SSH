import paramiko
import json

hostname = "18.61.235.7"
username = "ubuntu"
key_path = "C:/Users/User/Desktop/code/my-key.pem"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

key = paramiko.RSAKey.from_private_key_file(key_path)
ssh.connect(hostname=hostname, username=username, pkey=key)

# Commands you want to run
commands = {
    "list_files": "ls",
    "current_user": "whoami",
    "current_directory": "pwd",
    "date": "date",
    "uptime": "uptime"
}

results = {}

for name, cmd in commands.items():
    stdin, stdout, stderr = ssh.exec_command(cmd)
    results[name] = stdout.read().decode().strip()

# Convert results to JSON string
json_data = json.dumps(results, indent=4)

# Write JSON to file on EC2
remote_path = "/home/ubuntu/execution_results.json"

# Create file remotely
ssh.exec_command(f"echo '{json_data}' > {remote_path}")

ssh.close()

print("Commands executed and results saved in EC2 at execution_results.json")