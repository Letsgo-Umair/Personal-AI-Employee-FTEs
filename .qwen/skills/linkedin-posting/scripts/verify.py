#!/usr/bin/env python3
"""Verify LinkedIn MCP server is running."""
import subprocess
import sys
import socket

def check_port(port):
    """Check if port is in use."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('localhost', port))
    sock.close()
    return result == 0

def main():
    port = 8810
    
    if check_port(port):
        print(f"✓ LinkedIn MCP server running on port {port}")
        sys.exit(0)
    else:
        print(f"✗ LinkedIn MCP server not running on port {port}")
        print("  Run: python scripts/start-server.py")
        sys.exit(1)

if __name__ == '__main__':
    main()
