---
name: whatsapp-watcher
description: |
  WhatsApp Web watcher that monitors for messages containing urgent keywords.
  Uses Playwright for browser automation. Creates action files in the Obsidian
  vault's /Needs_Action folder for Claude Code to process.
---

# WhatsApp Watcher

Monitors WhatsApp Web for urgent messages and creates action files for processing.

## Prerequisites

1. **Install Playwright:**
   ```bash
   pip install playwright
   playwright install chromium
   ```

2. **WhatsApp Web Account:** Must have WhatsApp Web enabled on your phone

## Quick Start

```bash
# Run the WhatsApp watcher
python scripts/whatsapp_watcher.py /path/to/vault

# Or with custom session path
python scripts/whatsapp_watcher.py /path/to/vault --session /path/to/session
```

## How It Works

```
┌─────────────┐     ┌────────────────┐     ┌─────────────────┐
│ WhatsApp    │ ──▶ │ WhatsApp Watcher│ ──▶ │ Needs_Action/   │
│ Web         │     │ (Playwright)   │     │ WHATSAPP_*.md   │
└─────────────┘     └────────────────┘     └─────────────────┘
```

1. Opens WhatsApp Web in headless browser
2. Maintains session (scan QR code once)
3. Monitors for unread messages with keywords
4. Creates `.md` action file in `/Needs_Action/`

## Configuration

### Filter Keywords

By default, watches for these keywords:
- `urgent`
- `asap`
- `invoice`
- `payment`
- `help`

Edit `whatsapp_watcher.py` to customize:

```python
KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'help', 'call me']
```

### Check Interval

Default: 30 seconds (more frequent than email)

```bash
python scripts/whatsapp_watcher.py /path/to/vault --interval 60
```

## First Time Setup

1. **Run the watcher:**
   ```bash
   python scripts/whatsapp_watcher.py /path/to/vault
   ```

2. **Scan QR Code:** A browser window will open. Scan the QR code with your phone.

3. **Session Saved:** Future runs will use the saved session.

## Output Format

Created action files look like:

```markdown
---
type: whatsapp
from: +1234567890 (Contact Name)
subject: Urgent: Need invoice
received: 2026-03-29T16:30:00
priority: high
status: pending
chat_id: abc123
---

# WhatsApp Message for Processing

**From:** +1234567890 (Contact Name)

**Received:** 2026-03-29 16:30:00

**Message:**
Hey, urgent! Can you send me the invoice for last month?

---

## Suggested Actions

- [ ] Reply on WhatsApp
- [ ] Send invoice via email
- [ ] Mark as done

---

*Created by WhatsAppWatcher*
```

## Running in Background

### Windows (PowerShell)

```powershell
# Start as background job
Start-Job -ScriptBlock {
    Set-Location "C:\path\to\whatsapp-watcher"
    python scripts/whatsapp_watcher.py "C:\path\to\vault"
} -Name "WhatsAppWatcher"
```

### Linux/Mac

```bash
# Use nohup
nohup python scripts/whatsapp_watcher.py /path/to/vault &

# Or use screen
screen -S whatsapp
python scripts/whatsapp_watcher.py /path/to/vault
# Ctrl+A, D to detach
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| QR code every time | Session not saving - check session path permissions |
| No messages detected | Check WhatsApp Web is connected |
| Browser crashes | Increase interval, update Playwright |
| Rate limited | WhatsApp may block - increase interval to 60+ seconds |

## Security Notes

- Session files contain authentication tokens - keep secure
- Never commit session files to git
- Log out of WhatsApp Web when not in use
- Be aware of WhatsApp's terms of service

## Terms of Service Warning

⚠️ **Important:** Automated access to WhatsApp may violate WhatsApp's Terms of Service. Use at your own risk. Consider using the official WhatsApp Business API for production use.
