# import paramiko
# import json
# import os

# hostname = "18.60.111.166"
# username = "ubuntu"
# key_path = "C:/Users/User/Desktop/code/my-key.pem"


# # SSH Connection
# def connect_ssh():
#     ssh = paramiko.SSHClient()
#     ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
#     key = paramiko.RSAKey.from_private_key_file(key_path)
#     ssh.connect(hostname=hostname, username=username, pkey=key)
#     return ssh


# # Generic executor (removes repeated loops)
# def execute_commands(ssh, commands_dict):
#     return {
#         name: ssh.exec_command(cmd)[1].read().decode()
#         for name, cmd in commands_dict.items()
#     }


# # Save result
# def save_result(data, filename):
#     with open(filename, "w") as f:
#         json.dump(data, f, indent=4)
#     print(f"{filename} saved.")


# # Features (no loops inside)
# def get_instance_details(ssh):
#     commands = {
#         "os": "cat /etc/os-release",
#         "cpu": "lscpu",
#         "memory": "free -h",
#         "disk": "df -h"
#     }
#     save_result(execute_commands(ssh, commands), "instance_details.json")


# def health_check(ssh):
#     commands = {
#         "uptime": "uptime",
#         "disk": "df -h",
#         "memory": "free -h"
#     }
#     save_result(execute_commands(ssh, commands), "health_check.json")


# def custom_commands(ssh):
#     file = input("Enter commands file path: ")

#     if not os.path.exists(file):
#         print("File not found!")
#         return

#     with open(file) as f:
#         commands = {cmd.strip(): cmd.strip() for cmd in f if cmd.strip()}

#     save_result(execute_commands(ssh, commands), "custom_execution.json")


# # Command Mapping (NO if-else)
# ACTION_MAP = {
#     "1": get_instance_details,
#     "2": health_check,
#     "3": custom_commands
# }


# # Main Menu
# def main():
#     ssh = connect_ssh()

#     while True:
#         print("\n==== EXECUTION TOOL ====")
#         print("1. Get Instance Details")
#         print("2. Run Health Check")
#         print("3. Execute Custom Commands")
#         print("4. Exit")

#         choice = input("Enter choice: ")

#         if choice == "4":
#             ssh.close()
#             print("Exited.")
#             break

#         action = ACTION_MAP.get(choice)
#         action(ssh) if action else print("Invalid choice!")


# if __name__ == "__main__":
#     main()


import paramiko
import json
import asyncio
from concurrent.futures import ThreadPoolExecutor

hostname = "18.60.107.133"
username = "ubuntu"
key_path = "C:/Users/User/Desktop/code/my-key.pem"


def connect_ssh():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    key = paramiko.RSAKey.from_private_key_file(key_path)
    ssh.connect(hostname=hostname, username=username, pkey=key)
    return ssh


def health_check_sync():
    ssh = connect_ssh()

    def run(cmd):
        return ssh.exec_command(cmd)[1].read().decode()

    uptime = run("uptime").strip()

    mem_lines = run("free -h").splitlines()
    mem_parts = mem_lines[1].split()

    memory = {
        "total": mem_parts[1],
        "used": mem_parts[2],
        "free": mem_parts[3],
        "available": mem_parts[6]
    }

    disk_lines = run("df -h").splitlines()[1:]
    disk = [
        {
            "filesystem": parts[0],
            "size": parts[1],
            "used": parts[2],
            "available": parts[3],
            "use_percent": parts[4],
            "mount": parts[5]
        }
        for parts in (line.split() for line in disk_lines)
    ]

    result = {
        "uptime": uptime,
        "memory": memory,
        "disk": disk
    }

    with open("health_check.json", "w") as f:
        json.dump(result, f, indent=4)

    ssh.close()
    print("Health check updated")


# Async wrapper
async def health_check():
    loop = asyncio.get_running_loop()
    with ThreadPoolExecutor() as pool:
        await loop.run_in_executor(pool, health_check_sync)


# Scheduler
async def scheduler():
    while True:
        print("Running async health check...")
        await health_check()
        await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(scheduler())