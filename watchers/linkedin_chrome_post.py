#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Chrome Poster - Uses your already-logged-in Chrome browser

This script controls your existing Chrome browser where you're already logged in.

Usage:
    python watchers/linkedin_chrome_post.py "Your post content"
"""

import sys
import time
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("Error: playwright not installed.")
    print("Run: pip install playwright && playwright install chromium")
    sys.exit(1)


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
    return None


def main():
    """Post to LinkedIn using Chrome."""
    
    print("=" * 70)
    print("LinkedIn Chrome Poster")
    print("=" * 70)
    
    # Get post content
    if len(sys.argv) > 1:
        post_content = " ".join(sys.argv[1:])
    else:
        print("\nEnter your LinkedIn post content:")
        post_content = input("> ")
    
    if not post_content.strip():
        print("✗ No content provided")
        return 1
    
    print(f"\n✓ Post: {post_content[:100]}...")
    print(f"  Characters: {len(post_content)}/3000")
    
    # Find Chrome
    chrome_path = find_chrome_path()
    if not chrome_path:
        print("✗ Chrome not found!")
        return 1
    
    print(f"\nUsing Chrome: {chrome_path}")
    
    # Use existing Chrome profile
    user_data_dir = Path.home() / 'AppData' / 'Local' / 'Google' / 'Chrome' / 'User Data'
    
    print("\n⚠️  IMPORTANT: Close all Chrome windows before continuing!")
    print("   (Script needs exclusive access to Chrome)")
    print("\nStarting in 5 seconds...")
    
    for i in range(5, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    try:
        with sync_playwright() as p:
            # Launch Chrome with your existing profile
            print("\nOpening Chrome with your profile...")
            
            browser = p.chromium.launch_persistent_context(
                user_data_dir=str(user_data_dir),
                executable_path=chrome_path,
                headless=False,  # Visible browser
                args=[
                    '--disable-gpu',
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                ],
                viewport={'width': 1280, 'height': 800}
            )
            
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Go to LinkedIn
            print("Navigating to LinkedIn...")
            page.goto('https://www.linkedin.com/feed/', timeout=60000)
            
            # Wait for page to load
            print("Waiting for feed to load...")
            time.sleep(3)
            
            # Check if logged in
            if 'login' in page.url.lower():
                print("\n✗ Not logged in! Please log in manually, then close browser.")
                input("Press Enter when you've logged in...")
            
            print("\n" + "=" * 70)
            print("MANUAL STEPS (Browser is open)")
            print("=" * 70)
            print("""
The browser window should show your LinkedIn feed.

1. Click "Start a post" at the top of the feed

2. The script will type your post content automatically...
   (Watch the browser window)

3. After typing, REVIEW the content

4. Click "Post" button manually

5. Close the browser when done
            """)
            
            print("\nFinding post input box...")
            
            # Try to find and click the post box
            try:
                # Wait for post box to be available
                page.wait_for_selector('[data-testid="share-box-feed-entry"]', timeout=10000)
                
                # Click to open post composer
                post_box = page.locator('[data-testid="share-box-feed-entry"]').first
                post_box.click()
                
                print("✓ Post composer opened")
                
                # Wait for editor
                page.wait_for_selector('[contenteditable="true"]', timeout=5000)
                
                # Find editor and type
                editor = page.locator('[contenteditable="true"]').first
                
                print("Typing your post content...")
                editor.fill(post_content)
                
                print("✓ Content entered!")
                print("\nPlease review and click 'Post' button manually.")
                
                # Wait for user to post
                input("\nPress Enter when you've clicked Post...")
                
            except Exception as e:
                print(f"\n⚠️  Auto-fill failed: {e}")
                print("\nManual posting instructions:")
                print(f"Copy this text: {post_content}")
                print("Paste into LinkedIn post box and click Post")
                
                # Wait for user
                input("\nPress Enter when done...")
            
            browser.close()
            
            print("\n✓ Done!")
            
            # Save post record
            from datetime import datetime
            vault_path = Path(__file__).parent.parent / 'AI_Employee_Vault'
            posts_folder = vault_path / 'LinkedIn_Posts'
            posts_folder.mkdir(exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            post_file = posts_folder / f'POST_{timestamp}.md'
            
            post_file.write_text(f'''---
posted: {datetime.now().isoformat()}
platform: LinkedIn
status: published
character_count: {len(post_content)}
---

# LinkedIn Post

{post_content}

---

*Posted with LinkedIn Chrome Poster*
''', encoding='utf-8')
            
            print(f"✓ Post saved to: {post_file}")
            
            return 0
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nTry the manual poster instead:")
        print("  python watchers/linkedin_post_manual.py \"Your post\"")
        return 1


if __name__ == '__main__':
    sys.exit(main())
