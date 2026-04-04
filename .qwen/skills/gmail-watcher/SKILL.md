---
name: gmail-watcher
description: |
  Gmail watcher that monitors for new important emails. Creates action files
  in the Obsidian vault's /Needs_Action folder for Claude Code to process.
  Use when you need 24/7 monitoring of Gmail inbox.
---

# Gmail Watcher

Monitors Gmail for new important messages and creates action files for processing.

## Prerequisites

1. **Complete Email MCP authentication first** (creates `token.json`)
2. **Install dependencies:**
   ```bash
   pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
   ```

## Quick Start

```bash
# Run the Gmail watcher
python scripts/gmail_watcher.py /path/to/vault

# Or with custom interval (check every 30 seconds)
python scripts/gmail_watcher.py /path/to/vault --interval 30
```

## How It Works

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│   Gmail     │ ──▶ │ Gmail Watcher│ ──▶ │ Needs_Action/   │
│   API       │     │  (polling)   │     │ EMAIL_*.md      │
└─────────────┘     └──────────────┘     └─────────────────┘
```

1. Polls Gmail API every N seconds
2. Finds unread, important messages
3. Creates `.md` action file in `/Needs_Action/`
4. Marks message as processed (won't duplicate)

## Configuration

### Filter Keywords

By default, watches for these keywords in subject/body:
- `urgent`
- `asap`
- `invoice`
- `payment`
- `important`

Edit `gmail_watcher.py` to customize:

```python
KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'important', 'help']
```

### Check Interval

Default: 120 seconds (2 minutes)

```bash
python scripts/gmail_watcher.py /path/to/vault --interval 60
```

## Output Format

Created action files look like:

```markdown
---
type: email
from: client@example.com
subject: Urgent: Invoice Payment
received: 2026-03-29T16:30:00
priority: high
status: pending
gmail_id: 18f4a2b3c4d5e6f7
---

# Email Content

**From:** client@example.com
**Subject:** Urgent: Invoice Payment
**Received:** 2026-03-29 16:30:00

Please find the invoice attached...

---

## Suggested Actions

- [ ] Reply to sender
- [ ] Forward to accounting
- [ ] Archive after processing

---

*Created by GmailWatcher*
```

## Running in Background

### Windows (PowerShell)

```powershell
# Start as background job
Start-Job -ScriptBlock {
    Set-Location "C:\path\to\gmail-watcher"
    python scripts/gmail_watcher.py "C:\path\to\vault"
} -Name "GmailWatcher"

# Stop job
Stop-Job -Name "GmailWatcher"
Remove-Job -Name "GmailWatcher"
```

### Linux/Mac (systemd)

Create `/etc/systemd/system/gmail-watcher.service`:

```ini
[Unit]
Description=Gmail Watcher for AI Employee
After=network.target

[Service]
Type=simple
User=youruser
WorkingDirectory=/path/to/gmail-watcher
ExecStart=/usr/bin/python3 scripts/gmail_watcher.py /path/to/vault
Restart=always

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable gmail-watcher
sudo systemctl start gmail-watcher
sudo systemctl status gmail-watcher
```

## Integration with Orchestrator

The Gmail Watcher creates files in `/Needs_Action/`. Run the orchestrator to process:

```bash
python scripts/orchestrator.py /path/to/vault
```

Then process with Claude Code:

```bash
cd /path/to/vault
claude "Process new emails in /Needs_Action/"
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| No files created | Check Gmail API quota, verify token.json exists |
| Duplicate files | Delete processed_ids cache in script |
| Authentication error | Re-run email-mcp auth_gmail.py |
| Rate limit exceeded | Increase check interval to 300+ seconds |

## Security Notes

- Never commit `token.json` or `credentials.json` to git
- Store credentials securely
- Use app-specific passwords if 2FA enabled
- Rotate credentials monthly
