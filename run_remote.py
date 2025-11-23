#!/usr/bin/env python3
"""
Execute Python code on the remote DigitalOcean droplet
"""

import subprocess
import sys

def run_remote(code, timeout=600):
    """Execute Python code in the remote Docker container"""
    ssh_cmd = [
        "ssh", "root@134.199.203.91",
        f"docker exec rocm python3 -c {repr(code)}"
    ]

    result = subprocess.run(
        ssh_cmd,
        capture_output=True,
        text=True,
        timeout=timeout
    )

    return result

def run_remote_script(script_path, timeout=600):
    """Execute a Python script on the remote Docker container"""
    with open(script_path, 'r') as f:
        code = f.read()

    return run_remote(code, timeout)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python run_remote.py <script.py>")
        sys.exit(1)

    script_path = sys.argv[1]
    result = run_remote_script(script_path)

    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr, file=sys.stderr)

    sys.exit(result.returncode)
