#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HITL Approval Workflow Executor

Monitors /Approved/ folder and executes MCP actions for approved items.
Logs all actions and moves files to /Done/ after execution.

Usage:
    python hitl_executor.py /path/to/vault [--once]
"""

import sys
import json
import logging
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


class HITLExecutor:
    """Human-in-the-Loop approval workflow executor."""
    
    def __init__(self, vault_path: str):
        """
        Initialize the HITL executor.
        
        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.logger = logging.getLogger('HITLExecutor')
        
        # Folder paths
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.rejected = self.vault_path / 'Rejected'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure directories exist
        for folder in [self.pending_approval, self.approved, 
                       self.rejected, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # MCP server URLs (configured per-action type)
        self.mcp_servers = {
            'send_email': 'http://localhost:8809',  # Email MCP
            'send_draft': 'http://localhost:8809',
            'post_linkedin': 'http://localhost:8810',  # LinkedIn MCP (future)
        }
        
        self.logger.info(f'HITL Executor initialized for vault: {self.vault_path}')
    
    def get_approved_items(self) -> List[Path]:
        """Get all .md files in Approved folder."""
        if not self.approved.exists():
            return []
        return sorted(self.approved.glob('*.md'))
    
    def parse_approval_request(self, filepath: Path) -> Optional[Dict[str, Any]]:
        """
        Parse an approval request file.
        
        Args:
            filepath: Path to the approval file
            
        Returns:
            dict: Parsed approval data or None
        """
        try:
            content = filepath.read_text(encoding='utf-8')
            
            # Extract YAML frontmatter
            if not content.startswith('---'):
                self.logger.warning(f"No frontmatter in {filepath.name}")
                return None
            
            # Find end of frontmatter
            end_marker = content.find('---', 3)
            if end_marker == -1:
                return None
            
            frontmatter = content[4:end_marker].strip()
            
            # Parse key-value pairs
            data = {}
            for line in frontmatter.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    data[key.strip()] = value.strip()
            
            return data
        
        except Exception as e:
            self.logger.error(f"Error parsing {filepath.name}: {e}")
            return None
    
    def execute_action(self, approval_data: Dict[str, Any], filepath: Path) -> bool:
        """
        Execute the approved action.
        
        Args:
            approval_data: Parsed approval data
            filepath: Path to the approval file
            
        Returns:
            bool: True if successful
        """
        action_type = approval_data.get('action', '')
        
        if not action_type:
            self.logger.error("No action specified in approval request")
            return False
        
        self.logger.info(f"Executing action: {action_type}")
        
        # Route to appropriate handler
        handlers = {
            'send_email': self._handle_send_email,
            'send_draft': self._handle_send_draft,
            'post_linkedin': self._handle_post_linkedin,
            'mark_as_read': self._handle_mark_as_read,
        }
        
        handler = handlers.get(action_type)
        if not handler:
            self.logger.warning(f"Unknown action type: {action_type}")
            # Still mark as done for unknown actions (manual handling)
            return True
        
        return handler(approval_data, filepath)
    
    def _handle_send_email(self, data: Dict[str, Any], filepath: Path) -> bool:
        """Handle send_email action."""
        # Get parameters from approval data
        to = data.get('to', '')
        subject = data.get('subject', '')
        body = data.get('body', '')
        draft_id = data.get('draft_id', '')
        
        if draft_id:
            # Send existing draft
            return self._call_mcp_tool(
                'send_draft',
                {'draft_id': draft_id},
                filepath
            )
        elif to and subject:
            # Send new email
            return self._call_mcp_tool(
                'send_email',
                {'to': to, 'subject': subject, 'body': body},
                filepath
            )
        else:
            self.logger.error("Missing required parameters for send_email")
            return False
    
    def _handle_send_draft(self, data: Dict[str, Any], filepath: Path) -> bool:
        """Handle send_draft action."""
        draft_id = data.get('draft_id', '')
        if not draft_id:
            self.logger.error("Missing draft_id for send_draft")
            return False
        
        return self._call_mcp_tool(
            'send_draft',
            {'draft_id': draft_id},
            filepath
        )
    
    def _handle_post_linkedin(self, data: Dict[str, Any], filepath: Path) -> bool:
        """Handle LinkedIn post action (placeholder)."""
        self.logger.info("LinkedIn posting not yet implemented")
        # TODO: Implement when LinkedIn MCP is available
        return True
    
    def _handle_mark_as_read(self, data: Dict[str, Any], filepath: Path) -> bool:
        """Handle mark_as_read action for emails."""
        message_id = data.get('message_id', '')
        if not message_id:
            self.logger.error("Missing message_id for mark_as_read")
            return False
        
        return self._call_mcp_tool(
            'mark_as_read',
            {'message_id': message_id},
            filepath
        )
    
    def _call_mcp_tool(self, tool_name: str, params: Dict[str, Any], 
                       filepath: Path) -> bool:
        """
        Call an MCP tool via the mcp-client.py script.
        
        Args:
            tool_name: Name of the MCP tool
            params: Tool parameters
            filepath: Path to the approval file (for logging)
            
        Returns:
            bool: True if successful
        """
        server_url = self.mcp_servers.get(tool_name, '')
        
        if not server_url:
            self.logger.warning(f"No server configured for {tool_name}")
            # Simulate success for unconfigured tools
            return True
        
        # Find mcp-client.py (in same skill folder or email-mcp)
        mcp_client = Path(__file__).parent.parent / 'email-mcp' / 'scripts' / 'mcp-client.py'
        if not mcp_client.exists():
            # Try using the one from browsing-with-playwright
            mcp_client = Path(__file__).parent.parent / 'browsing-with-playwright' / 'scripts' / 'mcp-client.py'
        
        if not mcp_client.exists():
            self.logger.error("mcp-client.py not found")
            return False
        
        # Call the tool
        cmd = [
            sys.executable, str(mcp_client),
            'call',
            '-u', server_url,
            '-t', tool_name,
            '-p', json.dumps(params)
        ]
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                self.logger.info(f"Successfully executed {tool_name}")
                return True
            else:
                self.logger.error(f"Tool execution failed: {result.stderr}")
                return False
        
        except subprocess.TimeoutExpired:
            self.logger.error(f"Tool call timed out: {tool_name}")
            return False
        except Exception as e:
            self.logger.error(f"Error calling tool: {e}")
            return False
    
    def log_action(self, action_type: str, filepath: Path, success: bool, 
                   details: Optional[Dict] = None):
        """Log an action to the logs folder."""
        today = datetime.now().strftime('%Y-%m-%d')
        log_file = self.logs / f'{today}.jsonl'
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': 'hitl_executor',
            'approval_file': filepath.name,
            'result': 'success' if success else 'failed',
            'details': details or {}
        }
        
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def process_approved_item(self, filepath: Path) -> bool:
        """
        Process a single approved item.
        
        Args:
            filepath: Path to the approval file
            
        Returns:
            bool: True if successful
        """
        self.logger.info(f"Processing approved item: {filepath.name}")
        
        # Parse approval request
        approval_data = self.parse_approval_request(filepath)
        if not approval_data:
            self.log_action('parse_error', filepath, False)
            return False
        
        # Execute action
        action_type = approval_data.get('action', 'unknown')
        success = self.execute_action(approval_data, filepath)
        
        # Log result
        self.log_action(action_type, filepath, success, approval_data)
        
        # Move file
        if success:
            dest = self.done / filepath.name
            filepath.rename(dest)
            self.logger.info(f"Moved {filepath.name} to Done")
        else:
            # Move to a special folder for failed items
            failed_folder = self.vault_path / 'Failed_Actions'
            failed_folder.mkdir(exist_ok=True)
            dest = failed_folder / filepath.name
            filepath.rename(dest)
            self.logger.warning(f"Moved {filepath.name} to Failed_Actions")
        
        return success
    
    def run_cycle(self):
        """Run one complete processing cycle."""
        self.logger.info("Starting HITL processing cycle")
        
        approved_items = self.get_approved_items()
        
        if not approved_items:
            self.logger.info("No approved items to process")
            return
        
        self.logger.info(f"Found {len(approved_items)} approved items")
        
        for item in approved_items:
            try:
                self.process_approved_item(item)
            except Exception as e:
                self.logger.error(f"Error processing {item.name}: {e}")
        
        self.logger.info("HITL processing cycle complete")
    
    def run_continuous(self, interval: int = 30):
        """
        Run the executor continuously.
        
        Args:
            interval: Seconds between cycles
        """
        import time
        
        self.logger.info(f"Starting continuous HITL execution (interval: {interval}s)")
        
        try:
            while True:
                self.run_cycle()
                time.sleep(interval)
        except KeyboardInterrupt:
            self.logger.info("HITL Executor stopped by user")


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='HITL Approval Workflow Executor')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--once', action='store_true', 
                        help='Run once and exit (default: run continuously)')
    parser.add_argument('--interval', type=int, default=30,
                        help='Check interval in seconds (default: 30)')
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f"Error: Vault not found at {vault_path}")
        sys.exit(1)
    
    executor = HITLExecutor(str(vault_path))
    
    if args.once:
        executor.run_cycle()
    else:
        executor.run_continuous(interval=args.interval)


if __name__ == '__main__':
    main()
