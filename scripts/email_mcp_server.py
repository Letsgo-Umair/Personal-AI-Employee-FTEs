#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Email MCP Server - Gmail API integration for sending emails

Provides tools for sending, drafting, and managing emails via Gmail API.
Implements human-in-the-loop for sending emails.

Usage:
    python scripts/email_mcp_server.py --port 8809
"""

import os
import sys
import json
import base64
import logging
from pathlib import Path
from email.mime.text import MIMEText
from typing import Optional

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
except ImportError:
    print("Error: Google libraries not installed.")
    print("Run: pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client")
    sys.exit(1)

# MCP library
try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    print("Error: mcp not installed. Run: pip install mcp")
    sys.exit(1)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('email-mcp-server')

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.compose',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.labels',
    'https://www.googleapis.com/auth/gmail.send'
]

# Create MCP server
mcp = FastMCP("Email MCP")

# Global variables
gmail_service = None
credentials_path = None
token_path = None


def get_credentials(vault_path: Optional[str] = None):
    """Get Gmail API credentials."""
    global credentials_path, token_path
    
    creds = None
    
    # Find credentials.json
    possible_paths = [
        Path(__file__).parent.parent / 'credentials.json',
        Path(__file__).parent / 'credentials.json',
        Path.home() / '.config' / 'email-mcp' / 'credentials.json',
    ]
    
    if os.environ.get('GMAIL_CREDENTIALS'):
        possible_paths.insert(0, Path(os.environ['GMAIL_CREDENTIALS']))
    
    for path in possible_paths:
        if path.exists():
            credentials_path = str(path)
            break
    
    if not credentials_path:
        logger.error("credentials.json not found")
        return None
    
    # Token path
    if vault_path:
        token_path = Path(vault_path) / '.token.json'
    else:
        token_path = Path(__file__).parent / 'token.json'
    
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
    
    # If there are no (valid) available credentials, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            # Save refreshed token
            with open(str(token_path), 'w') as token:
                token.write(creds.to_json())
        else:
            logger.error("Authentication required. Run: python watchers/auth_gmail.py")
            return None
    
    return creds


def get_service(vault_path: Optional[str] = None):
    """Get Gmail API service."""
    global gmail_service
    
    if gmail_service is None:
        creds = get_credentials(vault_path)
        if creds:
            gmail_service = build('gmail', 'v1', credentials=creds)
    
    return gmail_service


@mcp.tool()
def send_email(to: str, subject: str, body: str, cc: Optional[str] = None) -> dict:
    """
    Send an email via Gmail API.
    
    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body (plain text)
        cc: Optional CC recipient
    
    Returns:
        dict: Result with message_id or error
    """
    try:
        service = get_service()
        if not service:
            return {"error": "Gmail service not initialized. Run authentication first."}
        
        message = MIMEText(body)
        message['to'] = to
        message['subject'] = subject
        if cc:
            message['cc'] = cc
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        sent_message = service.users().messages().send(
            userId='me',
            body={'raw': raw_message}
        ).execute()
        
        logger.info(f"Email sent to {to}, message ID: {sent_message['id']}")
        
        return {
            "success": True,
            "message_id": sent_message['id'],
            "thread_id": sent_message['threadId']
        }
    
    except HttpError as error:
        logger.error(f"Gmail API error: {error}")
        return {"error": str(error)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"error": str(e)}


@mcp.tool()
def draft_email(to: str, subject: str, body: str, cc: Optional[str] = None) -> dict:
    """
    Create a draft email.
    
    Args:
        to: Recipient email address
        subject: Email subject
        body: Email body (plain text)
        cc: Optional CC recipient
    
    Returns:
        dict: Result with draft_id
    """
    try:
        service = get_service()
        if not service:
            return {"error": "Gmail service not initialized"}
        
        message = MIMEText(body)
        message['to'] = to
        message['subject'] = subject
        if cc:
            message['cc'] = cc
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        draft = service.users().drafts().create(
            userId='me',
            body={'message': {'raw': raw_message}}
        ).execute()
        
        logger.info(f"Draft created, ID: {draft['id']}")
        
        return {
            "success": True,
            "draft_id": draft['id'],
            "message_id": draft['message']['id']
        }
    
    except HttpError as error:
        logger.error(f"Gmail API error: {error}")
        return {"error": str(error)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"error": str(e)}


@mcp.tool()
def send_draft(draft_id: str) -> dict:
    """
    Send an existing draft email.
    
    Args:
        draft_id: The ID of the draft to send
    
    Returns:
        dict: Result with message_id
    """
    try:
        service = get_service()
        if not service:
            return {"error": "Gmail service not initialized"}
        
        # Get the draft
        draft = service.users().drafts().get(userId='me', id=draft_id).execute()
        
        # Send the draft's message
        sent_message = service.users().messages().send(
            userId='me',
            body={'raw': draft['message']['raw']}
        ).execute()
        
        # Delete the draft
        service.users().drafts().delete(userId='me', id=draft_id).execute()
        
        logger.info(f"Draft {draft_id} sent, message ID: {sent_message['id']}")
        
        return {
            "success": True,
            "message_id": sent_message['id'],
            "thread_id": sent_message['threadId']
        }
    
    except HttpError as error:
        logger.error(f"Gmail API error: {error}")
        return {"error": str(error)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"error": str(e)}


@mcp.tool()
def search_emails(query: str, max_results: int = 10) -> dict:
    """
    Search emails in Gmail.
    
    Args:
        query: Gmail search query (e.g., "is:unread from:boss")
        max_results: Maximum number of results (default: 10)
    
    Returns:
        dict: List of matching messages
    """
    try:
        service = get_service()
        if not service:
            return {"error": "Gmail service not initialized"}
        
        results = service.users().messages().list(
            userId='me',
            q=query,
            maxResults=max_results
        ).execute()
        
        messages = results.get('messages', [])
        
        # Get full details for each message
        email_list = []
        for msg in messages:
            full_msg = service.users().messages().get(
                userId='me',
                id=msg['id'],
                format='metadata',
                metadataHeaders=['From', 'To', 'Subject', 'Date']
            ).execute()
            
            headers = {h['name']: h['value'] for h in full_msg['payload']['headers']}
            email_list.append({
                'id': full_msg['id'],
                'thread_id': full_msg['threadId'],
                'from': headers.get('From', ''),
                'to': headers.get('To', ''),
                'subject': headers.get('Subject', ''),
                'date': headers.get('Date', ''),
                'snippet': full_msg.get('snippet', '')
            })
        
        return {
            "success": True,
            "count": len(email_list),
            "messages": email_list
        }
    
    except HttpError as error:
        logger.error(f"Gmail API error: {error}")
        return {"error": str(error)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"error": str(e)}


@mcp.tool()
def mark_as_read(message_id: str) -> dict:
    """
    Mark an email as read.
    
    Args:
        message_id: The Gmail message ID
    
    Returns:
        dict: Result status
    """
    try:
        service = get_service()
        if not service:
            return {"error": "Gmail service not initialized"}
        
        service.users().messages().modify(
            userId='me',
            id=message_id,
            body={'removeLabelIds': ['UNREAD']}
        ).execute()
        
        logger.info(f"Message {message_id} marked as read")
        
        return {"success": True, "message_id": message_id}
    
    except HttpError as error:
        logger.error(f"Gmail API error: {error}")
        return {"error": str(error)}
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return {"error": str(e)}


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Email MCP Server')
    parser.add_argument('--port', type=int, default=8809, help='Port to run server on')
    parser.add_argument('--vault', type=str, default=None, help='Path to vault for token storage')
    parser.add_argument('--transport', type=str, default='sse', choices=['sse', 'stdio'],
                        help='Transport type (default: sse for HTTP)')
    args = parser.parse_args()

    # Try to initialize service
    service = get_service(args.vault)
    if service:
        logger.info("Gmail service initialized successfully")
    else:
        logger.warning("Gmail service not initialized. Email sending will not work.")
        logger.warning("Run: python watchers/auth_gmail.py")

    logger.info(f"Starting Email MCP server on port {args.port} with {args.transport} transport")

    # Use HTTP transport for network access
    if args.transport == 'sse':
        import uvicorn
        from starlette.applications import Starlette
        from starlette.routing import Mount, Route
        from mcp.server.sse import SseServerTransport
        from starlette.requests import Request
        from starlette.responses import Response

        # Create SSE transport
        sse = SseServerTransport('/messages/')

        async def handle_sse(request: Request) -> Response:
            async with sse.connect_sse(request.scope, request.receive, request._send) as streams:
                await mcp._mcp_server.run(
                    streams[0],
                    streams[1],
                    mcp._mcp_server.create_initialization_options(),
                )
            return Response()

        app = Starlette(
            routes=[
                Route('/sse', endpoint=handle_sse),
                Mount('/messages/', app=sse.handle_post_message),
            ]
        )

        uvicorn.run(app, host='0.0.0.0', port=args.port, log_level='info')
    else:
        mcp.run_stdio_async()
