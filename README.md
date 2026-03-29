# AI Employee Bronze Tier - Personal AI FTE

> **Tagline:** Your life and business on autopilot. Local-first, agent-driven, human-in-the-loop.

This is a **Bronze Tier** implementation of the Personal AI Employee hackathon. It provides the foundational layer for an autonomous AI agent that manages personal and business affairs using Claude Code and Obsidian.

## 🎯 Bronze Tier Deliverables

- ✅ Obsidian vault with `Dashboard.md` and `Company_Handbook.md`
- ✅ One working Watcher script (File System monitoring)
- ✅ Claude Code integration for reading/writing to the vault
- ✅ Basic folder structure: `/Inbox`, `/Needs_Action`, `/Done`
- ✅ Orchestrator for workflow management

## 📁 Project Structure

```
Personal-AI-Employee-FTEs/
├── AI_Employee_Vault/          # Obsidian vault (your AI's memory)
│   ├── Dashboard.md            # Real-time status dashboard
│   ├── Company_Handbook.md     # Rules of engagement
│   ├── Business_Goals.md       # Objectives and metrics
│   ├── Inbox/                  # Raw incoming items
│   ├── Needs_Action/           # Items requiring processing
│   ├── Plans/                  # Task breakdown plans
│   ├── Pending_Approval/       # Awaiting human approval
│   ├── Approved/               # Ready for execution
│   ├── Rejected/               # Declined items
│   ├── Done/                   # Completed tasks
│   ├── Logs/                   # Activity audit trail
│   ├── Briefings/              # CEO briefings
│   └── Accounting/             # Financial records
├── watchers/
│   ├── base_watcher.py         # Abstract base class for watchers
│   └── filesystem_watcher.py   # File drop folder watcher
├── scripts/
│   └── orchestrator.py         # Workflow orchestrator
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🚀 Quick Start

### Prerequisites

| Component | Version | Purpose |
|-----------|---------|---------|
| [Claude Code](https://claude.com/product/claude-code) | Active subscription | Reasoning engine |
| [Obsidian](https://obsidian.md/download) | v1.10.6+ | Knowledge dashboard |
| [Python](https://www.python.org/downloads/) | 3.13+ | Watcher scripts |

### Installation

1. **Clone or download this repository**

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Open the vault in Obsidian:**
   - Launch Obsidian
   - Click "Open folder as vault"
   - Select the `AI_Employee_Vault` folder

4. **Verify Claude Code installation:**
   ```bash
   claude --version
   ```

### Running the Bronze Tier

#### Step 1: Start the File System Watcher

The watcher monitors a "drop folder" for new files:

```bash
# From the project root directory
cd watchers
python filesystem_watcher.py ../AI_Employee_Vault
```

Or run in the background:

```bash
# Windows (PowerShell)
Start-Process python -ArgumentList "filesystem_watcher.py ../AI_Employee_Vault" -WindowStyle Hidden

# macOS/Linux
python filesystem_watcher.py ../AI_Employee_Vault &
```

#### Step 2: Drop a File for Processing

Create a test file in the drop folder:

```bash
# Create a test file
echo "Please review this document and categorize it" > "AI_Employee_Vault/Inbox/Drop/test_document.txt"
```

The watcher will automatically:
1. Detect the new file
2. Copy it to `/Needs_Action/`
3. Create a metadata `.md` file

#### Step 3: Run the Orchestrator

```bash
cd scripts
python orchestrator.py ../AI_Employee_Vault
```

This will:
1. Check `/Needs_Action` for pending items
2. Create a processing request in `/Plans/`
3. Update the Dashboard

#### Step 4: Process with Claude Code

```bash
cd ../AI_Employee_Vault
claude "Process the items in /Plans/ - read the processing request and handle all files in /Needs_Action according to the Company_Handbook rules"
```

## 📖 How It Works

### The Watcher Pattern

```
┌─────────────┐     ┌──────────────┐     ┌─────────────────┐
│ Drop Folder │ ──▶ │ File Watcher │ ──▶ │ Needs_Action/   │
│ (Inbox)     │     │ (background) │     │ + metadata .md  │
└─────────────┘     └──────────────┘     └─────────────────┘
```

### The Workflow

```
Inbox/Drop
    │
    ▼
