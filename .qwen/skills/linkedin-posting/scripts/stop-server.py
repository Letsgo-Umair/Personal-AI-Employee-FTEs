#!/usr/bin/env python3
"""Stop LinkedIn MCP server."""
import subprocess
import sys

def main():
    print("Stopping LinkedIn MCP server...")
    
    # Find and kill process on port 8810
    try:
        # Windows
        result = subprocess.run(
            f'netstat -ano | findstr :8810',
            shell=True,
            capture_output=True,
            text=True
        )
        
        if result.stdout:
            for line in result.stdout.split('\n'):
                if 'LISTENING' in line:
                    parts = line.strip().split()
                    pid = parts[-1]
                    subprocess.run(f'taskkill /F /PID {pid}', shell=True)
                    print(f"✓ Stopped process {pid}")
        else:
            print("LinkedIn MCP server not running")
        
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
