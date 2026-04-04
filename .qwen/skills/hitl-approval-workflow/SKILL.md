---
name: hitl-approval-workflow
description: |
  Human-in-the-Loop approval workflow for sensitive actions. Monitors
  /Pending_Approval, /Approved, and /Rejected folders. Executes MCP actions
  only for approved items. Essential for safe autonomous operation.
---

# HITL Approval Workflow

Human-in-the-Loop system for approving sensitive actions before execution.

## Overview

```
┌─────────────────┐     ┌──────────────┐     ┌─────────────────┐
│ Claude creates  │ ──▶ │   Human     │ ──▶ │ Orchestrator    │
│ approval request│     │  reviews    │     │ executes action │
└─────────────────┘     └──────────────┘     └─────────────────┘
        │                       │                     │
        ▼                       ▼                     ▼
/Pending_Approval/      Move to /Approved/    Call MCP tool
                        or /Rejected/
```

## When to Use HITL

Always use HITL for:
- **Sending emails** to new contacts
- **Payments** of any amount
- **Social media posts** (before publishing)
- **File deletions** outside vault
- **API calls** that modify external data

## Creating Approval Requests

Claude Code creates approval request files:

```markdown
---
type: approval_request
action: send_email
draft_id: draft_abc123
to: client@example.com
subject: Invoice #123
amount: 1500.00
created: 2026-03-29T16:30:00Z
expires: 2026-03-30T16:30:00Z
status: pending
---

# Approval Request: Send Email

## Action Details

**Action:** Send Email  
**To:** client@example.com  
**Subject:** Invoice #123  
**Amount:** $1,500.00

## Context

This email contains the invoice for January 2026 services.

## To Approve

Move this file to `/Approved/` folder.

## To Reject

Move this file to `/Rejected/` folder.

---

*Created by AI Employee - Awaiting your decision*
```

## Human Workflow

### To Approve:
1. Review the approval request file
2. Move file from `/Pending_Approval/` to `/Approved/`
3. Orchestrator will execute the action

### To Reject:
1. Review the approval request file  
2. Move file from `/Pending_Approval/` to `/Rejected/`
3. Optionally add rejection reason in file

## Running the Workflow Executor

```bash
# Start the HITL workflow executor
python scripts/hitl_executor.py /path/to/vault

# Or run once to check for approved items
python scripts/hitl_executor.py /path/to/vault --once
```

## Executor Behavior

The executor:
1. Watches `/Approved/` folder
2. Parses approval request files
3. Calls appropriate MCP tool
4. Logs result to `/Logs/`
5. Moves file to `/Done/`

## Integration with MCP Servers

The executor supports these MCP actions:

| Action | MCP Tool | Risk Level |
|--------|----------|------------|
| `send_email` | email-mcp | Medium |
| `send_draft` | email-mcp | Medium |
| `post_linkedin` | linkedin-mcp | High |
| `make_payment` | payment-mcp | High |
| `delete_file` | filesystem | High |

## Example Flow

### Step 1: Claude Creates Approval

```bash
# Claude creates: /Pending_Approval/EMAIL_invoice_client_a.md
```

### Step 2: Human Reviews

```bash
# You read the file and decide it's correct
# Move to Approved:
mv AI_Employee_Vault/Pending_Approval/EMAIL_invoice_client_a.md \
   AI_Employee_Vault/Approved/
```

### Step 3: Executor Runs

```bash
# Executor detects approved file
python scripts/hitl_executor.py AI_Employee_Vault

# Output:
# ✓ Executed: send_email to client@example.com
# ✓ Logged to: Logs/2026-03-29.jsonl
# ✓ Moved to: Done/EMAIL_invoice_client_a.md
```

## Configuration

### Auto-Approve Rules

For low-risk actions, configure auto-approval in `Company_Handbook.md`:

```markdown
## Auto-Approve Rules

- Emails to contacts in `trusted_contacts.txt`
- Payments under $50 to recurring payees
- Social media posts scheduled (not immediate)
```

### Timeout Handling

Approval requests expire after 24 hours by default. Edit the file to change:

```markdown
expires: 2026-03-30T16:30:00Z
```

## Logging

All actions are logged to `/Logs/YYYY-MM-DD.jsonl`:

```json
{
  "timestamp": "2026-03-29T16:35:00Z",
  "action_type": "send_email",
  "actor": "hitl_executor",
  "target": "client@example.com",
  "approval_file": "EMAIL_invoice_client_a.md",
  "approved_by": "human",
  "result": "success",
  "message_id": "msg_123abc"
}
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Executor not detecting files | Check folder path, ensure file has .md extension |
| MCP action fails | Check MCP server is running, verify credentials |
| File not moving to Done | Check file permissions, close file in editor |
| Duplicate execution | Ensure file moves atomically (not copy+delete) |

## Security Notes

- Never auto-approve payments to new recipients
- Always review email content before sending
- Keep audit logs for at least 90 days
- Review rejected items weekly for patterns
