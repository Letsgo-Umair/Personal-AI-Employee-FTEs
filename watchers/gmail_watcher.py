#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail Watcher - Monitors Gmail for new important messages.

Creates action files in the Obsidian vault's /Needs_Action folder
for Qwen Code to process.

Usage:
    python watchers/gmail_watcher.py /path/to/vault [--interval 120]
"""

import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

# Add watchers to path for base_watcher import
sys.path.insert(0, str(Path(__file__).parent))

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
except ImportError:
    print("Error: Google libraries not installed. Run: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    sys.exit(1)

from base_watcher import BaseWatcher

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.compose',
    'https://www.googleapis.com/auth/gmail.send'
]

# Keywords to filter important emails
KEYWORDS = [
    # Business/urgent
    'urgent', 'asap', 'invoice', 'payment', 'important', 'help', 'request', 'meeting',
    # Greetings/common
    'hello', 'hi', 'welcome', 'greeting', 'hey', 'good morning', 'good afternoon',
    # Follow-ups
    'follow up', 'checking in', 'just wanted', 'quick question',
    # General
    'thanks', 'thank you', 'please', 'reply', 'response', 'update', 'schedule'
]

# If True, process ALL unread emails (ignores keyword filter)
CATCH_ALL_MODE = True


class GmailWatcher(BaseWatcher):
    """Watcher that monitors Gmail for new important messages."""
    
    def __init__(self, vault_path: str, credentials_path: str, check_interval: int = 120, catch_all: bool = False):
        """
        Initialize the Gmail watcher.

        Args:
            vault_path: Path to the Obsidian vault root
            credentials_path: Path to Gmail API credentials.json
            check_interval: Seconds between checks (default: 120)
            catch_all: If True, process ALL unread emails (ignores keyword filter)
        """
        super().__init__(vault_path, check_interval)

        self.credentials_path = Path(credentials_path)
        self.token_path = self.vault_path / '.token.json'
        self.processed_ids_file = self.vault_path / '.gmail_processed_ids'
        self.processed_ids = set()
        self.catch_all = catch_all

        # Load previously processed IDs
        if self.processed_ids_file.exists():
            self.processed_ids = set(self.processed_ids_file.read_text().splitlines())

        self.service = None
        self._connect_gmail()
    
    def _connect_gmail(self):
        """Connect to Gmail API."""
        creds = None
        
        if not self.credentials_path.exists():
            self.logger.error(f"Credentials file not found: {self.credentials_path}")
            return
        
        # Load or refresh credentials
        if self.token_path.exists():
            creds = Credentials.from_authorized_user_file(str(self.token_path), SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                self.logger.info("Refreshing expired token...")
                try:
                    creds.refresh(Request())
                    self._save_token(creds)
                except Exception as e:
                    self.logger.error(f"Token refresh failed: {e}")
                    self.logger.info("Please re-authenticate by running: python watchers/auth_gmail.py")
                    return
            else:
                self.logger.info("Starting OAuth authentication...")
                self.logger.info("Opening browser for Gmail authentication...")
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        str(self.credentials_path), SCOPES)
                    creds = flow.run_local_server(port=0)
                    self._save_token(creds)
                except Exception as e:
                    self.logger.error(f"Authentication failed: {e}")
                    return
        
        self.service = build('gmail', 'v1', credentials=creds)
        self.logger.info("Connected to Gmail API")
    
    def _save_token(self, creds):
        """Save token to file."""
        with open(str(self.token_path), 'w') as token:
            token.write(creds.to_json())
        self.logger.info(f"Token saved to: {self.token_path}")
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new unread emails.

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
            self.logger.info(f"Found {len(messages)} unread emails in Gmail")

            # Filter for new messages
            new_messages = []
            for msg in messages:
                if msg['id'] in self.processed_ids:
                    self.logger.debug(f"Skipping already processed: {msg['id']}")
                    continue

                # Get full message details
                full_msg = self.service.users().messages().get(
                    userId='me',
                    id=msg['id'],
                    format='metadata',
                    metadataHeaders=['From', 'To', 'Subject', 'Date']
                ).execute()

                # Extract headers
                headers = {h['name']: h['value'] for h in full_msg['payload']['headers']}
                subject = headers.get('Subject', '').lower()
                from_addr = headers.get('From', '').lower()
                snippet = full_msg.get('snippet', '').lower()

                # In catch-all mode, process ALL unread emails
                if self.catch_all:
                    self.logger.info(f"New email detected (catch-all): {headers.get('Subject', 'No Subject')}")
                    new_messages.append({
                        'id': msg['id'],
                        'thread_id': full_msg['threadId'],
                        'headers': headers,
                        'snippet': full_msg.get('snippet', '')
                    })
                    continue

                # Check for keywords in subject, from address, OR snippet (body preview)
                is_important = any(
                    kw in subject or kw in from_addr or kw in snippet
                    for kw in KEYWORDS
                )

                if is_important:
                    self.logger.info(f"New email detected: {headers.get('Subject', 'No Subject')}")
                    new_messages.append({
                        'id': msg['id'],
                        'thread_id': full_msg['threadId'],
                        'headers': headers,
                        'snippet': full_msg.get('snippet', '')
                    })
                else:
                    self.logger.debug(f"Email skipped (no keywords): {headers.get('Subject', 'No Subject')}")

            self.logger.info(f"New emails to process: {len(new_messages)}")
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

*Created by GmailWatcher - Process with Qwen Code*
'''
        
        # Create filename
        subject_safe = self.sanitize_filename(headers.get('Subject', 'No Subject')[:50])
        filepath = self.needs_action / f'EMAIL_{subject_safe}_{message["id"]}.md'
        
        filepath.write_text(content, encoding='utf-8')
        
        # Mark as processed
        self.processed_ids.add(message['id'])
        self._save_processed_ids()
        
        self.logger.info(f"Created action file: {filepath.name}")
        return filepath
    
    def _save_processed_ids(self):
        """Save processed message IDs to file."""
        self.processed_ids_file.write_text('\n'.join(self.processed_ids))


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='Gmail Watcher')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--credentials', type=str, default='credentials.json',
                        help='Path to Gmail credentials.json (default: credentials.json in project root)')
    parser.add_argument('--interval', type=int, default=120,
                        help='Check interval in seconds (default: 120)')
    parser.add_argument('--catch-all', action='store_true', default=CATCH_ALL_MODE,
                        help='Process ALL unread emails (ignores keyword filter)')
    args = parser.parse_args()

    # Resolve paths
    base_path = Path(__file__).parent.parent
    vault_path = Path(args.vault_path).resolve()

    # Check if credentials path is absolute or relative
    if Path(args.credentials).is_absolute():
        credentials_path = Path(args.credentials)
    else:
        credentials_path = base_path / args.credentials

    if not vault_path.exists():
        print(f"Error: Vault not found at {vault_path}")
        sys.exit(1)

    if not credentials_path.exists():
        print(f"Error: Credentials not found at {credentials_path}")
        sys.exit(1)

    watcher = GmailWatcher(
        str(vault_path),
        str(credentials_path),
        check_interval=args.interval,
        catch_all=args.catch_all
    )

    if not watcher.service:
        print("Error: Could not connect to Gmail. Check credentials and authentication.")
        sys.exit(1)

    print(f"\n[Gmail Watcher] Gmail Watcher started")
    print(f"  Vault: {vault_path}")
    print(f"  Check interval: {watcher.check_interval}s")
    if watcher.catch_all:
        print(f"  Mode: CATCH-ALL (processing ALL unread emails)")
    else:
        print(f"  Monitoring for keywords: {', '.join(KEYWORDS)}")
    print(f"\nPress Ctrl+C to stop\n")

    watcher.run()


if __name__ == '__main__':
    main()
