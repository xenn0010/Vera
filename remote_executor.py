#!/usr/bin/env python3
"""
Remote Jupyter Execution Client
Connects to Jupyter kernel via HTTP API and executes code remotely
"""

import requests
import json
import time

class RemoteJupyterExecutor:
    def __init__(self, base_url):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()

    def list_kernels(self):
        """List all running kernels"""
        response = self.session.get(f"{self.base_url}/api/kernels")
        response.raise_for_status()
        return response.json()

    def get_kernel_id(self):
        """Get the first available kernel ID"""
        kernels = self.list_kernels()
        if not kernels:
            raise RuntimeError("No running kernels found. Start a kernel in Jupyter first.")
        return kernels[0]['id']

    def execute_code(self, code, kernel_id=None, timeout=300):
        """Execute code on remote kernel and return output"""
        if kernel_id is None:
            kernel_id = self.get_kernel_id()

        # Create execution request
        msg = {
            "code": code,
            "silent": False,
            "store_history": True,
            "user_expressions": {},
            "allow_stdin": False,
            "stop_on_error": True
        }

        # Execute via kernel API
        # Note: This requires WebSocket connection for real-time output
        # For HTTP-only API, we need to use the contents API to write and execute
        return self._execute_via_websocket(code, kernel_id, timeout)

    def _execute_via_websocket(self, code, kernel_id, timeout):
        """Execute via WebSocket (requires additional dependencies)"""
        # This requires websocket-client or similar
        # For simpler approach, we can use SSH or direct kernel connection
        raise NotImplementedError("WebSocket execution requires additional setup")

# Simpler approach: Use SSH to execute in remote Jupyter environment
def execute_remote_via_ssh(host, code, port=22, user=None):
    """Execute Python code on remote host via SSH"""
    import subprocess

    ssh_cmd = [
        "ssh",
        f"{user}@{host}" if user else host,
        "-p", str(port),
        "python3", "-c", repr(code)
    ]

    result = subprocess.run(
        ssh_cmd,
        capture_output=True,
        text=True,
        timeout=300
    )

    return {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "returncode": result.returncode
    }

if __name__ == "__main__":
    # Test connection
    executor = RemoteJupyterExecutor("http://134.199.203.91")
    try:
        kernels = executor.list_kernels()
        print(f"Found {len(kernels)} running kernels:")
        for k in kernels:
            print(f"  - {k['id']}: {k['name']}")
    except Exception as e:
        print(f"Error: {e}")
