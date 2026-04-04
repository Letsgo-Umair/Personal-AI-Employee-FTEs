#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Authentication Script

Run this once to log in to LinkedIn and save the session.
Uses your regular Chrome browser to avoid LinkedIn's bot detection.

Usage:
    python watchers/auth_linkedin.py AI_Employee_Vault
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
    elif system == 'Darwin':
        return "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    else:  # Linux
        return "/usr/bin/google-chrome"
    
    return None


def main():
    """Authenticate with LinkedIn Web."""
    if len(sys.argv) > 1:
        vault_path = Path(sys.argv[1])
    else:
        vault_path = Path(__file__).parent.parent / 'AI_Employee_Vault'
    
    session_path = vault_path / '.linkedin_session'
    session_path.mkdir(parents=True, exist_ok=True)
    
    # Find Chrome executable
    chrome_path = find_chrome_path()
    
    print("=" * 60)
    print("LinkedIn Authentication")
    print("=" * 60)
    print(f"\nSession will be saved to: {session_path}")
    
    if chrome_path:
        print(f"Using Chrome: {chrome_path}")
    else:
        print("Chrome not found, using Chromium (may have limitations)")
    
    print("\nA browser window will open in 3 seconds...")
    print("\nINSTRUCTIONS:")
    print("1. Log in to LinkedIn when the browser opens")
    print("2. Use 'Continue with Google' if needed (Chrome only)")
    print("3. Wait for your feed to load completely")
    print("4. Close the browser window when done")
    print("\nPress Ctrl+C at any time to cancel\n")
    
    time.sleep(3)
    
    try:
        with sync_playwright() as p:
            # Launch browser VISIBLE (not headless) for authentication
            print("Opening browser...")
            
            # Use Chrome if available (better for Google sign-in)
            if chrome_path:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(session_path),
                    headless=False,  # Visible browser for login
                    executable_path=chrome_path,  # Use real Chrome
                    args=[
                        '--disable-gpu',
                        '--disable-dev-shm-usage',
                        '--no-sandbox',
                        '--disable-blink-features=AutomationControlled',
                        '--start-maximized',
                        '--disable-features=IsolateOrigins,site-per-process'
                    ],
                    viewport={'width': 1280, 'height': 800}
                )
            else:
                browser = p.chromium.launch_persistent_context(
                    user_data_dir=str(session_path),
                    headless=False,  # Visible browser for login
                    args=[
                        '--disable-gpu',
                        '--disable-dev-shm-usage',
                        '--no-sandbox',
                        '--disable-blink-features=AutomationControlled',
                        '--start-maximized'
                    ],
                    viewport={'width': 1280, 'height': 800}
                )
            
            page = browser.pages[0] if browser.pages else browser.new_page()
            
            # Set user agent to look like regular browser
            page.set_extra_http_headers({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            })
            
            print("Navigating to LinkedIn...")
            page.goto('https://www.linkedin.com/login', timeout=60000)
            
            print("\n✓ Browser opened. Please log in to LinkedIn.")
            print("  If using 'Continue with Google', complete the Google login.")
            print("  Waiting for you to complete login...")
            
            # Wait for user to log in (monitor for feed)
            max_wait = 300  # 5 minutes
            start_time = time.time()
            
            while time.time() - start_time < max_wait:
                try:
                    # Check if we're on the feed page (logged in)
                    if 'feed' in page.url or page.query_selector('[data-testid="feed"]'):
                        print("\n✓ Login detected! Feed loaded.")
                        time.sleep(3)  # Give extra time for session to save
                        break
                    
                    # Check if still on login page
                    if 'login' in page.url.lower():
                        time.sleep(2)
                        continue
                    
                except Exception as e:
                    time.sleep(2)
            
            print("\n✓ Session saved successfully!")
            print(f"  Location: {session_path}")
            print("\nYou can now run the LinkedIn Watcher:")
            print("  python watchers/linkedin_watcher.py AI_Employee_Vault")
            
            browser.close()
            return 0
    
    except KeyboardInterrupt:
        print("\n\n✗ Authentication cancelled by user")
        return 1
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
