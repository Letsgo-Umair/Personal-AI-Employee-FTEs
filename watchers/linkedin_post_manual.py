#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LinkedIn Manual Poster - Post to LinkedIn with manual browser control

This script lets YOU control the browser while it helps with posting.

Usage:
    python watchers/linkedin_post_manual.py "Your post content here"
    
Example:
    python watchers/linkedin_post_manual.py "Excited to announce our new AI Employee project! #AI #Automation"
"""

import sys
import time
import webbrowser
from pathlib import Path

try:
    import pyautogui
    print("✓ pyautogui installed (for keyboard/mouse control)")
except ImportError:
    print("Note: pyautogui not installed. Install with: pip install pyautogui")
    pyautogui = None


def main():
    """Post to LinkedIn with manual browser control."""
    
    print("=" * 70)
    print("LinkedIn Manual Poster")
    print("=" * 70)
    
    # Get post content
    if len(sys.argv) > 1:
        post_content = " ".join(sys.argv[1:])
    else:
        print("\nEnter your LinkedIn post content:")
        print("(Type your message, then press Enter)")
        post_content = input("> ")
    
    if not post_content.strip():
        print("✗ No content provided")
        return 1
    
    print(f"\n✓ Post content: {post_content[:100]}...")
    print(f"  Character count: {len(post_content)}")
    
    # Check character limit
    if len(post_content) > 3000:
        print("✗ Post exceeds 3000 character limit!")
        return 1
    
    print("\n" + "=" * 70)
    print("INSTRUCTIONS")
    print("=" * 70)
    print("\n1. LinkedIn will open in your default browser in 5 seconds...")
    print("2. If not logged in, log in manually")
    print("3. Click 'Start a post' at the top of your feed")
    print("4. Paste or type your post content")
    print("5. Click 'Post' button")
    print("\nPress Ctrl+C to cancel\n")
    
    # Countdown
    for i in range(5, 0, -1):
        print(f"Opening in {i}...")
        time.sleep(1)
    
    # Open LinkedIn in default browser
    print("\n✓ Opening LinkedIn...")
    webbrowser.open('https://www.linkedin.com/feed/')
    
    print("\n" + "=" * 70)
    print("POSTING STEPS")
    print("=" * 70)
    print("""
1. Wait for LinkedIn feed to load

2. Click on "Start a post" box at the top of your feed
   (It says "What do you want to talk about?")

3. Copy this content (Ctrl+C):
   ─────────────────────────────────────────────────────────────
   {content}
   ─────────────────────────────────────────────────────────────

4. Paste into LinkedIn post box (Ctrl+V)

5. Add hashtags if needed (suggested: #AI #Automation #Innovation)

6. Click the blue "Post" button

7. Come back here and press Enter when done
    """.format(content=post_content))
    
    # Wait for user to complete
    input("\nPress Enter when you've posted...")
    
    print("\n✓ Post completed!")
    print("\nTip: Check your post at: https://www.linkedin.com/feed/")
    
    # Save post to vault for tracking
    vault_path = Path(__file__).parent.parent / 'AI_Employee_Vault'
    posts_folder = vault_path / 'LinkedIn_Posts'
    posts_folder.mkdir(exist_ok=True)
    
    from datetime import datetime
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

*Posted manually with LinkedIn Manual Poster*
''', encoding='utf-8')
    
    print(f"✓ Post saved to: {post_file}")
    
    return 0


if __name__ == '__main__':
    sys.exit(main())
