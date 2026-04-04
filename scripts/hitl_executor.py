#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HITL Approval Workflow Executor

Monitors /Approved/ folder and executes MCP actions for approved items.
Logs all actions and moves files to /Done/ after execution.

Usage:
    python scripts/hitl_executor.py /path/to/vault [--once]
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
        
        # MCP server URLs
        self.mcp_servers = {
            'send_email': 'http://localhost:8809',  # Email MCP
            'send_draft': 'http://localhost:8809',
            'mark_as_read': 'http://localhost:8809',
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

            # Parse key-value pairs with support for multi-line YAML values
            data = {}
            lines = frontmatter.split('\n')
            current_key = None
            current_value_lines = []

            for line in lines:
                # Check if this is a continuation of a multi-line value (starts with spaces)
                if line.startswith('    ') and current_key is not None:
                    current_value_lines.append(line.strip())
                elif ':' in line:
                    # Save previous multi-line value if any
                    if current_key is not None and current_value_lines:
                        data[current_key] = '\n'.join(current_value_lines)
                        current_value_lines = []

                    key, value = line.split(':', 1)
                    key = key.strip()
                    value = value.strip()

                    # Check if this is a YAML multi-line indicator (|)
                    if value == '|':
                        current_key = key
                        current_value_lines = []
                    else:
                        current_key = None
                        data[key] = value
                else:
                    # Handle continuation lines that don't start with spaces
                    if current_key is not None and line.strip():
                        current_value_lines.append(line.strip())

            # Don't forget the last multi-line value
            if current_key is not None and current_value_lines:
                data[current_key] = '\n'.join(current_value_lines)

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
        action_type = approval_data.get('action', '') or approval_data.get('action_type', '')

        if not action_type:
            self.logger.error("No action specified in approval request. Expected 'action:' or 'action_type:' in YAML frontmatter")
            self.logger.error(f"Parsed data: {approval_data}")
            return False
        
        self.logger.info(f"Executing action: {action_type}")
        
        # Route to appropriate handler
        handlers = {
            'send_email': self._handle_send_email,
            'send_draft': self._handle_send_draft,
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
        to = data.get('to', '')
        subject = data.get('subject', '')
        body = data.get('body', '')
        draft_id = data.get('draft_id', '')

        # If fields missing, try to extract from file body
        if not to or not subject or not body:
            try:
                content = filepath.read_text(encoding='utf-8')
                # Extract from markdown: **To:** value
                if not to:
                    import re
                    match = re.search(r'\*\*To:\*\*\s*(.+)', content)
                    if match:
                        to = match.group(1).strip()
                if not subject:
                    match = re.search(r'\*\*Subject:\*\*\s*(.+)', content)
                    if match:
                        subject = match.group(1).strip()
                if not body:
                    # Extract everything after "---" that looks like email body
                    match = re.search(r'\[Your Name\]\n*(.*)', content, re.DOTALL)
                    if not match:
                        # Fallback: use any paragraph after "Subject:"
                        match = re.search(r'\*\*Subject:\*\*\s*.+\n+(.+?)(?:\n\n---|\n\n##)', content, re.DOTALL)
                    if match:
                        body = match.group(1).strip()
            except Exception as e:
                self.logger.warning(f"Could not extract fields from file body: {e}")

        if draft_id:
            return self._call_mcp_tool('send_draft', {'draft_id': draft_id}, filepath)
        elif to and subject:
            # Clean up to address (extract email from "Name <email@...>" format)
            import re
            email_match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', to)
            if email_match:
                to = email_match.group(0)

            # Include gmail_id so we can mark original as read
            gmail_id = data.get('gmail_id', '')

            return self._call_mcp_tool('send_email', {
                'to': to,
                'subject': subject,
                'body': body,
                'gmail_id': gmail_id
            }, filepath)
        else:
            self.logger.error(f"Missing required parameters for send_email. to='{to}', subject='{subject}'")
            return False
    
    def _handle_send_draft(self, data: Dict[str, Any], filepath: Path) -> bool:
        """Handle send_draft action."""
        draft_id = data.get('draft_id', '')
        if not draft_id:
            self.logger.error("Missing draft_id for send_draft")
            return False
        
        return self._call_mcp_tool('send_draft', {'draft_id': draft_id}, filepath)
    
    def _handle_mark_as_read(self, data: Dict[str, Any], filepath: Path) -> bool:
        """Handle mark_as_read action for emails."""
        message_id = data.get('gmail_id', '')
        if not message_id:
            self.logger.error("Missing message_id for mark_as_read")
            return False
        
        return self._call_mcp_tool('mark_as_read', {'message_id': message_id}, filepath)
    
    def _call_mcp_tool(self, tool_name: str, params: Dict[str, Any],
                       filepath: Path) -> bool:
        """
        Call an MCP tool via inline Gmail API calls.

        Args:
            tool_name: Name of the MCP tool
            params: Tool parameters
            filepath: Path to the approval file (for logging)

        Returns:
            bool: True if successful
        """
        # Always use inline method with Gmail API directly
        return self._call_tool_inline(tool_name, params)
    
    def _call_tool_inline(self, tool_name: str, params: Dict[str, Any]) -> bool:
        """Call tool directly using the email_mcp_server module."""
        try:
            # Import the server module and call directly
            sys.path.insert(0, str(Path(__file__).parent))
            from email_mcp_server import get_service

            # Pass vault path so it can find the token
            service = get_service(str(self.vault_path))
            if not service:
                self.logger.error("Gmail service not available")
                return False

            if tool_name == 'send_email':
                from email.mime.text import MIMEText
                import base64

                body = params.get('body', '')
                to_addr = params.get('to', '')
                subject = params.get('subject', '')
                gmail_id = params.get('gmail_id', '')

                # Fix literal \n in body -> convert to actual newlines
                if '\\n' in body and '\n' not in body:
                    # Body has escaped newlines as literal backslash-n
                    body = body.replace('\\n', '\n')
                # Also clean up common escape sequences
                body = body.replace('\\r\\n', '\n').replace('\\r', '\n')
                # Remove any leading/trailing whitespace from conversion
                body = body.strip()

                self.logger.info(f"Sending email to {to_addr}: {subject}")
                self.logger.debug(f"Body preview: {body[:100]}")

                message = MIMEText(body)
                message['to'] = to_addr
                message['subject'] = subject

                raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

                sent_message = service.users().messages().send(
                    userId='me',
                    body={'raw': raw_message}
                ).execute()

                self.logger.info(f"Email sent: {sent_message['id']}")

                # Also mark the original email as read
                if gmail_id:
                    self.logger.info(f"Marking original email {gmail_id} as read")
                    try:
                        service.users().messages().modify(
                            userId='me',
                            id=gmail_id,
                            body={'removeLabelIds': ['UNREAD']}
                        ).execute()
                        self.logger.info(f"Original email marked as read: {gmail_id}")
                    except Exception as e:
                        self.logger.warning(f"Could not mark original email as read: {e}")

                return True

            elif tool_name == 'mark_as_read':
                service.users().messages().modify(
                    userId='me',
                    id=params.get('message_id', ''),
                    body={'removeLabelIds': ['UNREAD']}
                ).execute()

                self.logger.info(f"Message marked as read")
                return True

            elif tool_name == 'send_draft':
                draft_id = params.get('draft_id', '')
                service.users().drafts().send(
                    userId='me',
                    id=draft_id
                ).execute()

                self.logger.info(f"Draft sent: {draft_id}")
                return True

        except Exception as e:
            self.logger.error(f"Inline tool execution failed: {e}")
            import traceback
            self.logger.error(traceback.format_exc())
            return False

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
