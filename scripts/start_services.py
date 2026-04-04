#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Start All Services - Gmail Watcher + HITL Executor + Email MCP Server

Launches all 3 background services together so you only need one command.

Usage:
    python scripts/start_services.py AI_Employee_Vault [--interval 20]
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
logger = logging.getLogger('ServiceStarter')

# Global process list for cleanup
processes = []

def cleanup(signum=None, frame=None):
    """Kill all child processes on exit."""
    logger.info("Shutting down all services...")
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
        print("Usage: python scripts/start_services.py AI_Employee_Vault [--interval 20]")
        sys.exit(1)

    vault_path = sys.argv[1]
    interval = "20"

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
    logger.info("Starting AI Employee Services")
    logger.info("=" * 60)
    logger.info(f"Vault: {vault_path}")
    logger.info(f"Check interval: {interval}s")
    logger.info("=" * 60)

    # 1. Start Email MCP Server
    logger.info("[1/4] Starting Email MCP Server on port 8809...")
    mcp_log = open(str(logs_dir / "mcp_server.log"), "w", encoding="utf-8")
    mcp_proc = subprocess.Popen(
        [sys.executable, str(base_path / "scripts" / "email_mcp_server.py"),
         "--port", "8809", "--vault", str(vault_path)],
        stdout=mcp_log, stderr=mcp_log, cwd=str(base_path)
    )
    processes.append(mcp_proc)
    logger.info("[1/4] MCP Server started (PID: %d)", mcp_proc.pid)

    # Wait for MCP server to initialize
    time.sleep(3)

    # 2. Start HITL Executor
    logger.info("[2/4] Starting HITL Executor (monitors /Approved/ every 10s)...")
    hitl_log = open(str(logs_dir / "hitl_executor.log"), "w", encoding="utf-8")
    hitl_proc = subprocess.Popen(
        [sys.executable, str(base_path / "scripts" / "hitl_executor.py"),
         str(vault_path), "--interval", "10"],
        stdout=hitl_log, stderr=hitl_log, cwd=str(base_path)
    )
    processes.append(hitl_proc)
    logger.info("[2/4] HITL Executor started (PID: %d)", hitl_proc.pid)

    # 3. Start Gmail Watcher
    logger.info("[3/4] Starting Gmail Watcher (checks every %ss)...", interval)
    gmail_log = open(str(logs_dir / "gmail_watcher.log"), "w", encoding="utf-8")
    gmail_proc = subprocess.Popen(
        [sys.executable, str(base_path / "watchers" / "gmail_watcher.py"),
         str(vault_path), "--interval", interval],
        stdout=gmail_log, stderr=gmail_log, cwd=str(base_path)
    )
    processes.append(gmail_proc)
    logger.info("[3/4] Gmail Watcher started (PID: %d)", gmail_proc.pid)

    # 4. Start LinkedIn Auto-Poster Loop
    logger.info("[4/4] Starting LinkedIn Auto-Poster Loop (monitors /Approved/ every 10s)...")
    linkedin_log = open(str(logs_dir / "linkedin_poster.log"), "w", encoding="utf-8")
    linkedin_proc = subprocess.Popen(
        [sys.executable, str(base_path / "scripts" / "linkedin_poster.py"),
         str(vault_path), "--auto-post-loop", "--interval", "10"],
        stdout=linkedin_log, stderr=linkedin_log, cwd=str(base_path)
    )
    processes.append(linkedin_proc)
    logger.info("[4/4] LinkedIn Auto-Poster started (PID: %d)", linkedin_proc.pid)

    logger.info("=" * 60)
    logger.info("ALL SERVICES RUNNING")
    logger.info("=" * 60)
    logger.info("")
    logger.info("Next steps:")
    logger.info("  1. Wait for unread emails to be detected")
    logger.info("  2. Run: python scripts/orchestrator.py %s", vault_path)
    logger.info("  3. Run: cd %s && qwen -y \"Process the items in /Plans/...\"", vault_path)
    logger.info("  4. Move approvals to /Approved/ (auto-sends reply)")
    logger.info("  5. For LinkedIn: python scripts/linkedin_poster.py %s", vault_path)
    logger.info("     - Enter topic → generates post → creates approval")
    logger.info("     - Move approval to /Approved/ → auto-posts to LinkedIn")
    logger.info("")
    logger.info("Press Ctrl+C to stop all services")
    logger.info("=" * 60)

    # Keep running and monitor processes + tail logs
    try:
        gmail_log_pos = 0
        hitl_log_pos = 0
        linkedin_log_pos = 0

        while True:
            time.sleep(2)

            # Tail Gmail watcher log (show detections in main console)
            try:
                gmail_log_file = logs_dir / "gmail_watcher.log"
                if gmail_log_file.exists():
                    with open(str(gmail_log_file), "r", encoding="utf-8", errors="replace") as f:
                        f.seek(gmail_log_pos)
                        lines = f.readlines()
                        gmail_log_pos = f.tell()
                    for line in lines:
                        # Only show important lines (detections, errors, counts)
                        if any(kw in line for kw in ["New email detected", "Found", "New emails to process", "Created action file", "Error", "ERROR"]):
                            print(f"  [Gmail] {line.strip()}")
            except Exception:
                pass

            # Tail HITL executor log (show actions in main console)
            try:
                hitl_log_file = logs_dir / "hitl_executor.log"
                if hitl_log_file.exists():
                    with open(str(hitl_log_file), "r", encoding="utf-8", errors="replace") as f:
                        f.seek(hitl_log_pos)
                        lines = f.readlines()
                        hitl_log_pos = f.tell()
                    for line in lines:
                        # Only show important lines
                        if any(kw in line for kw in ["Executing action", "Email sent", "Found 1 approved", "Moved", "Error", "ERROR", "No action specified"]):
                            print(f"  [HITL]  {line.strip()}")
            except Exception:
                pass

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
                        if any(kw in line for kw in ["Approval", "Posting", "Successfully", "Error", "ERROR", "Moved"]):
                            print(f"  [LI]    {line.strip()}")
            except Exception:
                pass

            # Check if any process died
            for i, p in enumerate(processes):
                if p.poll() is not None:
                    names = ["MCP Server", "HITL Executor", "Gmail Watcher", "LinkedIn Poster"]
                    logger.error("%s died unexpectedly (exit code: %d)", names[i], p.returncode)
                    logger.error("Check logs/%s.log for details", ["mcp_server", "hitl_executor", "gmail_watcher", "linkedin_poster"][i])
                    cleanup()
    except KeyboardInterrupt:
        cleanup()

if __name__ == '__main__':
    main()
