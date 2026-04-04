#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Silver Tier Verification Script

Verifies that all Silver tier components are properly set up.
"""

import sys
from pathlib import Path

def check(condition, message):
    """Print check result."""
    if condition:
        print(f"✓ {message}")
        return True
    else:
        print(f"✗ {message}")
        return False

def main():
    print("=" * 70)
    print("AI Employee Silver Tier - Verification")
    print("=" * 70)
    
    base = Path(__file__).parent.parent  # Go up from scripts/ to project root
    vault = base / 'AI_Employee_Vault'
    
    all_passed = True
    
    print("\n📁 BRONZE TIER REQUIREMENTS (must be complete)")
    print("-" * 50)
    
    # Check vault exists
    all_passed &= check(vault.exists(), "Obsidian vault exists")
    
    # Check required markdown files
    all_passed &= check((vault / 'Dashboard.md').exists(), "Dashboard.md exists")
    all_passed &= check((vault / 'Company_Handbook.md').exists(), "Company_Handbook.md exists")
    all_passed &= check((vault / 'Business_Goals.md').exists(), "Business_Goals.md exists")
    
    # Check folder structure
    required_folders = [
        'Inbox', 'Inbox/Drop', 'Needs_Action', 'Plans', 
        'Pending_Approval', 'Approved', 'Rejected', 'Done', 'Logs', 'Briefings', 'Accounting'
    ]
    for folder in required_folders:
        all_passed &= check((vault / folder).exists(), f"Folder exists: {folder}")
    
    # Check Bronze tier scripts
    all_passed &= check((base / 'watchers' / 'base_watcher.py').exists(), "base_watcher.py exists")
    all_passed &= check((base / 'watchers' / 'filesystem_watcher.py').exists(), "filesystem_watcher.py exists")
    all_passed &= check((base / 'scripts' / 'orchestrator.py').exists(), "orchestrator.py exists")
    
    print("\n🎯 SILVER TIER WATCHERS")
    print("-" * 50)
    
    # Check watchers
    all_passed &= check((base / 'watchers' / 'gmail_watcher.py').exists(), "gmail_watcher.py exists")
    all_passed &= check((base / 'watchers' / 'linkedin_watcher.py').exists(), "linkedin_watcher.py exists")
    all_passed &= check((base / 'watchers' / 'auth_gmail.py').exists(), "auth_gmail.py exists")
    
    print("\n🎯 SILVER TIER SCRIPTS")
    print("-" * 50)
    
    # Check scripts
    all_passed &= check((base / 'scripts' / 'email_mcp_server.py').exists(), "email_mcp_server.py exists")
    all_passed &= check((base / 'scripts' / 'hitl_executor.py').exists(), "hitl_executor.py exists")
    all_passed &= check((base / 'scripts' / 'plan_creator.py').exists(), "plan_creator.py exists")
    
    print("\n📦 CREDENTIALS")
    print("-" * 50)
    
    # Check credentials
    all_passed &= check((base / 'credentials.json').exists(), "credentials.json exists (Gmail API)")
    
    print("\n📦 DEPENDENCIES")
    print("-" * 50)
    
    # Check Python version
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
    all_passed &= check(sys.version_info >= (3, 13), f"Python version >= 3.13 (current: {python_version})")
    
    # Check required packages
    required_packages = [
        ('watchdog', 'watchdog (file system watching)'),
        ('playwright', 'playwright (browser automation)'),
        ('google.oauth2.credentials', 'google-auth (Gmail API)'),
        ('googleapiclient.discovery', 'google-api-python-client (Gmail API)'),
    ]
    
    for package, desc in required_packages:
        try:
            __import__(package)
            all_passed &= check(True, f"{desc} installed")
        except ImportError:
            all_passed &= check(False, f"{desc} installed")
    
    print("\n" + "=" * 70)
    
    if all_passed:
        print("\n✅ All Silver Tier requirements met!")
        print("\n📋 Next Steps:")
        print("\n1. Authenticate Gmail (one-time):")
        print("   python watchers/auth_gmail.py")
        print("\n2. Install Playwright browsers:")
        print("   playwright install chromium")
        print("\n3. Start Gmail Watcher:")
        print("   python watchers/gmail_watcher.py AI_Employee_Vault")
        print("\n4. Start LinkedIn Watcher:")
        print("   python watchers/linkedin_watcher.py AI_Employee_Vault")
        print("\n5. Start Email MCP Server:")
        print("   python scripts/email_mcp_server.py --port 8809")
        print("\n6. Start HITL Executor:")
        print("   python scripts/hitl_executor.py AI_Employee_Vault")
        return 0
    else:
        print("\n❌ Some requirements are missing. Please review above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
