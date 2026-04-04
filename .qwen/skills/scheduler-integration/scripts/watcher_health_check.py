#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Watcher Health Check Script

Checks if watcher processes are running and restarts them if needed.
Used by scheduler for automatic recovery.

Usage:
    python watcher_health_check.py /path/to/vault
"""

import sys
import subprocess
import logging
from pathlib import Path
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Watchers to check
WATCHERS = {
    'filesystem_watcher': {
        'script': 'watchers/filesystem_watcher.py',
        'args': ['AI_Employee_Vault'],
        'check_pattern': 'filesystem_watcher.py'
    },
    'gmail_watcher': {
        'script': '.qwen/skills/gmail-watcher/scripts/gmail_watcher.py',
        'args': ['AI_Employee_Vault'],
        'check_pattern': 'gmail_watcher.py'
    },
    'whatsapp_watcher': {
        'script': '.qwen/skills/whatsapp-watcher/scripts/whatsapp_watcher.py',
        'args': ['AI_Employee_Vault'],
        'check_pattern': 'whatsapp_watcher.py'
    }
}


def is_process_running(pattern: str) -> bool:
    """Check if a process matching pattern is running."""
    try:
        if sys.platform == 'win32':
            # Windows
            result = subprocess.run(
                f'tasklist /FI "WINDOWTITLE eq *{pattern}*" /NH',
                shell=True,
                capture_output=True,
                text=True
            )
            return pattern in result.stdout
        else:
            # Linux/Mac
            result = subprocess.run(
                f'pgrep -f "{pattern}"',
                shell=True,
                capture_output=True,
                text=True
            )
            return result.returncode == 0
    except Exception:
        return False


def start_watcher(script: str, args: list, base_path: Path):
    """Start a watcher process."""
    cmd = [sys.executable, str(base_path / script)] + args
    
    try:
        # Start in background
        if sys.platform == 'win32':
            subprocess.Popen(
                cmd,
                cwd=str(base_path),
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )
        else:
            subprocess.Popen(
                cmd,
                cwd=str(base_path),
                start_new_session=True
            )
        return True
    except Exception as e:
        logging.error(f"Failed to start watcher: {e}")
        return False


def main():
    """Main entry point."""
    logger = logging.getLogger('WatcherHealthCheck')
    
    # Get base path
    if len(sys.argv) > 1:
        base_path = Path(sys.argv[1]).resolve()
    else:
        base_path = Path(__file__).parent.parent.parent
    
    if not base_path.exists():
        logger.error(f"Base path not found: {base_path}")
        sys.exit(1)
    
    logger.info(f"Starting health check (base: {base_path})")
    
    restarted = 0
    
    for name, config in WATCHERS.items():
        is_running = is_process_running(config['check_pattern'])
        
        if is_running:
            logger.info(f"✓ {name} is running")
        else:
            logger.warning(f"✗ {name} is NOT running - attempting restart")
            if start_watcher(config['script'], config['args'], base_path):
                logger.info(f"✓ Restarted {name}")
                restarted += 1
            else:
                logger.error(f"✗ Failed to restart {name}")
    
    logger.info(f"Health check complete. Restarted {restarted} watcher(s).")
    
    # Output summary for cron logging
    print(f"Health check: {len(WATCHERS)} watchers checked, {restarted} restarted")
    
    return 0 if restarted == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
