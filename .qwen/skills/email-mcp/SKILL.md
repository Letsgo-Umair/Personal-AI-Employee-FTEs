---
name: email-mcp
description: |
  Email automation using Gmail API. Send, draft, search, and manage emails.
  Use when tasks require email communication, sending invoices, replying to clients,
  or managing Gmail inbox. Implements human-in-the-loop for sending emails.
---

# Email MCP (Gmail Integration)

Send, draft, and manage emails via Gmail API with human-in-the-loop approval.

## Prerequisites

### 1. Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Gmail API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download `credentials.json`

### 2. Install Dependencies

```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

### 3. Authenticate (First Time)

```bash
python scripts/auth_gmail.py
```

This creates `token.json` for future authentication.

## Server Lifecycle

### Start Server

```bash
# Start the Email MCP server
python scripts/start-server.py

# Or run directly
python scripts/email_mcp_server.py --port 8809
```

### Stop Server

```bash
# Using helper script
python scripts/stop-server.py

# Or kill by port
taskkill /F /FI "WINDOWTITLE eq Email MCP*"
```

## Quick Reference

### Send Email (with approval)

```bash
# 1. Create draft first
python scripts/mcp-client.py call -u http://localhost:8809 -t draft_email \
  -p '{"to": "client@example.com", "subject": "Invoice #123", "body": "Please find attached..."}'

# 2. After approval, send
python scripts/mcp-client.py call -u http://localhost:8809 -t send_draft \
  -p '{"draft_id": "draft_123"}'
```

### Search Emails

```bash
python scripts/mcp-client.py call -u http://localhost:8809 -t search_emails \
  -p '{"query": "is:unread from:important"}'
```

### Mark as Read

```bash
python scripts/mcp-client.py call -u http://localhost:8809 -t mark_as_read \
  -p '{"message_id": "msg_123"}'
```

## Tool Reference

| Tool | Description | Requires Approval |
|------|-------------|-------------------|
| `send_email` | Send email directly | Yes |
| `draft_email` | Create draft email | No |
| `send_draft` | Send a draft | Yes |
| `search_emails` | Search Gmail | No |
| `mark_as_read` | Mark message as read | No |
| `list_labels` | List Gmail labels | No |
| `add_label` | Add label to message | No |

See [references/email-tools.md](references/email-tools.md) for complete schemas.

## Human-in-the-Loop Pattern

For sending emails, always use the draft-then-approve pattern:

1. **Create Draft**: `draft_email` → returns `draft_id`
2. **Create Approval File**: Write to `/Pending_Approval/EMAIL_{description}.md`
3. **Wait for Approval**: User moves file to `/Approved/`
4. **Send**: `send_draft` with the `draft_id`

Example approval file:

```markdown
---
type: approval_request
action: send_email
draft_id: draft_123
to: client@example.com
subject: Invoice #123
created: 2026-03-29T16:00:00Z
---

Ready to send. Move to /Approved to proceed.
```

## Workflow: Send Invoice Email

1. Create draft with invoice details
2. Create approval request in `/Pending_Approval/`
3. User reviews and moves to `/Approved/`
4. Send the draft
5. Log action to `/Logs/`

## Workflow: Process Unread Emails

1. Search unread important emails
2. For each email, create action file in `/Needs_Action/`
3. Claude processes and creates responses
4. Draft responses for approval
5. Send after approval

## Verification

```bash
python scripts/verify.py
```

Expected: `✓ Email MCP server running on port 8809`

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Authentication failed | Re-run `python scripts/auth_gmail.py` |
| Token expired | Delete `token.json` and re-authenticate |
| API quota exceeded | Wait 24 hours or request quota increase |
| Server not responding | Check port 8809 is not in use |

## Security Notes

- Never commit `credentials.json` or `token.json` to git
- Store credentials in environment variables for production
- Review all emails before sending (use HITL pattern)
- Rotate credentials monthly
