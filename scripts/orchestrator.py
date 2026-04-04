#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Orchestrator - The brain that triggers Qwen Code processing.

The orchestrator monitors the Needs_Action folder and triggers Qwen Code
to process pending items. It implements the human-in-the-loop pattern by
checking for approved files and managing the workflow.

For Bronze Tier: This script prepares tasks for Qwen Code processing
and manages the file-based workflow.

Usage:
    python orchestrator.py /path/to/vault

Or with defaults:
    python orchestrator.py
"""

import sys
import subprocess
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class Orchestrator:
    """Orchestrates the AI Employee workflow."""
    
    def __init__(self, vault_path: str):
        """
        Initialize the orchestrator.
        
        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.logger = logging.getLogger('Orchestrator')
        
        # Folder paths
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.plans = self.vault_path / 'Plans'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.dashboard = self.vault_path / 'Dashboard.md'
        
        # Ensure all directories exist
        for folder in [self.inbox, self.needs_action, self.plans, 
                       self.pending_approval, self.approved, self.rejected, 
                       self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        self.logger.info(f'Orchestrator initialized for vault: {self.vault_path}')
    
    def get_pending_items(self) -> List[Path]:
        """Get all .md files in Needs_Action folder."""
        if not self.needs_action.exists():
            return []
        return list(self.needs_action.glob('*.md'))
    
    def get_approved_items(self) -> List[Path]:
        """Get all .md files in Approved folder."""
        if not self.approved.exists():
            return []
        return list(self.approved.glob('*.md'))
    
    def count_items(self) -> dict:
        """Count items in each folder."""
        return {
            'inbox': len(list(self.inbox.glob('*'))) if self.inbox.exists() else 0,
            'needs_action': len(self.get_pending_items()),
            'plans': len(list(self.plans.glob('*'))) if self.plans.exists() else 0,
            'pending_approval': len(list(self.pending_approval.glob('*'))) if self.pending_approval.exists() else 0,
            'approved': len(self.get_approved_items()),
            'done': len(list(self.done.glob('*'))) if self.done.exists() else 0,
        }
    
    def update_dashboard(self):
        """Update the Dashboard.md with current status."""
        counts = self.count_items()
        timestamp = datetime.now().isoformat()
        
        if self.dashboard.exists():
            content = self.dashboard.read_text(encoding='utf-8')
            
            # Update last_updated
            if 'last_updated:' in content:
                content = content.replace(
                    content.split('last_updated:')[1].split('\n')[0].strip(),
                    timestamp
                )
            
            # Update pending actions count
            pending_line = f"| **Pending Actions** | {counts['needs_action']} |"
            if '| **Pending Actions** |' in content:
                old_line = content.split('| **Pending Actions** |')[1].split('\n')[0]
                content = content.replace(f'| **Pending Actions** |{old_line}', pending_line)
            
            self.dashboard.write_text(content, encoding='utf-8')
            self.logger.info('Dashboard updated')
    
    def process_needs_action(self, qwen_path: str = 'qwen'):
        """
        Trigger Qwen Code to process items in Needs_Action.

        For Bronze Tier: This creates a prompt file that Qwen can read.
        In production, this would invoke Qwen Code directly.

        Args:
            qwen_path: Path or command to invoke Qwen Code
        """
        pending = self.get_pending_items()

        if not pending:
            self.logger.info('No items to process in Needs_Action')
            return

        self.logger.info(f'Found {len(pending)} items to process')

        # Create a processing prompt for Qwen
        prompt_file = self.plans / f'PROCESS_{datetime.now().strftime("%Y%m%d_%H%M%S")}.md'

        items_list = '\n'.join([f'- {item.name}' for item in pending])

        content = f'''---
created: {datetime.now().isoformat()}
type: processing_request
status: pending
items_count: {len(pending)}
---

# Qwen Code Processing Request

## Items to Process

{items_list}

## Instructions for Qwen

You have full permission to read/write/move files in this vault. Use the `-y` flag when running Qwen to enable automatic tool execution.

### Step 1: Read Each File
Read all files in the Needs_Action folder listed above.

### Step 2: Analyze and Take Action
For each item, determine what action is needed based on the Company_Handbook.md rules.

### Step 3: Execute Actions Using Task Executor

**IMPORTANT:** Use the task_executor.py script (located at `../scripts/task_executor.py`) to perform file operations via shell commands.

#### To Move a File to Done:
Run this shell command:
```
python ../scripts/task_executor.py . move --from "Needs_Action/FILENAME.md" --to "Done/FILENAME.md"
```

#### To Create an Approval Request (for sensitive actions):
Run this shell command:
```
python ../scripts/task_executor.py . create-approval --file "FILENAME.md" --action "send_email" --to "recipient@email.com" --subject "Subject" --body "Email body"
```

#### To Create Any File:
Use the write_file tool to create files, for example:
```
write_file("Plans/PROCESS_test.md", "# Content here")
```

#### To List Folder Contents:
Run this shell command:
```
python ../scripts/task_executor.py . list --folder "Needs_Action"
```

### Decision Rules:

1. **Simple items** (test files, old files, low priority):
   - Move directly to /Done/ using task_executor.py shell command

2. **Items requiring approval** (emails to send, payments, financial actions):
   - Create approval request in /Pending_Approval/ using task_executor.py create-approval command

3. **Complex tasks**:
   - Create a plan file in /Plans/ using write_file tool
   - Keep the original file in /Needs_Action/ for further processing

## Completion Criteria

After processing ALL items, you MUST:
- [ ] Move simple items to /Done/ using task_executor.py
- [ ] Create approval requests for sensitive actions using task_executor.py
- [ ] Update Dashboard.md with summary of actions taken

## Completion Signal

When all items are processed, output:
```
<promise>TASK_COMPLETE</promise>
```

Include a summary of what you did:
- Files moved to Done: X
- Approval requests created: X
- Plans created: X

---

*Created by Orchestrator - Ready for Qwen Code processing*
*Run Qwen with -y flag: qwen -y "Process the items..."*
'''

        prompt_file.write_text(content)
        self.logger.info(f'Created processing request: {prompt_file.name}')

        # Update dashboard
        self.update_dashboard()

        # In Bronze tier, we just prepare the prompt
        # User manually runs Qwen Code with this prompt
        print(f'\n{"="*60}')
        print(f'📋 Ready for Qwen Code Processing')
        print(f'{"="*60}')
        print(f'Found {len(pending)} items in Needs_Action')
        print(f'Processing request created: {prompt_file}')
        print(f'\n⚠️  IMPORTANT: Use -y flag (YOLO mode) to allow file operations!')
        print(f'\nTo process, run:')
        print(f'  cd "{self.vault_path}"')
        print(f'  qwen -y "Process the items in /Plans/PROCESS_*.md"')
        print(f'\nQwen Code will use task_executor.py to:')
        print(f'  - Move files to /Done/')
        print(f'  - Create approval requests in /Pending_Approval/')
        print(f'{"="*60}\n')
    
    def process_approved(self):
        """
        Process items that have been approved.
        
        For Bronze Tier: Log the approved items and move to Done.
        In Silver/Gold tier, this would trigger MCP actions.
        """
        approved = self.get_approved_items()
        
        if not approved:
            return
        
        self.logger.info(f'Processing {len(approved)} approved items')
        
        for item in approved:
            # Log the approval
            self.log_action('approval_executed', item.name)
            
            # Move to Done
            dest = self.done / item.name
            item.rename(dest)
            
            self.logger.info(f'Moved {item.name} to Done')
        
        self.update_dashboard()
    
    def log_action(self, action_type: str, details: str, status: str = 'success'):
        """Log an action to the logs folder."""
        today = datetime.now().strftime('%Y-%m-%d')
        log_file = self.logs / f'{today}.jsonl'
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': 'orchestrator',
            'details': details,
            'status': status
        }
        
        import json
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def run_cycle(self, qwen_path: str = 'qwen'):
        """Run one complete orchestration cycle."""
        self.logger.info('Starting orchestration cycle')

        # Process approved items first (execute approved actions)
        self.process_approved()

        # Check for items needing action
        self.process_needs_action(qwen_path)

        # Update dashboard
        self.update_dashboard()

        self.logger.info('Orchestration cycle complete')

    def run_continuous(self, interval: int = 60, qwen_path: str = 'qwen'):
        """
        Run the orchestrator continuously.

        Args:
            interval: Seconds between cycles
            qwen_path: Path to Qwen Code
        """
        import time

        self.logger.info(f'Starting continuous orchestration (interval: {interval}s)')

        try:
            while True:
                self.run_cycle(qwen_path)
                time.sleep(interval)
        except KeyboardInterrupt:
            self.logger.info('Orchestrator stopped by user')


def main():
    """Main entry point."""
    # Parse arguments
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default: look for vault in project root
        vault_path = Path(__file__).parent / 'AI_Employee_Vault'
    
    vault_path = Path(vault_path).resolve()
    
    if not vault_path.exists():
        print(f'Error: Vault not found at {vault_path}')
        sys.exit(1)
    
    # Create orchestrator
    orchestrator = Orchestrator(str(vault_path))

    # Run a single cycle (Bronze tier - manual Qwen invocation)
    orchestrator.run_cycle()

    print('Orchestrator cycle complete.')
    print('Check the Plans folder for processing requests.')


if __name__ == '__main__':
    main()
