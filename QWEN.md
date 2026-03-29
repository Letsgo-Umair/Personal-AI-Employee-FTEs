# Personal AI Employee FTEs - Project Context

## Project Overview

This repository contains a **hackathon blueprint and skill infrastructure** for building "Digital FTEs" (Full-Time Equivalent AI Employees). The project enables autonomous AI agents that manage personal and business affairs 24/7 using a local-first, agent-driven architecture.

### Core Concept

A **Digital FTE** is an AI agent built with Claude Code as the reasoning engine and Obsidian as the knowledge dashboard. It proactively handles:
- **Personal Affairs**: Gmail, WhatsApp, banking transactions
- **Business Operations**: Social media posting, invoicing, task management, accounting

### Key Value Proposition

| Metric | Human FTE | Digital FTE |
|--------|-----------|-------------|
| Availability | 40 hrs/week | 168 hrs/week (24/7) |
| Monthly Cost | $4,000-$8,000+ | $500-$2,000 |
| Annual Hours | ~2,000 | ~8,760 |
| Cost per Task | ~$5.00 | ~$0.50 |

## Architecture

### The "Brain-Body" Model

```
┌─────────────────────────────────────────────────────────────┐
│                    PERCEPTION LAYER                         │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │Gmail Watcher│  │WhatsApp     │  │File System          │  │
│  │(Python)     │  │Watcher      │  │Watcher (watchdog)   │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    REASONING LAYER                          │
│  ┌─────────────────────────────────────────────────────────┐│
│  │  Claude Code (with Ralph Wiggum persistence loop)       ││
│  │  - Reads /Needs_Action folder                           ││
│  │  - Creates Plan.md with task breakdown                  ││
│  │  - Writes approval requests for sensitive actions       ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                      ACTION LAYER                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐  │
│  │Email MCP    │  │Browser MCP  │  │Human-in-the-Loop    │  │
│  │Server       │  │(Playwright) │  │Approval Workflow    │  │
│  └─────────────┘  └─────────────┘  └─────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    MEMORY/GUI LAYER                         │
│  ┌─────────────────────────────────────────────────────────┐│
│  │  Obsidian Vault (Local Markdown)                        ││
│  │  /Inbox → /Needs_Action → /In_Progress → /Done          ││
│  │  Dashboard.md, Company_Handbook.md, Business_Goals.md   ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

### Core Components

1. **Watchers** (Python scripts): Monitor Gmail, WhatsApp, filesystems; create `.md` action files
2. **Claude Code**: Reasoning engine with Ralph Wiggum loop for multi-step persistence
3. **MCP Servers**: Model Context Protocol servers for external actions (browser, email, etc.)
4. **Obsidian Vault**: Local-first knowledge base and GUI dashboard

## Repository Structure

```
Personal-AI-Employee-FTEs/
├── Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md  # Main blueprint
├── skills-lock.json          # Skill dependency tracking
├── .gitattributes            # Git text normalization
├── QWEN.md                   # This file - project context
└── .qwen/
    └── skills/
        └── browsing-with-playwright/  # Browser automation skill
            ├── SKILL.md               # Skill documentation
            ├── scripts/
            │   ├── mcp-client.py      # Universal MCP client (HTTP + stdio)
            │   ├── start-server.sh    # Start Playwright MCP server
            │   ├── stop-server.sh     # Stop server gracefully
            │   └── verify.py          # Server health check
            └── references/
                └── playwright-tools.md  # Tool schema reference
```

## Building and Running

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| Claude Code | Active subscription | Reasoning engine |
| Obsidian | v1.10.6+ | Knowledge dashboard |
| Python | 3.13+ | Watcher scripts |
| Node.js | v24+ LTS | MCP servers |

### Playwright MCP Skill Setup

```bash
# Start the Playwright MCP server
bash .qwen/skills/browsing-with-playwright/scripts/start-server.sh

# Verify server is running
python .qwen/skills/browsing-with-playwright/scripts/verify.py

# Stop server (gracefully closes browser first)
bash .qwen/skills/browsing-with-playwright/scripts/stop-server.sh
```

### Using the MCP Client

```bash
# List available tools
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py list \
  --url http://localhost:8808

# Navigate to a URL
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 -t browser_navigate \
  -p '{"url": "https://example.com"}'

# Take a page snapshot (for element interaction)
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 -t browser_snapshot -p '{}'

