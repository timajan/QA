import socket
import subprocess
import time
import paramiko
import pytest

SERVER_IP = "10.10.10.1"
SSH_USER = "tymofii"
IPERF_PORT = 5001

def port_is_open():
    try:
        with socket.create_connection((SERVER_IP, IPERF_PORT), timeout=1):
            return True
    except OSError:
        return False

@pytest.fixture(scope="function")
def server():
    if port_is_open():
        pytest.fail("Port 5001 is occupied. Stop manual iperf server.")
    ssh = paramiko.SSHClient()
    ssh.load_system_host_keys()
    ssh.set_missing_host_key_policy(paramiko.RejectPolicy())
    pid = None
    try:
        ssh.connect(SERVER_IP, username=SSH_USER, timeout=10,
                    look_for_keys=True, allow_agent=True)
        command = ("nohup /usr/bin/iperf -s -p 5001 "
                   "> /tmp/lab8-iperf.log 2>&1 < /dev/null & echo $!")
        _, stdout, stderr = ssh.exec_command(command)
        output = stdout.read().decode().strip()
        exit_code = stdout.channel.recv_exit_status()
        if exit_code != 0 or not output.isdigit():
            pytest.fail("Failed to start iperf: " + stderr.read().decode())
        pid = int(output)
        for _ in range(25):
            if port_is_open():
                break
            time.sleep(0.2)
        else:
            pytest.fail("iperf server did not start")
        yield SERVER_IP
    finally:
        if pid is not None:
            try:
                _, out, _ = ssh.exec_command(
                    f"kill {pid} 2>/dev/null || true")
                out.channel.recv_exit_status()
            except (OSError, paramiko.SSHException):
                pass
        ssh.close()

@pytest.fixture(scope="function")
def client(server):
    return subprocess.run(
        ["iperf", "-c", server, "-i", "1", "-t", "10", "-f", "m"],
        capture_output=True, text=True, timeout=20, check=False
    )

