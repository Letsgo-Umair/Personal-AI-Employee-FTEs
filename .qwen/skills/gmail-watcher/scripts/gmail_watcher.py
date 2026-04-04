#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail Watcher - Monitors Gmail for new important messages.

Creates action files in the Obsidian vault's /Needs_Action folder
for Claude Code to process.

Usage:
    python gmail_watcher.py /path/to/vault [--interval 60]
"""

import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

# Add parent directory to path for base_watcher import
sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'watchers'))

from base_watcher import BaseWatcher

# Google API imports
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# Keywords to filter important emails
KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'important', 'help', 'request']


class GmailWatcher(BaseWatcher):
    """Watcher that monitors Gmail for new important messages."""
    
    def __init__(self, vault_path: str, check_interval: int = 120):
        """
        Initialize the Gmail watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            check_interval: Seconds between checks (default: 120)
        """
        super().__init__(vault_path, check_interval)
        
        self.service = None
        self.processed_ids_file = self.vault_path / '.gmail_processed_ids'
        self.processed_ids = set()
        
        # Load previously processed IDs
        if self.processed_ids_file.exists():
            self.processed_ids = set(self.processed_ids_file.read_text().splitlines())
        
        self._connect_gmail()
    
    def _connect_gmail(self):
        """Connect to Gmail API."""
        creds = None
        
        # Find token.json
        possible_paths = [
            Path(__file__).parent / 'token.json',
            self.vault_path / 'token.json',
            Path.home() / '.config' / 'email-mcp' / 'token.json',
        ]
        
        token_path = None
        for path in possible_paths:
            if path.exists():
                token_path = path
                break
        
        if token_path:
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        
        # Refresh or re-authenticate if needed
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                self.logger.info("Refreshing expired token...")
                creds.refresh(Request())
                
                # Save refreshed token
                with open(str(token_path), 'w') as token:
                    token.write(creds.to_json())
            else:
                self.logger.error("Gmail authentication required. Run auth_gmail.py first.")
                return
        
        self.service = build('gmail', 'v1', credentials=creds)
        self.logger.info("Connected to Gmail API")
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new unread important emails.
        
        Returns:
            list: New messages to process
        """
        if not self.service:
            return []
        
        try:
            # Search for unread messages
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=20
            ).execute()
            
            messages = results.get('messages', [])
            
            # Filter for new and important
            new_messages = []
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    # Get full message details
                    full_msg = self.service.users().messages().get(
                        userId='me',
                        id=msg['id'],
                        format='metadata',
                        metadataHeaders=['From', 'To', 'Subject', 'Date']
                    ).execute()
                    
                    # Check if important (has keywords or from important sender)
                    headers = {h['name']: h['value'] for h in full_msg['payload']['headers']}
                    subject = headers.get('Subject', '').lower()
                    from_addr = headers.get('From', '').lower()
                    
                    # Check for keywords
                    is_important = any(kw in subject or kw in from_addr for kw in KEYWORDS)
                    
                    if is_important:
                        new_messages.append({
                            'id': msg['id'],
                            'thread_id': full_msg['threadId'],
                            'headers': headers,
                            'snippet': full_msg.get('snippet', '')
                        })
            
            return new_messages
        
        except Exception as e:
            self.logger.error(f"Error checking Gmail: {e}")
            return []
    
    def create_action_file(self, message: Dict[str, Any]) -> Path:
        """
        Create a .md action file for the email.
        
        Args:
            message: Email message details
            
        Returns:
            Path: Path to created file
        """
        headers = message['headers']
        
        content = f'''---
type: email
from: {headers.get('From', 'Unknown')}
subject: {headers.get('Subject', 'No Subject')}
received: {datetime.now().isoformat()}
priority: high
status: pending
gmail_id: {message['id']}
gmail_thread_id: {message['thread_id']}
---

# Email for Processing

**From:** {headers.get('From', 'Unknown')}

**Subject:** {headers.get('Subject', 'No Subject')}

**Received:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## Email Content

{message['snippet']}

---

## Suggested Actions

- [ ] Read full email in Gmail
- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing

---

*Created by GmailWatcher - Process with Claude Code*
'''
        
        # Create filename
        subject_safe = self.sanitize_filename(headers.get('Subject', 'No Subject')[:50])
        filepath = self.needs_action / f'EMAIL_{subject_safe}_{message["id"]}.md'
        
        filepath.write_text(content, encoding='utf-8')
        
        # Mark as processed
        self.processed_ids.add(message['id'])
        self._save_processed_ids()
        
        return filepath
    
    def _save_processed_ids(self):
        """Save processed message IDs to file."""
        self.processed_ids_file.write_text('\n'.join(self.processed_ids))
    
    def run(self):
        """Main loop - run the watcher continuously."""
        if not self.service:
            self.logger.error("Gmail service not connected. Exiting.")
            return
        
        super().run()


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Gmail Watcher')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--interval', type=int, default=120, 
                        help='Check interval in seconds (default: 120)')
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f"Error: Vault not found at {vault_path}")
        sys.exit(1)
    
    watcher = GmailWatcher(str(vault_path), check_interval=args.interval)
    
    if not watcher.service:
        print("Error: Could not connect to Gmail. Run auth_gmail.py first.")
        sys.exit(1)
    
    watcher.run()


if __name__ == '__main__':
    main()
