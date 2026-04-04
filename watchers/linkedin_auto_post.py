#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Auto Poster - Fully automated LinkedIn posting

Uses your Chrome browser to automatically post to LinkedIn.

Usage:
    python watchers/linkedin_auto_post.py "Your post content here"
"""

import sys
import time
from pathlib import Path
from datetime import datetime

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
    """Auto-post to LinkedIn."""
    
    print("=" * 70)
    print("LinkedIn Auto Poster")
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
    
    if len(post_content) > 3000:
        print("✗ Post exceeds 3000 character limit!")
        return 1
    
    # Find Chrome
    chrome_path = find_chrome_path()
    if not chrome_path:
        print("✗ Chrome not found!")
        return 1
    
    print(f"\nUsing Chrome: {chrome_path}")
    
    # Create a TEMPORARY profile for automation (doesn't interfere with your main Chrome)
    temp_profile = Path(__file__).parent.parent / 'AI_Employee_Vault' / '.linkedin_chrome_profile'
    temp_profile.mkdir(parents=True, exist_ok=True)
    
    print(f"\n📁 Using temp profile: {temp_profile}")
    print("\n⚠️  FIRST TIME: You need to log in once in this profile")
    print("   After login, the profile will be saved for future use")
    print("\nStarting in 5 seconds...")
    
    for i in range(5, 0, -1):
        print(f"{i}...")
        time.sleep(1)
    
    try:
        with sync_playwright() as p:
            print("\n🚀 Launching Chrome with temp profile...")
            
            browser = p.chromium.launch_persistent_context(
                user_data_dir=str(temp_profile),
                executable_path=chrome_path,
                headless=False,  # Visible so you can watch
                args=[
                    '--disable-gpu',
                    '--no-sandbox',
                    '--disable-blink-features=AutomationControlled',
                    '--window-size=1280,800',
                    '--disable-features=TranslateUI',
                    '--disable-features=LeakDetector',
                    '--disable-features=MediaRouter',
                ],
                viewport={'width': 1280, 'height': 800},
                ignore_default_args=['--enable-automation'],
                chromium_sandbox=False
            )
            
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Navigate to LinkedIn
            print("📍 Navigating to LinkedIn...")
            page.goto('https://www.linkedin.com/feed/', timeout=60000)
            
            # Wait for page load
            print("⏳ Waiting for feed to load...")
            time.sleep(5)
            
            # Check if logged in
            if 'login' in page.url.lower():
                print("\n✗ NOT LOGGED IN!")
                print("   Please log in manually in the browser window...")
                print("   Script will wait up to 2 minutes...")
                
                # Wait for login (check every 2 seconds)
                for _ in range(60):
                    time.sleep(2)
                    if 'feed' in page.url.lower():
                        print("✓ Logged in!")
                        break
                else:
                    print("✗ Login timeout. Please run auth_linkedin.py first.")
                    browser.close()
                    return 1
            
            print("✓ LinkedIn feed loaded")
            
            # Step 1: Click "Start a post"
            print("\n📝 Step 1/4: Opening post composer...")
            
            try:
                # Take a screenshot for debugging
                page.screenshot(path='debug_linkedin.png')
                print("   📸 Screenshot saved to debug_linkedin.png")
                
                # Try multiple selectors for post box
                selectors = [
                    'button:has-text("Start a post")',
                    'button:has-text("Start")',
                    '[data-testid="share-box-feed-entry"]',
                    '.share-box-feed-entry',
                    '.artdeco-button:has-text("Start")',
                    'div[role="button"]:has-text("Start a post")',
                ]
                
                post_button = None
                for selector in selectors:
                    try:
                        post_button = page.locator(selector).first
                        if post_button.is_visible(timeout=5000):
                            print(f"   ✓ Found with selector: {selector}")
                            break
                        post_button = None
                    except:
                        post_button = None
                        continue
                
                if post_button and post_button.is_visible():
                    post_button.click()
                    print("   ✓ Post composer opened")
                    time.sleep(3)
                else:
                    print("   ⚠️  Could not find post button with selectors")
                    print("   📋 Listing available buttons...")
                    
                    # List all buttons on page
                    buttons = page.locator('button').all()
                    print(f"   Found {len(buttons)} buttons")
                    for i, btn in enumerate(buttons[:10]):
                        try:
                            text = btn.inner_text(timeout=2000)
                            if text.strip():
                                print(f"     - {text.strip()[:50]}")
                        except:
                            pass
                    
                    # Try clicking at common post box location
                    print("   🎯 Trying to click at common post box location...")
                    try:
                        page.click('.share-box-feed-entry', timeout=5000)
                        print("   ✓ Clicked share box")
                        time.sleep(3)
                    except:
                        print("   ✗ Could not click share box")
            
            except Exception as e:
                print(f"   ⚠️  Error in step 1: {e}")
                print("   Continuing to next step...")
            
            # Step 2: Type the post content
            print("\n✍️  Step 2/4: Typing post content...")
            
            try:
                # Find the editor
                editor_selectors = [
                    '[contenteditable="true"]',
                    '.editor-content',
                    '[aria-label*="post"]',
                    'div[contenteditable]'
                ]
                
                editor = None
                for selector in editor_selectors:
                    try:
                        editor = page.locator(selector).first
                        if editor.is_visible(timeout=3000):
                            break
                    except:
                        continue
                
                if editor and editor.is_visible():
                    # Clear any existing content
                    editor.fill('')
                    # Type new content
                    editor.fill(post_content)
                    print("   ✓ Content entered")
                    time.sleep(2)
                else:
                    print("   ✗ Could not find editor")
                    browser.close()
                    return 1
            
            except Exception as e:
                print(f"   ✗ Error typing content: {e}")
                browser.close()
                return 1
            
            # Step 3: Wait a moment for LinkedIn to process
            print("\n⏳ Step 3/4: Waiting for LinkedIn to process...")
            time.sleep(3)
            
            # Step 4: Click Post button
            print("\n🚀 Step 4/4: Posting...")
            
            try:
                # Take screenshot
                page.screenshot(path='debug_linkedin_post.png')
                print("   📸 Screenshot saved to debug_linkedin_post.png")
                
                # Find post button with multiple selectors
                post_btn_selectors = [
                    'button:has-text("Post")',
                    'button:has-text("Post")',
                    'button[data-control-name="compose-submit"]',
                    '.share-actions__primary-control',
                    'button.artdeco-button:has-text("Post")',
                    '[data-test-id="inline-create-compose-post-submit-button"]',
                ]
                
                post_btn = None
                for selector in post_btn_selectors:
                    try:
                        post_btn = page.locator(selector).first
                        if post_btn.is_visible(timeout=3000):
                            print(f"   ✓ Found Post button with: {selector}")
                            break
                        post_btn = None
                    except:
                        continue
                
                if post_btn and post_btn.is_visible():
                    post_btn.click()
                    print("   ✓ Post button clicked!")
                    
                    # Wait for confirmation
                    print("⏳ Waiting for confirmation...")
                    time.sleep(5)
                    
                    # Check if post was successful
                    if 'feed' in page.url.lower():
                        print("\n✅ POST SUCCESSFUL!")
                    else:
                        print("\n⚠️  May need manual confirmation")
                else:
                    print("   ✗ Could not find Post button")
                    print("   📋 Available buttons:")
                    
                    # List buttons
                    buttons = page.locator('button').all()
                    for i, btn in enumerate(buttons[:15]):
                        try:
                            text = btn.inner_text(timeout=2000)
                            if text.strip():
                                print(f"     - {text.strip()[:50]}")
                        except:
                            pass
                    
                    print("\n   ⚠️  Please click Post manually in the browser")
                    print("   Waiting 15 seconds for manual post...")
                    time.sleep(15)
            
            except Exception as e:
                print(f"   ⚠️  Error clicking Post: {e}")
                print("   Please click Post manually in the browser")
                time.sleep(15)
            
            # Save post record
            print("\n💾 Saving post record...")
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
content: {post_content[:200]}
---

# LinkedIn Post

{post_content}

---

*Posted automatically with LinkedIn Auto Poster*
''', encoding='utf-8')
            
            print(f"✓ Saved to: {post_file}")
            
            # Keep browser open for a few seconds so user can see result
            print("\nBrowser will close in 5 seconds...")
            time.sleep(5)
            
            browser.close()
            
            print("\n✅ Done! Check your post at: https://www.linkedin.com/feed/")
            
            return 0
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Make sure all Chrome windows are closed before running")
        print("2. Try: python watchers/auth_linkedin.py AI_Employee_Vault")
        print("3. Or use manual poster: python watchers/linkedin_post_manual.py")
        return 1


if __name__ == '__main__':
    sys.exit(main())
