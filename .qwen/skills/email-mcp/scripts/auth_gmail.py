#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gmail Authentication Script

Run this once to authenticate with Gmail API and create token.json
"""

import os
from pathlib import Path

from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# If modifying scopes, delete token.json.
SCOPES = [
    'https://www.googleapis.com/auth/gmail.compose',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.labels',
    'https://www.googleapis.com/auth/gmail.send'
]


def main():
    """Authenticate with Gmail API."""
    creds = None
    
    # Find credentials.json
    possible_paths = [
        Path(__file__).parent / 'credentials.json',
        Path.home() / '.config' / 'email-mcp' / 'credentials.json',
    ]
    
    credentials_path = None
    for path in possible_paths:
        if path.exists():
            credentials_path = path
            break
    
    if not credentials_path:
        print("Error: credentials.json not found!")
        print("\nTo get credentials:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download credentials.json")
        print("6. Place it in this folder or ~/.config/email-mcp/")
        return 1
    
    # Check for existing token
    token_path = Path(__file__).parent / 'token.json'
    
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        
        if creds and creds.valid:
            print("✓ Existing valid token found. Authentication not needed.")
            return 0
        
        if creds and creds.expired and creds.refresh_token:
            print("Refreshing expired token...")
            try:
                from google.auth.transport.requests import Request
                creds.refresh(Request())
                print("✓ Token refreshed successfully!")
                with open(str(token_path), 'w') as token:
                    token.write(creds.to_json())
                return 0
            except Exception as e:
                print(f"Token refresh failed: {e}")
    
    # Start OAuth flow
    print("Starting Gmail OAuth authentication...")
    print(f"Using credentials from: {credentials_path}")
    
    flow = InstalledAppFlow.from_client_secrets_file(
        str(credentials_path), SCOPES)
    
    print("\nOpening browser for authentication...")
    print("If browser doesn't open, visit the URL shown below.")
    
    creds = flow.run_local_server(port=0)
    
    # Save credentials
    with open(str(token_path), 'w') as token:
        token.write(creds.to_json())
    
    print("\n✓ Authentication successful!")
    print(f"Token saved to: {token_path}")
    print("\nYou can now use the Email MCP server.")
    return 0


if __name__ == '__main__':
    exit(main())
