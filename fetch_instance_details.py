import paramiko
import json

hostname = "18.61.235.7"
username = "ubuntu"
key_path = "C:/Users/User/Desktop/code/my-key.pem"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

key = paramiko.RSAKey.from_private_key_file(key_path)
ssh.connect(hostname=hostname, username=username, pkey=key)


def run_command(cmd):
    stdin, stdout, stderr = ssh.exec_command(cmd)
    return stdout.read().decode()


os_raw = run_command("cat /etc/os-release")
os_details = {}
for line in os_raw.splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        os_details[k] = v.replace('"', '')


cpu_raw = run_command("lscpu")
cpu_info = {}
for line in cpu_raw.splitlines():
    if ":" in line:
        k, v = line.split(":", 1)
        cpu_info[k.strip()] = v.strip()


memory_raw = run_command("free -h").splitlines()
memory_info = {
    "total": memory_raw[1].split()[1],
    "used": memory_raw[1].split()[2],
    "free": memory_raw[1].split()[3]
}


disk_raw = run_command("df -h").splitlines()[1:]
disk_info = []
for line in disk_raw:
    parts = line.split()
    disk_info.append({
        "filesystem": parts[0],
        "size": parts[1],
        "used": parts[2],
        "available": parts[3],
        "mount": parts[5]
    })


hostname_val = run_command("hostname").strip()
kernel = run_command("uname -r").strip()


# Final structured JSON
result = {
    "os_details": os_details,
    "cpu_info": cpu_info,
    "memory": memory_info,
    "disk": disk_info,
    "hostname": hostname_val,
    "kernel": kernel
}

ssh.close()

# Save JSON
with open("instance_details_clean.json", "w") as f:
    json.dump(result, f, indent=4)

print("Structured data saved to instance_details_clean.json")