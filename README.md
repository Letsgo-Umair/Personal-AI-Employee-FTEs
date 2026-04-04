# Personal AI Employee - Digital FTE

> **Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

**Reasoning Engine:** Qwen Code
**Knowledge Dashboard:** Obsidian
**Tier:** Silver (Functional Assistant)

Autonomous AI agents that manage personal and business affairs 24/7. Proactively handles emails, LinkedIn posts, and file processing with human-in-the-loop approval workflows.

---

## 🚀 Quick Start

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| **Qwen Code** | Active | Reasoning engine |
| **Obsidian** | v1.10.6+ | Knowledge dashboard |
| **Python** | 3.13+ | Watcher scripts |
| **Node.js** | v24+ LTS | MCP servers |

### Installation

```bash
pip install -r requirements.txt
playwright install chromium
```

---

## 📋 Gmail Watcher Workflow

### **Step 1: Authenticate Gmail (One-Time)**

```bash
python watchers/auth_gmail.py
```

This opens a browser → sign in → authorizes API → saves token.

---

### **Step 2: Start Gmail Services**

```bash
python scripts/start_gmail.py AI_Employee_Vault --interval 20
```

**Auto-starts 3 services:**
- ✅ Email MCP Server (port 8809)
- ✅ HITL Executor (checks `/Approved/` every 10s)
- ✅ Gmail Watcher (checks unread every 20s, shows detections live)

**Keep this terminal open.** You'll see:
```
  [Gmail] Found 3 unread emails in Gmail
  [Gmail] New email detected: Subject here
  [Gmail] Created action file: EMAIL_Subject_xxx.md
  [HITL]  Email sent: 19d5916b9cb784f3
```

---

### **Step 3: Process Detected Emails**

In a **new terminal**:

```bash
python scripts/orchestrator.py AI_Employee_Vault
cd AI_Employee_Vault
qwen -y "Process the items in /Plans/PROCESS_*.md"
```

**Qwen Code does:**
- ✅ Moves simple emails → `/Done/`
- ✅ Creates approval requests → `/Pending_Approval/` (for emails needing replies)

---

### **Step 4: Approve & Auto-Send Reply**

```bash
move "AI_Employee_Vault\Pending_Approval\APPROVAL_*.md" "AI_Employee_Vault\Approved\"
```

**Auto-executed (within 10s):**
1. ✅ HITL Executor detects approval
2. ✅ Sends reply via Gmail API
3. ✅ Marks original email as **read**
4. ✅ Moves file to `/Done/`

---

## 📋 LinkedIn Watcher Workflow

### **Step 1: Authenticate LinkedIn (One-Time)**

```bash
python watchers/auth_linkedin.py AI_Employee_Vault
```

**What happens:**
1. Chrome browser opens **visible**
2. You log in manually
3. Wait for feed to load
4. Close browser — session saved

---

### **Step 2: Start LinkedIn Services**

```bash
python scripts/start_linkedin.py AI_Employee_Vault --interval 10
```

**Auto-starts:**
- ✅ LinkedIn Auto-Poster Loop (monitors `/Approved/` every 10s)

---

### **Step 3: Generate Post**

In a **new terminal**:

```bash
python scripts/linkedin_poster.py AI_Employee_Vault
```

It asks for topic → generates post → creates approval in `/Pending_Approval/`.

---

### **Step 4: Approve & Auto-Post**

```bash
move "AI_Employee_Vault\Pending_Approval\LINKEDIN_*.md" "AI_Employee_Vault\Approved\"
```

**Auto-executed (within 10s):**
1. ✅ LinkedIn Poster detects approval
2. ✅ Opens Chrome browser (visible)
3. ✅ Types post → clicks "Post"
4. ✅ Moves file to `/Done/`

---

## 📁 Project Structure

