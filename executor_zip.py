import paramiko
import os

hostname = "18.61.78.140"
username = "ubuntu"
key_path = "C:/Users/User/Desktop/code/my-key.pem"

local_zip = "C:/Users/User/Desktop/code/project_v2.zip"

remote_zip = "/home/ubuntu/project.zip"
remote_dir = "/home/ubuntu/project"


def connect():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    key = paramiko.RSAKey.from_private_key_file(key_path)
    ssh.connect(hostname=hostname, username=username, pkey=key)

    return ssh


def upload_zip(ssh):
    sftp = ssh.open_sftp()
    sftp.put(local_zip, remote_zip)
    sftp.close()
    print("ZIP uploaded")


def unzip_and_execute(ssh):
    command = f"""
    rm -rf {remote_dir} &&
    mkdir -p {remote_dir} &&
    unzip -o {remote_zip} -d {remote_dir} &&
    cd {remote_dir} &&
    
    # move files if nested folder exists
    if [ -d */ ]; then mv */* .; fi &&
    
    sed -i 's/\\r$//' start.sh &&
    chmod +x start.sh &&
    bash start.sh > output.txt 2>&1
    """

    stdin, stdout, stderr = ssh.exec_command(command)
    stdout.channel.recv_exit_status()

    print("ZIP extracted and executed successfully")


def main():
    ssh = connect()

    upload_zip(ssh)
    unzip_and_execute(ssh)

    ssh.close()
    print("Process completed!")


if __name__ == "__main__":
    main()