Needs_Action  ──▶  Claude Code processes  ──▶  Plans/
    │                                              │
    │                                              ▼
    │                                    Pending_Approval
    │                                              │
    │                                              ▼
    │                                      Approved (human moves)
    │                                              │
    └──────────────────────────────────────────────┘
                                                   ▼
                                                Done/
```

### File States

| Folder | Purpose |
|--------|---------|
| `/Inbox/Drop/` | Drop files here for processing |
| `/Needs_Action/` | Files awaiting Claude's analysis |
| `/Plans/` | Task breakdown and processing requests |
| `/Pending_Approval/` | Actions requiring human approval |
| `/Approved/` | Manually moved here to authorize action |
| `/Rejected/` | Declined actions |
| `/Done/` | Completed items (archive) |

## 🔧 Configuration

### Customize the Company Handbook

Edit `AI_Employee_Vault/Company_Handbook.md` to define:
- Communication rules (email, WhatsApp tone)
- Financial thresholds (auto-approve amounts)
- Priority keywords
- Red flags for escalation

### Set Business Goals

Edit `AI_Employee_Vault/Business_Goals.md` to define:
- Revenue targets
- Key metrics to track
- Active projects
- Subscription audit rules

## 🧪 Testing

### Test the File System Watcher

1. Start the watcher:
   ```bash
   cd watchers
   python filesystem_watcher.py ../AI_Employee_Vault
   ```

2. Drop a test file:
   ```bash
   echo "Test content" > "../AI_Employee_Vault/Inbox/Drop/test_$(date +%s).txt"
   ```

3. Verify the file appears in `../AI_Employee_Vault/Needs_Action/` with a `.md` metadata file

### Test the Orchestrator

1. Ensure there are files in `/Needs_Action/`

2. Run:
   ```bash
   cd scripts
   python orchestrator.py ../AI_Employee_Vault
   ```

3. Check `/Plans/` for a new processing request file

4. Verify `Dashboard.md` shows updated counts

## 📝 Usage Examples

### Example 1: Process a Document

1. Drop a document: `cp report.pdf AI_Employee_Vault/Inbox/Drop/`

2. Watcher creates action file

3. Run orchestrator: `python scripts/orchestrator.py`

4. Process with Claude:
   ```bash
   cd AI_Employee_Vault
   claude "Review the new document in Needs_Action and summarize it"
   ```

### Example 2: Daily Check-in

```bash
cd AI_Employee_Vault
claude "Review the Dashboard and Company_Handbook. What actions are pending? What should I prioritize today?"
```

## 🛠️ Troubleshooting

### Watcher not detecting files

- Ensure the watcher is running: `ps aux | grep filesystem_watcher`
- Check the drop folder path is correct
- Verify file permissions

### Claude Code not found

```bash
# Install Claude Code globally
npm install -g @anthropic/claude-code

# Or use the full path
/usr/local/bin/claude
```

### Orchestrator errors

- Check vault path is absolute
- Verify all folders exist (run orchestrator once to create them)
- Check Python version: `python --version` (need 3.13+)

## 📈 Next Steps (Silver Tier)

To upgrade to Silver Tier:

1. Add Gmail Watcher (requires Google API credentials)
2. Add WhatsApp Watcher (requires Playwright)
3. Implement MCP server for email sending
4. Add cron-based scheduling
5. Create human-in-the-loop approval workflow

## 🔒 Security Notes

- **Never commit credentials** to the vault
- Use environment variables for API keys
- Review all actions in `/Logs/` regularly
- Keep the vault backed up (use Git or cloud sync)

## 📚 References

- [Hackathon Blueprint](./Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Claude Code Documentation](https://docs.anthropic.com/claude-code/)
- [Obsidian Help](https://help.obsidian.md/)
- [Model Context Protocol](https://modelcontextprotocol.io/)

## 🤝 Contributing

This is a hackathon project. Feel free to:
- Fork and enhance
- Add new watcher types
- Improve the orchestrator
- Share your Silver/Gold tier implementations

---

*Built for the Personal AI Employee Hackathon 0 - Building Autonomous FTEs in 2026*
