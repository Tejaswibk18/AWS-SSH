import paramiko

hostname = "18.60.46.149"
username = "ubuntu"
key_path = "C:/Users/User/Desktop/code/my-key.pem"

local_file = "C:/Users/User/Desktop/code/script.sh"
remote_file = "/home/ubuntu/script.sh"

# # Create SSH client
# ssh = paramiko.SSHClient()
# ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

# # Load key
# key = paramiko.RSAKey.from_private_key_file(key_path)

# # Connect
# ssh.connect(hostname=hostname, username=username, pkey=key)

# # Use SFTP
# sftp = ssh.open_sftp()
# sftp.put(local_file, remote_file)

# print("File uploaded successfully!")

# sftp.close()
# ssh.close()

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

key = paramiko.RSAKey.from_private_key_file(key_path)

# Connect
ssh.connect(hostname=hostname, username=username, pkey=key)

# Upload file
sftp = ssh.open_sftp()
sftp.put(local_file, remote_file)
sftp.close()

print("File uploaded!")

ssh.exec_command("sed -i 's/\\r$//' /home/ubuntu/script.sh")

# Give execute permission
ssh.exec_command("chmod +x /home/ubuntu/script.sh")

# Run script
stdin, stdout, stderr = ssh.exec_command("bash /home/ubuntu/script.sh")

print("OUTPUT:\n", stdout.read().decode())
print("ERROR:\n", stderr.read().decode())

ssh.close()