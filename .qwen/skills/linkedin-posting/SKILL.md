---
name: linkedin-posting
description: |
  LinkedIn automation for posting business updates to generate sales.
  Uses Playwright for browser automation. Creates draft posts for approval
  before publishing. Implements human-in-the-loop for all posting actions.
---

# LinkedIn Posting Skill

Automate LinkedIn posts for business lead generation.

## Prerequisites

1. **Install Playwright:**
   ```bash
   pip install playwright
   playwright install chromium
   ```

2. **LinkedIn Account:** Must have an active LinkedIn account

## ⚠️ Terms of Service Warning

**Important:** Automated posting to LinkedIn may violate LinkedIn's Terms of Service. Use at your own risk. Consider using the official LinkedIn API for production use.

## Quick Start

```bash
# Start LinkedIn MCP server
python scripts/linkedin_mcp_server.py --port 8810

# Or use the helper script
python scripts/start-server.py
```

## Tools Available

| Tool | Description | Requires Approval |
|------|-------------|-------------------|
| `create_post_draft` | Create a draft post | No |
| `post_to_linkedin` | Publish a post | **Yes** |
| `get_profile_stats` | Get profile analytics | No |
| `get_post_analytics` | Get post performance | No |

## Workflow: Create and Post

### Step 1: Create Draft

```bash
python scripts/mcp-client.py call -u http://localhost:8810 -t create_post_draft \
  -p '{"content": "Excited to announce our new AI Employee service..."}'
```

### Step 2: Create Approval Request

Claude creates: `/Pending_Approval/LINKEDIN_post_YYYY-MM-DD.md`

```markdown
---
type: approval_request
action: post_to_linkedin
draft_id: draft_123
content: Excited to announce...
scheduled_time: 2026-03-30T09:00:00Z
---

Ready to post. Move to /Approved to proceed.
```

### Step 3: Human Approves

Move file from `/Pending_Approval/` to `/Approved/`

### Step 4: Execute Post

```bash
python scripts/hitl_executor.py /path/to/vault
```

## Content Guidelines

### Good Post Topics

- Business milestones achieved
- Client success stories (with permission)
- Industry insights and tips
- Product updates
- Team achievements

### Post Template

```markdown
🎯 [Hook - grab attention]

[Body - value proposition or insight]

[Call to action - comment, DM, or visit link]

#Hashtag1 #Hashtag2 #Hashtag3
```

## Scheduling

Best times to post on LinkedIn:
- Tuesday-Thursday: 9-11 AM
- Wednesday: Best overall day
- Avoid: Weekends, holidays

## Analytics

Track these metrics:
- Impressions
- Engagement rate (likes, comments, shares)
- Click-through rate
- New connections

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Login failed | Session expired - re-authenticate |
| Post failed | Check character limit (3000 chars) |
| Rate limited | Wait 24 hours between posts |
| Captcha | Complete captcha manually in browser |

## Security Notes

- Never store LinkedIn password in code
- Use session cookies securely
- Review posts before publishing
- Monitor for unusual account activity
