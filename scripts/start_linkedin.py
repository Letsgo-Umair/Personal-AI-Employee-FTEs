#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Start LinkedIn Services - LinkedIn Auto-Poster Loop

Usage:
    python scripts/start_linkedin.py AI_Employee_Vault [--interval 10]
"""

import sys
import os
import time
import signal
import subprocess
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('LinkedInServices')

# Global process list for cleanup
processes = []

def cleanup(signum=None, frame=None):
    """Kill all child processes on exit."""
    logger.info("Shutting down LinkedIn services...")
    for p in processes:
        if p.poll() is None:
            logger.info(f"Stopping: {p.args}")
            p.terminate()
    time.sleep(2)
    for p in processes:
        if p.poll() is None:
            p.kill()
    sys.exit(0)

# Register signal handlers
signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)

def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/start_linkedin.py AI_Employee_Vault [--interval 10]")
        sys.exit(1)

    vault_path = sys.argv[1]
    interval = "10"

    # Parse interval if provided
    if "--interval" in sys.argv:
        idx = sys.argv.index("--interval")
        if idx + 1 < len(sys.argv):
            interval = sys.argv[idx + 1]

    # Resolve vault path
    base_path = Path(__file__).parent.parent
    vault_path = (base_path / vault_path).resolve()

    if not vault_path.exists():
        print(f"Error: Vault not found at {vault_path}")
        sys.exit(1)

    # Create logs directory
    logs_dir = base_path / "logs"
    logs_dir.mkdir(exist_ok=True)

    logger.info("=" * 60)
    logger.info("Starting LinkedIn Services")
    logger.info("=" * 60)
    logger.info(f"Vault: {vault_path}")
    logger.info(f"Auto-post check interval: {interval}s")
    logger.info("=" * 60)

    # Start LinkedIn Auto-Poster Loop
    logger.info("[1/1] Starting LinkedIn Auto-Poster Loop (monitors /Approved/ every %ss)...", interval)
    linkedin_log = open(str(logs_dir / "linkedin_poster.log"), "w", encoding="utf-8")
    linkedin_proc = subprocess.Popen(
        [sys.executable, str(base_path / "scripts" / "linkedin_poster.py"),
         str(vault_path), "--auto-post-loop", "--interval", interval],
        stdout=linkedin_log, stderr=linkedin_log, cwd=str(base_path)
    )
    processes.append(linkedin_proc)
    logger.info("[1/1] LinkedIn Auto-Poster started (PID: %d)", linkedin_proc.pid)

    logger.info("=" * 60)
    logger.info("ALL LINKEDIN SERVICES RUNNING")
    logger.info("=" * 60)
    logger.info("")
    logger.info("How to use:")
    logger.info("  1. In a NEW terminal, run:")
    logger.info("     python scripts/linkedin_poster.py %s", vault_path)
    logger.info("  2. Enter your topic when prompted")
    logger.info("  3. Generated post → approval created in /Pending_Approval/")
    logger.info("  4. Move approval to /Approved/ (auto-posts to LinkedIn)")
    logger.info("")
    logger.info("Press Ctrl+C to stop all services")
    logger.info("=" * 60)

    # Keep running and monitor processes + tail logs
    try:
        linkedin_log_pos = 0

        while True:
            time.sleep(2)

            # Tail LinkedIn poster log (show events in main console)
            try:
                linkedin_log_file = logs_dir / "linkedin_poster.log"
                if linkedin_log_file.exists():
                    with open(str(linkedin_log_file), "r", encoding="utf-8", errors="replace") as f:
                        f.seek(linkedin_log_pos)
                        lines = f.readlines()
                        linkedin_log_pos = f.tell()
                    for line in lines:
                        # Only show important lines
                        if any(kw in line for kw in ["Approval", "Posting", "Successfully", "Error", "ERROR", "Moved", "Navigating", "Found"]):
                            print(f"  [LI] {line.strip()}")
            except Exception:
                pass

            # Check if any process died
            for i, p in enumerate(processes):
                if p.poll() is not None:
                    names = ["LinkedIn Auto-Poster"]
                    logger.error("%s died unexpectedly (exit code: %d)", names[i], p.returncode)
                    logger.error("Check logs/linkedin_poster.log for details")
                    cleanup()
    except KeyboardInterrupt:
        cleanup()

if __name__ == '__main__':
    main()
