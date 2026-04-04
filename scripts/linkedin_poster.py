#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Auto-Poster - 3-Step Workflow

Step 1: Run this script → enter topic → generates post → creates approval in /Pending_Approval/
Step 2: You approve (move file to /Approved/)
Step 3: Auto-posts to LinkedIn via Playwright → moves to /Done/

Usage:
    python scripts/linkedin_poster.py AI_Employee_Vault
"""

import sys
import time
import json
import logging
import signal
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Error: playwright not installed. Run: pip install playwright && playwright install chromium")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('LinkedInPoster')

LINKEDIN_FEED = 'https://www.linkedin.com/feed/'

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
    else:
        return "/usr/bin/google-chrome"

    return None


class LinkedInPoster:
    """Handles LinkedIn post creation, approval, and posting."""

    def __init__(self, vault_path: str):
        """
        Initialize the LinkedIn poster.

        Args:
            vault_path: Path to the Obsidian vault root
        """
        self.vault_path = Path(vault_path)
        self.session_path = self.vault_path / '.linkedin_session'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'

        # Ensure directories exist
        for folder in [self.pending_approval, self.approved, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)

        self.session_path.mkdir(parents=True, exist_ok=True)

        logger.info(f'LinkedInPoster initialized for vault: {self.vault_path}')

    def generate_post(self, topic: str) -> str:
        """
        Generate a professional LinkedIn post for the given topic.

        Args:
            topic: The topic for the post

        Returns:
            str: Generated post content
        """
        # Simple template-based generation (in production, use Qwen API)
        post = f"""I'm excited to share my thoughts on {topic}!

This is a topic that I'm passionate about and believe has significant impact in today's professional landscape. Here are a few key takeaways:

1️⃣ The landscape is evolving rapidly, and staying informed is crucial for success.

2️⃣ Collaboration and continuous learning are at the heart of professional growth in this area.

3️⃣ The future holds tremendous opportunities for those who adapt and innovate.

What are your thoughts on {topic}? I'd love to hear your perspective in the comments below! Let's start a conversation.

