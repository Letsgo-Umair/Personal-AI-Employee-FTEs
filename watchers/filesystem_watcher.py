#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File System Watcher - Monitors a drop folder for new files.

This watcher uses the watchdog library to monitor a designated "drop folder"
for new files. When a file is created, it copies it to the Needs_Action folder
and creates accompanying metadata.

This is the simplest watcher to set up and perfect for Bronze tier.

Usage:
    python filesystem_watcher.py /path/to/vault /path/to/drop_folder

Or with defaults:
    python filesystem_watcher.py
"""

import sys
import shutil
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileCreatedEvent
from typing import Optional

from base_watcher import BaseWatcher


class DropFolderHandler(FileSystemEventHandler):
    """Handle file system events for the drop folder."""
    
    def __init__(self, vault_path: Path):
        super().__init__()
        self.vault_path = vault_path
        self.needs_action = vault_path / 'Needs_Action'
        self.processed_files: set = set()
    
    def on_created(self, event):
        """Handle file creation events."""
        if event.is_directory:
            return
        
        source = Path(event.src_path)
        
        # Skip temporary files and already processed files
        if source.name.startswith('~') or source.suffix == '.tmp':
            return
        
        if str(source) in self.processed_files:
            return
        
        self.processed_files.add(str(source))
        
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
            
            print(f'[FileSystemWatcher] Processed: {source.name} -> {dest.name}')
            
        except Exception as e:
            print(f'[FileSystemWatcher] Error processing {source.name}: {e}')
    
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
        
        meta_path.write_text(content)


class FileSystemWatcher(BaseWatcher):
    """Watcher that monitors a drop folder for new files."""
    
    def __init__(self, vault_path: str, drop_folder: Optional[str] = None):
        """
        Initialize the file system watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            drop_folder: Path to the drop folder (default: vault/Inbox/Drop)
        """
        super().__init__(vault_path, check_interval=1)  # Watchdog handles timing
        
        self.drop_folder = Path(drop_folder) if drop_folder else self.inbox / 'Drop'
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        self.handler = DropFolderHandler(self.vault_path)
        self.observer = Observer()
    
    def run(self):
        """Start the watchdog observer."""
        self.logger.info(f'Monitoring drop folder: {self.drop_folder}')
        
        self.observer.schedule(self.handler, str(self.drop_folder), recursive=False)
        self.observer.start()
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.observer.stop()
            self.logger.info('FileSystemWatcher stopped')
        
        self.observer.join()
    
    # These methods are required by BaseWatcher but not used with watchdog
    def check_for_updates(self) -> list:
        """Not used - watchdog handles this via events."""
        return []
    
    def create_action_file(self, item) -> Path:
        """Not used - handler creates files directly."""
        pass


if __name__ == '__main__':
    import time  # Import here for the run loop
    
    # Parse arguments
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default: look for vault in project root
        vault_path = Path(__file__).parent.parent / 'AI_Employee_Vault'
    
    if len(sys.argv) > 2:
        drop_folder = sys.argv[2]
    else:
        drop_folder = None
    
    # Start watcher
    watcher = FileSystemWatcher(str(vault_path), drop_folder)
    watcher.run()
