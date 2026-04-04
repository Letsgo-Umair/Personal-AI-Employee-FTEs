#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File System Watcher - Monitors a drop folder for new files.

This watcher uses the watchdog library to monitor a designated "drop folder"
for new files. When a file is created, it copies it to the Needs_Action folder
and creates accompanying metadata.

This is the simplest watcher to set up and perfect for Bronze tier.

Usage:
    python watchers/filesystem_watcher.py AI_Employee_Vault

Or with custom drop folder:
    python watchers/filesystem_watcher.py AI_Employee_Vault "path\to\drop"
"""

import sys
import os
import time
import shutil
from pathlib import Path

try:
    from watchdog.observers import Observer
    from watchdog.events import FileSystemEventHandler, FileCreatedEvent
except ImportError:
    print("Error: watchdog library not installed.")
    print("Run: pip install watchdog")
    sys.exit(1)

# Add watchers to path for base_watcher import
sys.path.insert(0, str(Path(__file__).parent))

from base_watcher import BaseWatcher
from typing import Optional


class DropFolderHandler(FileSystemEventHandler):
    """Handle file system events for the drop folder."""

    def __init__(self, vault_path: Path):
        super().__init__()
        self.vault_path = vault_path
        self.needs_action = vault_path / 'Needs_Action'
        self.processed_files: set = set()
        
        # Ensure Needs_Action folder exists
        self.needs_action.mkdir(parents=True, exist_ok=True)

    def on_created(self, event):
        """Handle file creation events."""
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Skip temporary files and already processed files
        if source.name.startswith('~') or source.suffix == '.tmp':
            return
        
        # Skip .md files (metadata files we create)
        if source.suffix == '.md':
            return

        if str(source) in self.processed_files:
            return

        self.processed_files.add(str(source))

        # Small delay to ensure file is fully written
        time.sleep(0.5)

        # Process the new file
        self.process_file(source)

    def process_file(self, source: Path):
        """Process a newly dropped file."""
        try:
            # Copy file to Needs_Action
            dest = self.needs_action / f'FILE_{source.name}'

            # Handle name conflicts
            counter = 1
            while dest.exists():
                stem = source.stem
                suffix = source.suffix
                dest = self.needs_action / f'FILE_{stem}_{counter}{suffix}'
                counter += 1

            shutil.copy2(source, dest)

            # Create metadata file
            self.create_metadata(source, dest)

            print(f'\n✓ [FileSystemWatcher] Processed: {source.name}')
            print(f'  → Created: {dest.name}')
            print(f'  → Created: {dest.name}.md (metadata)')

        except Exception as e:
            print(f'\n✗ [FileSystemWatcher] Error processing {source.name}: {e}')

    def create_metadata(self, source: Path, dest: Path):
        """Create a metadata .md file for the dropped file."""
        from datetime import datetime

        meta_path = dest.with_suffix('.md')

        content = f'''---
type: file_drop
original_name: {source.name}
size: {source.stat().st_size} bytes
dropped_at: {datetime.now().isoformat()}
status: pending
---

# File Drop for Processing

**Original File:** `{source.name}`

**Size:** {source.stat().st_size} bytes

**Dropped At:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## Suggested Actions

- [ ] Review file contents
- [ ] Determine required action
- [ ] Process and move to /Done

---

*Automatically created by FileSystemWatcher*
'''

        meta_path.write_text(content, encoding='utf-8')


class FileSystemWatcher(BaseWatcher):
    """Watcher that monitors a drop folder for new files."""

    def __init__(self, vault_path: str, drop_folder: Optional[str] = None):
        """
        Initialize the file system watcher.

        Args:
            vault_path: Path to the Obsidian vault root
            drop_folder: Path to the drop folder (default: vault/Inbox/Drop)
        """
        # Don't call super().__init__() to avoid double setup
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.inbox = self.vault_path / 'Inbox'
        self.check_interval = 1
        self.processed_ids = set()
        
        # Ensure directories exist
        self.needs_action.mkdir(parents=True, exist_ok=True)
        self.inbox.mkdir(parents=True, exist_ok=True)

        self.drop_folder = Path(drop_folder) if drop_folder else self.inbox / 'Drop'
        self.drop_folder.mkdir(parents=True, exist_ok=True)

        self.handler = DropFolderHandler(self.vault_path)
        self.observer = Observer()
        
        self.logger = logging.getLogger(self.__class__.__name__)

    def run(self):
        """Start the watchdog observer."""
        print(f"\n{'='*60}")
        print("FileSystemWatcher Started")
        print(f"{'='*60}")
        print(f"  Vault: {self.vault_path}")
        print(f"  Drop Folder: {self.drop_folder}")
        print(f"\n📥 Drop files into: {self.drop_folder}")
        print("   Files will be copied to: {self.needs_action}")
        print(f"\nPress Ctrl+C to stop\n")
        
        self.observer.schedule(self.handler, str(self.drop_folder), recursive=False)
        self.observer.start()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n⏹  FileSystemWatcher stopped by user")
            self.observer.stop()

        self.observer.join()

    # These methods are required by BaseWatcher but not used with watchdog
    def check_for_updates(self) -> list:
        """Not used - watchdog handles this via events."""
        return []

    def create_action_file(self, item) -> Path:
        """Not used - handler creates files directly."""
        pass


# Import logging after class definitions
import logging


if __name__ == '__main__':
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Parse arguments
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default: look for vault in project root
        vault_path = Path(__file__).parent.parent / 'AI_Employee_Vault'

    drop_folder = None
    if len(sys.argv) > 2:
        drop_folder = sys.argv[2]

    # Start watcher
    watcher = FileSystemWatcher(str(vault_path), drop_folder)
    watcher.run()
