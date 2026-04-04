#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
WhatsApp Watcher - Monitors WhatsApp Web for urgent messages.

Uses Playwright for browser automation. Creates action files in the
Obsidian vault's /Needs_Action folder for Claude Code to process.

Usage:
    python whatsapp_watcher.py /path/to/vault [--interval 30]

Note: WhatsApp Web automation may violate WhatsApp's Terms of Service.
Use at your own risk.
"""

import sys
import time
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Error: playwright not installed. Run: pip install playwright && playwright install chromium")
    sys.exit(1)

# Add parent directory to path for base_watcher import
sys.path.insert(0, str(Path(__file__).parent.parent.parent / 'watchers'))

from base_watcher import BaseWatcher

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Keywords to filter important messages
KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'help', 'call me', 'as soon as possible']

# WhatsApp Web URL
WHATSAPP_WEB_URL = 'https://web.whatsapp.com'


class WhatsAppWatcher(BaseWatcher):
    """Watcher that monitors WhatsApp Web for urgent messages."""
    
    def __init__(self, vault_path: str, session_path: Optional[str] = None, check_interval: int = 30):
        """
        Initialize the WhatsApp watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            session_path: Path to store browser session (default: vault/.whatsapp_session)
            check_interval: Seconds between checks (default: 30)
        """
        super().__init__(vault_path, check_interval)
        
        self.session_path = Path(session_path) if session_path else self.vault_path / '.whatsapp_session'
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        self.processed_messages_file = self.vault_path / '.whatsapp_processed'
        self.processed_messages = set()
        
        # Load previously processed messages
        if self.processed_messages_file.exists():
            self.processed_messages = set(self.processed_messages_file.read_text().splitlines())
        
        self.logger.info(f"Session path: {self.session_path}")
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new unread messages with keywords.
        
        Returns:
            list: New messages to process
        """
        messages = []
        
        try:
            with sync_playwright() as p:
                # Launch browser with persistent context
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=True,
                    args=[
                        '--disable-gpu',
                        '--disable-dev-shm-usage',
                        '--no-sandbox'
                    ]
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to WhatsApp Web
                self.logger.info("Navigating to WhatsApp Web...")
                page.goto(WHATSAPP_WEB_URL, timeout=60000)
                
                # Wait for chat list to load (indicates logged in)
                try:
                    page.wait_for_selector('[data-testid="chat-list"]', timeout=30000)
                except PlaywrightTimeout:
                    self.logger.warning("WhatsApp Web not loaded. May need QR code scan.")
                    browser.close()
                    return []
                
                # Small delay for content to load
                time.sleep(2)
                
                # Find unread messages
                # WhatsApp Web marks unread chats with aria-label containing "unread"
                unread_chats = page.query_selector_all('[aria-label*="unread"], [data-testid="unread-chat"]')
                
                for chat in unread_chats:
                    try:
                        # Get chat name/number
                        name_elem = chat.query_selector('[data-testid="chat-info"]')
                        chat_name = name_elem.inner_text() if name_elem else "Unknown"
                        
                        # Get message preview
                        message_elem = chat.query_selector('[data-testid="conversation-snippet"]')
                        message_text = message_elem.inner_text() if message_elem else ""
                        
                        # Check for keywords
                        message_lower = message_text.lower()
                        if any(kw in message_lower for kw in KEYWORDS):
                            # Generate unique ID
                            msg_id = f"{chat_name}_{datetime.now().strftime('%Y%m%d%H%M')}"
                            
                            if msg_id not in self.processed_messages:
                                messages.append({
                                    'id': msg_id,
                                    'chat_name': chat_name,
                                    'message': message_text,
                                    'timestamp': datetime.now().isoformat()
                                })
                                self.logger.info(f"Found urgent message from {chat_name}")
                    
                    except Exception as e:
                        self.logger.debug(f"Error processing chat: {e}")
                        continue
                
                browser.close()
        
        except Exception as e:
            self.logger.error(f"Error checking WhatsApp: {e}")
        
        return messages
    
    def create_action_file(self, message: Dict[str, Any]) -> Path:
        """
        Create a .md action file for the WhatsApp message.
        
        Args:
            message: Message details
            
        Returns:
            Path: Path to created file
        """
        content = f'''---
type: whatsapp
from: {message['chat_name']}
subject: Urgent WhatsApp Message
received: {message['timestamp']}
priority: high
status: pending
chat_id: {message['id']}
---

# WhatsApp Message for Processing

**From:** {message['chat_name']}

**Received:** {datetime.fromisoformat(message['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}

---

## Message Content

{message['message']}

---

## Suggested Actions

- [ ] Reply on WhatsApp
- [ ] Take required action
- [ ] Mark as done

---

*Created by WhatsAppWatcher - Process with Claude Code*
'''
        
        # Create filename
        chat_safe = self.sanitize_filename(message['chat_name'][:30])
        filepath = self.needs_action / f'WHATSAPP_{chat_safe}_{message["id"]}.md'
        
        filepath.write_text(content, encoding='utf-8')
        
        # Mark as processed
        self.processed_messages.add(message['id'])
        self._save_processed_messages()
        
        return filepath
    
    def _save_processed_messages(self):
        """Save processed message IDs to file."""
        self.processed_messages_file.write_text('\n'.join(self.processed_messages))
    
    def run(self):
        """Main loop - run the watcher continuously."""
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        self.logger.info(f'Session path: {self.session_path}')
        
        try:
            while True:
                try:
                    items = self.check_for_updates()
                    for item in items:
                        try:
                            filepath = self.create_action_file(item)
                            self.logger.info(f'Created action file: {filepath.name}')
                        except Exception as e:
                            self.logger.error(f'Error creating action file: {e}')
                except Exception as e:
                    self.logger.error(f'Error in check cycle: {e}')
                
                time.sleep(self.check_interval)
        except KeyboardInterrupt:
            self.logger.info(f'{self.__class__.__name__} stopped by user')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='WhatsApp Watcher')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--session', type=str, default=None, 
                        help='Path to store browser session')
    parser.add_argument('--interval', type=int, default=30, 
                        help='Check interval in seconds (default: 30)')
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f"Error: Vault not found at {vault_path}")
        sys.exit(1)
    
    watcher = WhatsAppWatcher(
        str(vault_path), 
        session_path=args.session, 
        check_interval=args.interval
    )
    watcher.run()


if __name__ == '__main__':
    main()
