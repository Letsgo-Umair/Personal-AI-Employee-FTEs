#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Watcher - Monitors LinkedIn for engagement and posts content.

Uses Playwright for browser automation. Creates action files in the
Obsidian vault's /Needs_Action folder for Qwen Code to process.

Usage:
    python watchers/linkedin_watcher.py /path/to/vault [--interval 300]

Note: LinkedIn automation may violate LinkedIn's Terms of Service.
Use at your own risk for personal automation only.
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

# Add watchers to path for base_watcher import
sys.path.insert(0, str(Path(__file__).parent))

from base_watcher import BaseWatcher

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# LinkedIn URLs
LINKEDIN_URL = 'https://www.linkedin.com'
LINKEDIN_FEED = 'https://www.linkedin.com/feed/'
LINKEDIN_NOTIFICATIONS = 'https://www.linkedin.com/notifications/'

# Keywords for monitoring engagement
ENGAGEMENT_KEYWORDS = ['comment', 'message', 'connection request', 'congratulations']


def find_chrome_path():
    """Find Google Chrome installation path."""
    import platform
    system = platform.system()
    
    if system == 'Windows':
        paths = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe",
        ]
        for path in paths:
            expanded = Path(path.expandvars(path) if '%' in path else path)
            if expanded.exists():
                return str(expanded)
    elif system == 'Darwin':
        return "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    else:  # Linux
        return "/usr/bin/google-chrome"
    
    return None