#ProfessionalGrowth #{topic.replace(' ', '')} #Innovation #Leadership"""

        return post

    def create_approval_request(self, topic: str, post_content: str) -> Path:
        """
        Create an approval request file in /Pending_Approval/.

        Args:
            topic: The post topic
            post_content: The generated post content

        Returns:
            Path: Path to the created approval file
        """
        timestamp = datetime.now()
        topic_safe = topic.replace(' ', '_').replace('/', '_')[:40]
        filename = f'LINKEDIN_{topic_safe}_{timestamp.strftime("%Y%m%d_%H%M%S")}.md'
        filepath = self.pending_approval / filename

        # Escape colons in YAML values
        subject_safe = topic.replace(':', '')

        content = f'''---
type: approval_request
action: linkedin_post
topic: {subject_safe}
created: {timestamp.isoformat()}
status: pending
---

# Approval Request: LinkedIn Post

**Topic:** {topic}
**Created:** {timestamp.strftime('%Y-%m-%d %H:%M:%S')}

---

## Post Content

{post_content}

---

## To Approve
Move this file to `/Approved/` folder to post on LinkedIn.

## To Reject
Move this file to `/Rejected/` folder to discard.

---

*Created by LinkedInPoster - Awaiting human approval*
'''

        filepath.write_text(content, encoding='utf-8')
        self.log_action('create_approval', {'topic': topic, 'file': filename})
        logger.info(f'Created approval request: {filename}')

        return filepath

    def get_approved_items(self) -> List[Path]:
        """Get all .md files in Approved folder."""
        if not self.approved.exists():
            return []
        return sorted(self.approved.glob('*.md'))

    def parse_approval_request(self, filepath: Path) -> Optional[Dict[str, Any]]:
        """Parse an approval request file."""
        try:
            content = filepath.read_text(encoding='utf-8')

            if not content.startswith('---'):
                return None

            end_marker = content.find('---', 3)
            if end_marker == -1:
                return None

            frontmatter = content[4:end_marker].strip()

            # Also extract action_type if present
            data = {}
            for line in frontmatter.split('\n'):
                if ':' in line:
                    key, value = line.split(':', 1)
                    data[key.strip()] = value.strip()

            # Extract post content from markdown body
            body_match = content.find('## Post Content')
            if body_match != -1:
                # Find the content after "---" that follows "## Post Content"
                sections = content.split('## Post Content')
                if len(sections) > 1:
                    post_section = sections[1].strip()
                    # Remove the leading "---" if present
                    if post_section.startswith('---'):
                        post_section = post_section[3:].strip()
                    # Remove the trailing "---" and "## To Approve" section
                    end_section = post_section.find('---')
                    if end_section != -1:
                        post_section = post_section[:end_section].strip()
                    data['post_content'] = post_section

            # Extract topic
            title_match = content.find('**Topic:**')
            if title_match != -1:
                title_line = content[title_match:]
                end_line = title_line.find('\n')
                if end_line != -1:
                    data['topic'] = title_line[len('**Topic:**'):end_line].strip()

            return data

        except Exception as e:
            logger.error(f"Error parsing {filepath.name}: {e}")
            return None

    def post_to_linkedin(self, post_content: str) -> bool:
        """
        Post content to LinkedIn using Playwright.

        Args:
            post_content: The post text content

        Returns:
            bool: True if successful
        """
        # Check if session exists
        if not self.session_path.exists() or not any(self.session_path.iterdir()):
            logger.error("LinkedIn session not found!")
            logger.error("Please authenticate first:")
            logger.error("  python watchers/auth_linkedin.py AI_Employee_Vault")
            return False

        chrome_path = find_chrome_path()

        try:
            with sync_playwright() as p:
                browser_args = [
                    '--disable-gpu',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                ]

                if chrome_path:
                    browser = p.chromium.launch_persistent_context(
                        user_data_dir=str(self.session_path),
                        headless=False,  # SHOW browser so user can see/login
                        executable_path=chrome_path,
                        args=browser_args
                    )
                else:
                    browser = p.chromium.launch_persistent_context(
                        user_data_dir=str(self.session_path),
                        headless=False,
                        args=browser_args
                    )

                page = browser.pages[0] if browser.pages else browser.new_page()

                # Navigate to LinkedIn feed
                logger.info("Navigating to LinkedIn feed...")
                try:
                    page.goto(LINKEDIN_FEED, timeout=60000)
                except PlaywrightTimeout:
                    logger.error("Timeout loading LinkedIn feed (60s). Check your internet connection.")
                    page.screenshot(path='debug_linkedin_timeout.png')
                    logger.info("Screenshot saved to debug_linkedin_timeout.png")
                    browser.close()
                    return False

                # Wait for page to load and check if logged in
                try:
                    page.wait_for_selector('body', timeout=30000)
                    time.sleep(3)

                    # Check if we're redirected to login page
                    current_url = page.url
                    if 'login' in current_url.lower():
                        logger.error("Not logged in to LinkedIn!")
                        logger.info("Browser is open - please log in manually and try again.")
                        logger.info("Waiting 60s for you to log in...")
                        time.sleep(60)
                        # Try navigating again
                        page.goto(LINKEDIN_FEED, timeout=60000)
                        time.sleep(3)

                        if 'login' in page.url.lower():
                            logger.error("Still on login page. Aborting.")
                            browser.close()
                            return False

                except PlaywrightTimeout:
                    logger.error("Timeout waiting for LinkedIn to load")
                    page.screenshot(path='debug_linkedin_load_timeout.png')
                    browser.close()
                    return False

                logger.info("LinkedIn feed loaded - you are logged in!")

                # Find and click the post box
                logger.info("Finding post box...")

                # Try multiple selectors for the post box
                selectors = [
                    '[data-placeholder*="Start a post"]',
                    'div[contenteditable="true"]',
                    '.share-box-feed-entry__trigger',
                    'button:has-text("Start a post")',
                    'button:has-text("Share something")',
                ]

                post_box = None
                for selector in selectors:
                    try:
                        post_box = page.locator(selector).first
                        if post_box.is_visible(timeout=5000):
                            logger.info(f"Found post box with selector: {selector}")
                            break
                    except Exception:
                        continue

                if not post_box or not post_box.is_visible(timeout=5000):
                    # Try clicking on the main feed area to reveal post box
                    logger.info("Trying alternative approach...")
                    page.wait_for_timeout(2000)

                    # Take screenshot for debugging
                    page.screenshot(path='debug_linkedin_postbox.png')
                    logger.info("Screenshot saved to debug_linkedin_postbox.png")

                    # Try clicking anywhere on the feed to reveal post box
                    try:
                        page.click('.scaffold-finite-feed__layout')
                        page.wait_for_timeout(2000)
                    except Exception:
                        pass

                    # Try again with selectors
                    for selector in selectors:
                        try:
                            post_box = page.locator(selector).first
                            if post_box.is_visible(timeout=5000):
                                logger.info(f"Found post box with selector: {selector}")
                                break
                        except Exception:
                            continue

                if not post_box or not post_box.is_visible(timeout=5000):
                    logger.error("Could not find LinkedIn post box")
                    logger.info("Please check debug_linkedin_postbox.png")
                    browser.close()
                    return False

                # Click post box and type content
                logger.info("Clicking post box and typing content...")
                post_box.click()
                page.wait_for_timeout(1000)

                # Type content character by character for reliability
                post_box.fill(post_content)
                page.wait_for_timeout(2000)

                # Find and click Post button
                logger.info("Finding Post button...")
                post_selectors = [
                    'button:has-text("Post")',
                    'button.artdeco-button--primary:has-text("Post")',
                    '[data-artdeco-is-focused="true"] ~ button',
                ]

                post_button = None
                for selector in post_selectors:
                    try:
                        post_button = page.locator(selector).first
                        if post_button.is_visible(timeout=5000):
                            logger.info(f"Found Post button with selector: {selector}")
                            break
                    except Exception:
                        continue

                if post_button and post_button.is_visible(timeout=5000):
                    logger.info("Clicking Post button...")
                    post_button.click()
                    page.wait_for_timeout(5000)

                    # Check if post was successful
                    try:
                        success_indicator = page.locator('text="Your post has been shared"').first
                        if success_indicator.is_visible(timeout=5000):
                            logger.info("Post shared successfully!")
                        else:
                            logger.info("Post may have been shared (no confirmation found)")
                    except Exception:
                        logger.info("Post submitted (confirmation not verified)")

                    browser.close()
                    return True
                else:
                    logger.error("Could not find Post button")
                    page.screenshot(path='debug_linkedin_postbutton.png')
                    browser.close()
                    return False

        except PlaywrightTimeout as e:
            logger.error(f"Timeout error: {e}")
            return False
        except Exception as e:
            logger.error(f"Error posting to LinkedIn: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False

    def log_action(self, action_type: str, details: dict):
        """Log an action to the logs folder."""
        today = datetime.now().strftime('%Y-%m-%d')
        log_file = self.logs / f'{today}.jsonl'

        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action_type': action_type,
            'actor': 'linkedin_poster',
            'details': details
        }

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry) + '\n')

    def process_approved(self) -> bool:
        """
        Process approved items (posts to LinkedIn).

        Returns:
            bool: True if any item was processed
        """
        approved_items = self.get_approved_items()

        if not approved_items:
            return False

        for item in approved_items:
            logger.info(f"Processing approved item: {item.name}")

            approval_data = self.parse_approval_request(item)
            if not approval_data:
                logger.error(f"Failed to parse {item.name}")
                continue

            action = approval_data.get('action', '') or approval_data.get('action_type', '')

            if action != 'linkedin_post':
                logger.warning(f"Unknown action: {action}")
                continue

            post_content = approval_data.get('post_content', '')
            topic = approval_data.get('topic', 'Unknown')

            if not post_content:
                logger.error(f"No post content found in {item.name}")
                continue

            logger.info(f"Posting to LinkedIn: {topic}")

            # Post to LinkedIn
            success = self.post_to_linkedin(post_content)

            if success:
                logger.info(f"Successfully posted: {topic}")
                self.log_action('linkedin_post_success', {'topic': topic, 'file': item.name})

                # Move to Done
                try:
                    if item.exists():
                        dest = self.done / item.name
                        item.rename(dest)
                        logger.info(f"Moved {item.name} to Done")
                    else:
                        logger.warning(f"File already moved/deleted: {item.name}")
                except Exception as e:
                    logger.error(f"Error moving file to Done: {e}")
            else:
                logger.error(f"Failed to post: {topic}")
                self.log_action('linkedin_post_failed', {'topic': topic, 'file': item.name})

                # Move to Failed_Actions
                try:
                    if item.exists():
                        failed_folder = self.vault_path / 'Failed_Actions'
                        failed_folder.mkdir(exist_ok=True)
                        dest = failed_folder / item.name
                        item.rename(dest)
                        logger.warning(f"Moved {item.name} to Failed_Actions")
                    else:
                        logger.warning(f"File already moved/deleted: {item.name}")
                except Exception as e:
                    logger.error(f"Error moving file to Failed_Actions: {e}")

        return True

    def run_auto_post_loop(self, interval: int = 10):
        """Run continuous loop monitoring /Approved/ folder."""
        logger.info(f"Starting auto-post loop (interval: {interval}s)")

        try:
            while True:
                self.process_approved()
                time.sleep(interval)
        except KeyboardInterrupt:
            logger.info("Auto-post loop stopped by user")

    def run_topic_mode(self, topic: Optional[str] = None):
        """
        Interactive mode: ask for topic, generate post, create approval.

        Args:
            topic: Pre-set topic (for non-interactive use)
        """
        if not topic:
            print("\n" + "=" * 60)
            print("LinkedIn Post Generator")
            print("=" * 60)
            topic = input("\nEnter topic for your LinkedIn post: ").strip()

            if not topic:
                print("No topic provided. Exiting.")
                return

        print(f"\nGenerating post for: {topic}")
        post_content = self.generate_post(topic)

        print("\n" + "-" * 60)
        print("GENERATED POST:")
        print("-" * 60)
        print(post_content)
        print("-" * 60)

        # Create approval request
        approval_file = self.create_approval_request(topic, post_content)

        print(f"\nApproval request created: {approval_file.name}")
        print(f"Location: {approval_file}")
        print("\nTo approve and post, move this file to /Approved/:")
        print(f'  move "{approval_file}" "{self.approved}"')
        print("\nThe auto-post loop will detect it and post automatically.")


def main():
    """Main entry point."""
    import argparse

    parser = argparse.ArgumentParser(description='LinkedIn Auto-Poster')
    parser.add_argument('vault_path', help='Path to Obsidian vault')
    parser.add_argument('--topic', type=str, default=None,
                        help='Post topic (skips interactive prompt)')
    parser.add_argument('--auto-post-loop', action='store_true',
                        help='Run continuous loop monitoring /Approved/')
    parser.add_argument('--interval', type=int, default=10,
                        help='Auto-post check interval in seconds')
    args = parser.parse_args()

    vault_path = Path(args.vault_path).resolve()

    if not vault_path.exists():
        print(f"Error: Vault not found at {vault_path}")
        sys.exit(1)

    poster = LinkedInPoster(str(vault_path))

    if args.auto_post_loop:
        # Step 3: Monitor /Approved/ and auto-post
        poster.run_auto_post_loop(interval=args.interval)
    else:
        # Step 1 & 2: Ask for topic, generate post, create approval
        poster.run_topic_mode(topic=args.topic)


if __name__ == '__main__':
    main()
