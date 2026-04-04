#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail Authentication Script

Run this once to authenticate with Gmail API and create token.json
"""

import sys
from pathlib import Path

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
except ImportError:
    print("Error: Google libraries not installed.")
    print("Run: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    sys.exit(1)

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.compose',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.labels'
]


def main():
    """Authenticate with Gmail API."""
    base_path = Path(__file__).parent.parent
    
    # Find credentials.json
    credentials_path = base_path / 'credentials.json'
    
    if not credentials_path.exists():
        print("Error: credentials.json not found!")
        print(f"\nExpected at: {credentials_path}")
        print("\nTo get credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download credentials.json")
        print("6. Place it in the project root directory")
        return 1
    
    # Token path (saved in vault)
    vault_path = base_path / 'AI_Employee_Vault'
    token_path = vault_path / '.token.json'
    
    creds = None
    
    # Check for existing token
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        
        if creds and creds.valid:
            print("✓ Existing valid token found. Authentication not needed.")
            print(f"  Token: {token_path}")
            return 0
        
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired token...")
            try:
                creds.refresh(Request())
                with open(str(token_path), 'w') as token:
                    token.write(creds.to_json())
                print("✓ Token refreshed successfully!")
                return 0
            except Exception as e:
                print(f"Token refresh failed: {e}")
    
    # Start OAuth flow
    print("Starting Gmail OAuth authentication...")
    print(f"Using credentials from: {credentials_path}")
    print("\nOpening browser for authentication...")
    print("If browser doesn't open automatically, visit the URL shown below.")
    
    try:
        flow = InstalledAppFlow.from_client_secrets_file(
            str(credentials_path), SCOPES)
        creds = flow.run_local_server(port=0)
        
        # Save credentials
        vault_path.mkdir(exist_ok=True)
        with open(str(token_path), 'w') as token:
            token.write(creds.to_json())
        
        print("\n✓ Authentication successful!")
        print(f"Token saved to: {token_path}")
        print("\nYou can now run the Gmail Watcher:")
        print("  python watchers/gmail_watcher.py AI_Employee_Vault")
        return 0
        
    except Exception as e:
        print(f"\n✗ Authentication failed: {e}")
        return 1


if __name__ == '__main__':
    sys.exit(main())
