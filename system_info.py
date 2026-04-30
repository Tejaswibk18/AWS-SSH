import paramiko
import getpass
import socket

# ── config ──────────────────────────────────────────
HOST     = "127.0.0.1"   # localhost — your own machine
PORT     = 22
USERNAME = getpass.getuser()          # auto-detects your Windows username
PASSWORD = getpass.getpass("Enter your Windows login password: ")
# ────────────────────────────────────────────────────

def run_command(client, command):
    """Run a single command and return its output."""
    stdin, stdout, stderr = client.exec_command(command)
    output = stdout.read().decode().strip()
    error  = stderr.read().decode().strip()
    return output if output else error

def main():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    print(f"\nConnecting to {HOST} as '{USERNAME}'...")

    try:
        client.connect(
            hostname=HOST,
            port=PORT,
            username=USERNAME,
            password=PASSWORD,
            timeout=10
        )
        print("Connected!\n")
        print("=" * 45)
        print("       SYSTEM INFO REPORT")
        print("=" * 45)

        # Command 1: machine hostname
        hostname = run_command(client, "hostname")
        print(f"Hostname      : {hostname}")

        # Command 2: current logged-in user
        whoami = run_command(client, "whoami")
        print(f"Logged in as  : {whoami}")

        # Command 3: OS details
        os_info = run_command(client, "ver")
        print(f"OS version    : {os_info}")

        # Command 4: working directory on the remote side
        pwd = run_command(client, "cd")
        print(f"Remote CWD    : {pwd}")

        # Command 5: list files in home directory
        files = run_command(client, "dir /b %USERPROFILE%")
        file_list = files.splitlines()[:5]   # show first 5 only
        print(f"Home files    : {', '.join(file_list)}")

        print("=" * 45)
        print("Done! Connection closed cleanly.")

    except paramiko.AuthenticationException:
        print("Authentication failed — check your Windows password.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        client.close()

if __name__ == "__main__":
    main()