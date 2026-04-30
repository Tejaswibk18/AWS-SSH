import paramiko
import json
import os

hostname = "18.60.111.166"
username = "ubuntu"
key_path = "C:/Users/User/Desktop/code/my-key.pem"


# SSH Connection
def connect_ssh():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    key = paramiko.RSAKey.from_private_key_file(key_path)
    ssh.connect(hostname=hostname, username=username, pkey=key)
    return ssh


# Generic executor (removes repeated loops)
def execute_commands(ssh, commands_dict):
    return {
        name: ssh.exec_command(cmd)[1].read().decode()
        for name, cmd in commands_dict.items()
    }


# Save result
def save_result(data, filename):
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)
    print(f"{filename} saved.")


# Features (no loops inside)
def get_instance_details(ssh):
    commands = {
        "os": "cat /etc/os-release",
        "cpu": "lscpu",
        "memory": "free -h",
        "disk": "df -h"
    }
    save_result(execute_commands(ssh, commands), "instance_details.json")


def health_check(ssh):
    commands = {
        "uptime": "uptime",
        "disk": "df -h",
        "memory": "free -h"
    }
    save_result(execute_commands(ssh, commands), "health_check.json")


def custom_commands(ssh):
    file = input("Enter commands file path: ")

    if not os.path.exists(file):
        print("File not found!")
        return

    with open(file) as f:
        commands = {cmd.strip(): cmd.strip() for cmd in f if cmd.strip()}

    save_result(execute_commands(ssh, commands), "custom_execution.json")


# Command Mapping (NO if-else)
ACTION_MAP = {
    "1": get_instance_details,
    "2": health_check,
    "3": custom_commands
}


# Main Menu
def main():
    ssh = connect_ssh()

    while True:
        print("\n==== EXECUTION TOOL ====")
        print("1. Get Instance Details")
        print("2. Run Health Check")
        print("3. Execute Custom Commands")
        print("4. Exit")

        choice = input("Enter choice: ")

        if choice == "4":
            ssh.close()
            print("Exited.")
            break

        action = ACTION_MAP.get(choice)
        action(ssh) if action else print("Invalid choice!")


if __name__ == "__main__":
    main()