#!/usr/bin/env python3
"""Start LinkedIn MCP server."""
import subprocess
import sys
import time
from pathlib import Path

def main():
    script_dir = Path(__file__).parent
    server_script = script_dir / 'linkedin_mcp_server.py'
    port = 8810
    
    print(f"Starting LinkedIn MCP server on port {port}...")
    
    # Start server in background
    proc = subprocess.Popen(
        [sys.executable, str(server_script), '--port', str(port)],
        cwd=str(script_dir)
    )
    
    # Wait for server to start
    time.sleep(2)
    
    # Check if still running
    if proc.poll() is None:
        print(f"✓ LinkedIn MCP server started on port {port} (PID: {proc.pid})")
        print("  Press Ctrl+C to stop")
        proc.wait()
    else:
        print("✗ Failed to start LinkedIn MCP server")
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