class LinkedInWatcher(BaseWatcher):
    """Watcher that monitors LinkedIn for engagement and can post updates."""
    
    def __init__(self, vault_path: str, session_path: Optional[str] = None, check_interval: int = 300):
        """
        Initialize the LinkedIn watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root
            session_path: Path to store browser session (default: vault/.linkedin_session)
            check_interval: Seconds between checks (default: 300 / 5 minutes)
        """
        super().__init__(vault_path, check_interval)
        
        self.session_path = Path(session_path) if session_path else self.vault_path / '.linkedin_session'
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        self.processed_notifications_file = self.vault_path / '.linkedin_processed'
        self.processed_notifications = set()
        
        # Load previously processed notifications
        if self.processed_notifications_file.exists():
            self.processed_notifications = set(self.processed_notifications_file.read_text().splitlines())
        
        self.logger.info(f"Session path: {self.session_path}")
    
    def check_for_updates(self) -> List[Dict[str, Any]]:
        """
        Check for new LinkedIn notifications and engagement.
        
        Returns:
            list: New notifications to process
        """
        notifications = []
        
        # Check if session exists
        session_exists = self.session_path.exists() and any(self.session_path.iterdir())
        
        if not session_exists:
            self.logger.warning("LinkedIn session not found. Please run: python watchers/auth_linkedin.py")
            return []
        
        # Find Chrome path
        chrome_path = find_chrome_path()
        
        try:
            with sync_playwright() as p:
                # Launch browser with persistent context using Chrome
                browser_args = [
                    '--disable-gpu',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                ]
                
                if chrome_path:
                    browser = p.chromium.launch_persistent_context(
                        user_data_dir=str(self.session_path),
                        headless=True,
                        executable_path=chrome_path,  # Use real Chrome
                        args=browser_args
                    )
                else:
                    browser = p.chromium.launch_persistent_context(
                        user_data_dir=str(self.session_path),
                        headless=True,
                        args=browser_args
                    )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn
                self.logger.info("Navigating to LinkedIn...")
                page.goto(LINKEDIN_URL, timeout=60000)
                
                # Wait for page to load (check if logged in)
                try:
                    page.wait_for_selector('[data-testid="feed"]', timeout=30000)
                except PlaywrightTimeout:
                    # May need to log in
                    self.logger.warning("LinkedIn not loaded. May need manual login.")
                    
                    # Check if we're at login page
                    if 'login' in page.url.lower():
                        self.logger.info("Please log in to LinkedIn manually. Waiting 60 seconds...")
                        time.sleep(60)
                    
                    browser.close()
                    return []
                
                # Small delay for content to load
                time.sleep(2)
                
                # Navigate to notifications
                try:
                    page.goto(LINKEDIN_NOTIFICATIONS, timeout=30000)
                    time.sleep(3)
                    
                    # Find notification elements
                    notification_elements = page.query_selector_all('li.notification-item, [data-testid="notification"]')
                    
                    for notif in notification_elements[:10]:  # Limit to 10 notifications
                        try:
                            # Get notification text
                            text_elem = notif.query_selector('.notification-item__message, .app-aware-link')
                            notification_text = text_elem.inner_text() if text_elem else ""
                            
                            # Get timestamp if available
                            time_elem = notif.query_selector('time')
                            timestamp = time_elem.get_attribute('datetime') if time_elem else datetime.now().isoformat()
                            
                            # Check for important keywords
                            notification_lower = notification_text.lower()
                            is_important = any(kw in notification_lower for kw in ENGAGEMENT_KEYWORDS)
                            
                            if is_important:
                                # Generate unique ID
                                notif_id = f"linkedin_{datetime.now().strftime('%Y%m%d%H%M%S')}_{hash(notification_text) % 10000}"
                                
                                if notif_id not in self.processed_notifications:
                                    notifications.append({
                                        'id': notif_id,
                                        'type': 'engagement',
                                        'message': notification_text,
                                        'timestamp': timestamp
                                    })
                                    self.logger.info(f"Found important notification: {notification_text[:50]}...")
                        
                        except Exception as e:
                            self.logger.debug(f"Error processing notification: {e}")
                            continue
                
                except Exception as e:
                    self.logger.debug(f"Error checking notifications: {e}")
                
                browser.close()
        
        except Exception as e:
            self.logger.error(f"Error checking LinkedIn: {e}")
        
        return notifications
    
    def create_action_file(self, notification: Dict[str, Any]) -> Path:
        """
        Create a .md action file for the LinkedIn notification.
        
        Args:
            notification: Notification details
            
        Returns:
            Path: Path to created file
        """
        content = f'''---
type: linkedin_engagement
source: LinkedIn
subject: LinkedIn Engagement
received: {notification['timestamp']}
priority: medium
status: pending
linkedin_id: {notification['id']}
---

# LinkedIn Engagement for Processing

**Type:** {notification['type']}

**Received:** {datetime.fromisoformat(notification['timestamp']).strftime('%Y-%m-%d %H:%M:%S')}

---

## Notification Content

{notification['message']}

---

## Suggested Actions

- [ ] Review notification on LinkedIn
- [ ] Respond to comment/message if needed
- [ ] Accept connection request if relevant
- [ ] Mark as processed

---

*Created by LinkedInWatcher - Process with Qwen Code*
'''
        
        # Create filename
        filepath = self.needs_action / f'LINKEDIN_{notification["id"]}.md'
        
        filepath.write_text(content, encoding='utf-8')
        
        # Mark as processed
        self.processed_notifications.add(notification['id'])
        self._save_processed_notifications()
        
        self.logger.info(f"Created action file: {filepath.name}")
        return filepath
    
    def create_post(self, content: str) -> bool:
        """
        Create a LinkedIn post.
        
        Args:
            content: Post content
            
        Returns:
            bool: True if successful
        """
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.session_path),
                    headless=False,  # Show browser for posting
                    args=[
                        '--disable-gpu',
                        '--disable-dev-shm-usage',
                        '--no-sandbox'
                    ]
                )
                
                page = browser.pages[0] if browser.pages else browser.new_page()
                
                # Navigate to LinkedIn feed
                page.goto(LINKEDIN_FEED, timeout=60000)
                page.wait_for_selector('[data-testid="share-box-feed-entry"]', timeout=30000)
                
                # Click to start a post
                start_post_button = page.locator('[data-testid="share-box-feed-entry"]').first
                start_post_button.click()
                
                # Wait for post editor
                page.wait_for_selector('[contenteditable="true"]', timeout=10000)
                
                # Find the editor and type content
                editor = page.locator('[contenteditable="true"]').first
                editor.fill(content)
                
                # Click post button (user can review before final click)
                self.logger.info("Post content filled. Please review and click 'Post' manually.")
                
                browser.close()
                return True
        
        except Exception as e:
            self.logger.error(f"Error creating post: {e}")
            return False
    
    def _save_processed_notifications(self):
        """Save processed notification IDs to file."""
        self.processed_notifications_file.write_text('\n'.join(self.processed_notifications))
    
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
    
    parser = argparse.ArgumentParser(description='LinkedIn Watcher')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--session', type=str, default=None,
                        help='Path to store browser session')
    parser.add_argument('--interval', type=int, default=300,
                        help='Check interval in seconds (default: 300)')
    args = parser.parse_args()
    
    vault_path = Path(args.vault_path).resolve()
    
    if not vault_path.exists():
        print(f"Error: Vault not found at {vault_path}")
        sys.exit(1)
    
    watcher = LinkedInWatcher(
        str(vault_path),
        session_path=args.session,
        check_interval=args.interval
    )
    
    print(f"\n✓ LinkedIn Watcher started")
    print(f"  Vault: {vault_path}")
    print(f"  Check interval: {watcher.check_interval}s")
    print(f"  Session: {watcher.session_path}")
    print(f"\nNote: First run may require manual LinkedIn login")
    print(f"\nPress Ctrl+C to stop\n")
    
    watcher.run()


if __name__ == '__main__':
    main()
