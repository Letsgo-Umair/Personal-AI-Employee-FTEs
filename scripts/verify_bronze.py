#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bronze Tier Verification Script

Verifies that all Bronze tier components are properly set up.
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
    print("=" * 60)
    print("AI Employee Bronze Tier - Verification")
    print("=" * 60)
    
    base = Path(__file__).parent.parent  # Go up one level from scripts/
    vault = base / 'AI_Employee_Vault'
    
    all_passed = True
    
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
    
    # Check watcher scripts
    all_passed &= check((base / 'watchers' / 'base_watcher.py').exists(), "base_watcher.py exists")
    all_passed &= check((base / 'watchers' / 'filesystem_watcher.py').exists(), "filesystem_watcher.py exists")
    
    # Check orchestrator
    all_passed &= check((base / 'scripts' / 'orchestrator.py').exists(), "orchestrator.py exists")
    
    # Check requirements
    all_passed &= check((base / 'requirements.txt').exists(), "requirements.txt exists")
    all_passed &= check((base / 'README.md').exists(), "README.md exists")
    
    # Check Python version
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
    all_passed &= check(sys.version_info >= (3, 13), f"Python version >= 3.13 (current: {python_version})")
    
    # Try importing watchdog
    try:
        import watchdog
        all_passed &= check(True, "watchdog library installed")
    except ImportError:
        all_passed &= check(False, "watchdog library installed (run: pip install -r requirements.txt)")
    
    print("=" * 60)
    
    if all_passed:
        print("\n✅ All Bronze Tier requirements met!")
        print("\nNext steps:")
        print("1. Open AI_Employee_Vault in Obsidian")
        print("2. Run: python watchers/filesystem_watcher.py AI_Employee_Vault")
        print("3. Drop a test file in AI_Employee_Vault/Inbox/Drop/")
        print("4. Run: python scripts/orchestrator.py")
        print("5. Process with: claude \"Process items in /Plans/\"")
        return 0
    else:
        print("\n❌ Some requirements are missing. Please review above.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