```
Personal-AI-Employee-FTEs/
├── AI_Employee_Vault/          # Obsidian vault (AI's memory)
│   ├── Dashboard.md            # Real-time status
│   ├── Company_Handbook.md     # Rules of engagement
│   ├── Business_Goals.md       # Objectives and metrics
│   ├── Inbox/Drop/             # Drop files here
│   ├── Needs_Action/           # Items to process
│   ├── Plans/                  # Task breakdown plans
│   ├── Pending_Approval/       # Awaiting approval
│   ├── Approved/               # Ready for execution
│   ├── Rejected/               # Declined items
│   ├── Done/                   # Completed tasks
│   └── Logs/                   # Audit trail (JSONL)
├── watchers/
│   ├── base_watcher.py         # Base class for watchers
│   ├── filesystem_watcher.py   # File drop watcher
│   ├── gmail_watcher.py        # Gmail monitor (CATCH-ALL mode)
│   ├── linkedin_watcher.py     # LinkedIn monitor
│   ├── auth_gmail.py           # Gmail OAuth script
│   └── auth_linkedin.py        # LinkedIn session script
├── scripts/
│   ├── start_gmail.py          # Start all Gmail services
│   ├── start_linkedin.py       # Start all LinkedIn services
│   ├── orchestrator.py         # Workflow orchestrator
│   ├── task_executor.py        # File operations for Qwen
│   ├── email_mcp_server.py     # Email MCP server
│   ├── hitl_executor.py        # HITL approval workflow
│   ├── linkedin_poster.py      # LinkedIn auto-poster
│   ├── plan_creator.py         # Plan.md generator
│   └── verify_silver.py        # Verification script
├── credentials.json            # Gmail API credentials
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

---

## 🏗️ Architecture

### Complete Flow

```
┌─────────────────────────────────────────────────────────────┐
│              PERCEPTION LAYER (Watchers)                    │
│                                                             │
│  Gmail ───▶ gmail_watcher.py ───▶ /Needs_Action/EMAIL_*.md │
│  LinkedIn ─▶ linkedin_watcher.py ─▶ /Needs_Action/POST_*.md│
│  Files ───▶ filesystem_watcher.py ─▶ /Needs_Action/FILE_*.md│
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              REASONING LAYER (Qwen Code)                    │
│                                                             │
│  1. Read items in /Needs_Action/                           │
│  2. Create Plan.md in /Plans/                              │
│  3. For sensitive actions → /Pending_Approval/             │
│  4. Move simple items → /Done/                             │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              HUMAN-IN-THE-LOOP                              │
│                                                             │
│  Review /Pending_Approval/ files                           │
│  Move to /Approved/ to execute                             │
│  Move to /Rejected/ to decline                             │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              ACTION LAYER (Auto-Executors)                  │
│                                                             │
│  /Approved/ ──▶ hitl_executor.py ──▶ Send email via API    │
│  /Approved/ ──▶ linkedin_poster.py ──▶ Post to LinkedIn    │
│  Both mark original as read & move to /Done/               │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔧 Configuration

### Gmail Catch-All Mode

By default, the Gmail watcher processes **ALL** unread emails. To enable keyword filtering, edit `watchers/gmail_watcher.py`:

```python
CATCH_ALL_MODE = False  # Change to False to use keywords
KEYWORDS = ['urgent', 'asap', 'invoice', 'payment', 'important']
```

### Check Intervals

```bash
# Gmail: Every 20 seconds
python scripts/start_gmail.py AI_Employee_Vault --interval 20

# LinkedIn: Every 10 seconds
python scripts/start_linkedin.py AI_Employee_Vault --interval 10
```

---

## 🛠️ Troubleshooting

### Gmail Watcher Not Detecting Emails

```bash
# Clear processed IDs and restart
del "AI_Employee_Vault\.gmail_processed_ids"
python scripts/start_gmail.py AI_Employee_Vault --interval 20
```

### Email Reply Not Sent

- Check HITL Executor is running
- Verify approval file has `action:` or `action_type:` field
- Check `AI_Employee_Vault/Logs/YYYY-MM-DD.jsonl` for errors

### LinkedIn Post Not Posted

```bash
# Re-authenticate LinkedIn session
python watchers/auth_linkedin.py AI_Employee_Vault

# Restart LinkedIn services
python scripts/start_linkedin.py AI_Employee_Vault --interval 10
```

---

## 🔒 Security

- **credentials.json** contains Gmail API secrets — never commit to git
- **token.json** contains OAuth tokens — keep secure
- **.linkedin_session/** contains browser session — keep secure
- Review all actions in `/Logs/` regularly
- HITL required for all sensitive actions (sending emails, posting)

---

## 📈 Upgrade Path

### Silver → Gold Tier

1. **Odoo Accounting Integration** — Install Odoo Community, create MCP server
2. **Weekly CEO Briefings** — Schedule automatic briefing generation
3. **Ralph Wiggum Loop** — Implement persistence for multi-step tasks
4. **WhatsApp Watcher** — Monitor WhatsApp Web via Playwright

---

*Built for the Personal AI Employee Hackathon 0 — Building Autonomous FTEs in 2026*
*Powered by Qwen Code*