# Click an element (use ref from snapshot)
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 -t browser_click \
  -p '{"element": "Submit button", "ref": "e42"}'

# Type into a field
python .qwen/skills/browsing-with-playwright/scripts/mcp-client.py call \
  -u http://localhost:8808 -t browser_type \
  -p '{"element": "Search input", "ref": "e15", "text": "hello", "submit": true}'
```

## Development Conventions

### File-Based Communication Pattern

Agents communicate via the Obsidian vault folder structure:

```
/Vault/
├── Inbox/              # Raw incoming items
├── Needs_Action/       # Items requiring processing
├── In_Progress/<agent>/ # Claimed by specific agent
├── Pending_Approval/   # Awaiting human approval
├── Approved/           # Ready for execution
├── Done/               # Completed tasks
└── Plans/              # Task breakdown plans
```

### Claim-by-Move Rule

- First agent to move an item from `/Needs_Action` to `/In_Progress/<agent>/` owns it
- Other agents must ignore claimed items
- Prevents duplicate work in multi-agent scenarios

### Human-in-the-Loop Pattern

For sensitive actions (payments, sending emails):

1. Claude creates approval request in `/Pending_Approval/`
2. User reviews and moves file to `/Approved` or `/Rejected`
3. Orchestrator executes action only for approved items

### Ralph Wiggum Persistence Loop

Prevents "lazy agent" problem by keeping Claude working until task completion:

```bash
/ralph-loop "Process all files in /Needs_Action, move to /Done when complete" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 10
```

**Completion Strategies:**
- **Promise-based**: Claude outputs `<promise>TASK_COMPLETE</promise>`
- **File movement**: Stop hook detects task file moved to `/Done`

## Key Templates

### Business Goals Template (`Business_Goals.md`)

```markdown
---
last_updated: 2026-01-07
review_frequency: weekly
---

## Q1 2026 Objectives

### Revenue Target
- Monthly goal: $10,000
- Current MTD: $4,500

### Key Metrics to Track
| Metric | Target | Alert Threshold |
|--------|--------|-----------------|
| Client response time | < 24 hours | > 48 hours |
| Invoice payment rate | > 90% | < 80% |
```

### CEO Briefing Output (`Briefings/YYYY-MM-DD_Monday_Briefing.md`)

```markdown
---
generated: 2026-01-06T07:00:00Z
period: 2025-12-30 to 2026-01-05
---

# Monday Morning CEO Briefing

## Executive Summary

## Revenue
- **This Week**: $2,450
- **MTD**: $4,500 (45% of $10,000 target)

## Bottlenecks
| Task | Expected | Actual | Delay |
|------|----------|--------|-------|
| Client B proposal | 2 days | 5 days | +3 days |

## Proactive Suggestions
### Cost Optimization
- **Notion**: No team activity in 45 days. Cost: $15/month.
```

## Available MCP Tools (Playwright)

The `browsing-with-playwright` skill provides 22 tools:

| Category | Tools |
|----------|-------|
| Navigation | `browser_navigate`, `browser_navigate_back`, `browser_tabs` |
| Inspection | `browser_snapshot`, `browser_take_screenshot` |
| Interaction | `browser_click`, `browser_type`, `browser_fill_form`, `browser_hover`, `browser_drag` |
| Forms | `browser_select_option`, `browser_file_upload`, `browser_press_key` |
| Wait/Control | `browser_wait_for`, `browser_evaluate`, `browser_run_code` |
| Debug | `browser_console_messages`, `browser_network_requests` |
| Lifecycle | `browser_close`, `browser_resize`, `browser_install` |

See `.qwen/skills/browsing-with-playwright/references/playwright-tools.md` for full schemas.

## Hackathon Tiers

| Tier | Time | Deliverables |
|------|------|--------------|
| **Bronze** | 8-12 hrs | Obsidian dashboard, 1 watcher, basic Claude integration |
| **Silver** | 20-30 hrs | 2+ watchers, MCP server, HITL workflow, scheduling |
| **Gold** | 40+ hrs | Full integration, Odoo accounting, Ralph Wiggum loop, audit logging |
| **Platinum** | 60+ hrs | Cloud deployment, work-zone specialization, A2A upgrade |

## References

- [Claude Code Ralph Wiggum Plugin](https://github.com/anthropics/claude-code/tree/main/.claude/plugins/ralph-wiggum)
- [Agent Skills Documentation](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [MCP Server Specification](https://modelcontextprotocol.io/)
