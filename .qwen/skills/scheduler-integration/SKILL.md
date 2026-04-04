---
name: scheduler-integration
description: |
  Scheduler integration for cron (Linux/Mac) and Task Scheduler (Windows).
  Automates running watchers, orchestrator, and daily briefings at scheduled
  times. Essential for 24/7 autonomous operation.
---

# Scheduler Integration

Automate AI Employee tasks using system schedulers.

## Supported Schedulers

| Platform | Scheduler | Use Case |
|----------|-----------|----------|
| Linux | cron | All scheduled tasks |
| macOS | cron / launchd | All scheduled tasks |
| Windows | Task Scheduler | All scheduled tasks |

## Quick Start

### Linux/Mac (cron)

```bash
# Edit crontab
crontab -e

# Add entries (see templates/crontab.example)
```

### Windows (Task Scheduler)

```powershell
# Import task from template
schtasks /Create /XML "templates\daily_briefing.xml" /tn "AI Employee Daily Briefing"

# Or use the setup script
python scripts/setup_windows_tasks.py
```

## Scheduled Tasks

### 1. Hourly Orchestrator

Runs every hour to process pending items.

**cron:**
```cron
0 * * * * cd /path/to/project && python scripts/orchestrator.py /path/to/vault >> logs/orchestrator.log 2>&1
```

**Windows:**
See `templates/orchestrator_hourly.xml`

### 2. Daily Briefing

Generates CEO briefing every morning at 7 AM.

**cron:**
```cron
0 7 * * * cd /path/to/project && claude "Generate daily briefing" >> logs/briefing.log 2>&1
```

**Windows:**
See `templates/daily_briefing.xml`

### 3. Watcher Health Check

Checks if watchers are running every 5 minutes.

**cron:**
```cron
*/5 * * * * cd /path/to/project && python scripts/watcher_health_check.py >> logs/health.log 2>&1
```

## Templates Included

| Template | Platform | Description |
|----------|----------|-------------|
| `crontab.example` | Linux/Mac | Full cron configuration |
| `orchestrator_hourly.xml` | Windows | Hourly orchestrator task |
| `daily_briefing.xml` | Windows | Morning briefing task |
| `watcher_health.xml` | Windows | Watcher health check |

## Setup Scripts

### Linux/Mac

```bash
# Install cron jobs
python scripts/install_cron.py

# Verify installation
crontab -l
```

### Windows

```powershell
# Install scheduled tasks
python scripts/setup_windows_tasks.py

# Verify installation
schtasks /Query /tn "AI Employee"
```

## Task Definitions

### Orchestrator Hourly

- **When:** Every hour at minute 0
- **Action:** Run `orchestrator.py`
- **Purpose:** Process accumulated items in Needs_Action

### Daily Briefing

- **When:** 7:00 AM daily
- **Action:** Run Claude Code to generate briefing
- **Purpose:** Create Monday Morning CEO Briefing

### Watcher Health Check

- **When:** Every 5 minutes
- **Action:** Check if watcher processes are running
- **Purpose:** Auto-restart crashed watchers

### Weekly Audit

- **When:** Sunday 10:00 PM
- **Action:** Run weekly business audit
- **Purpose:** Generate weekly revenue and metrics report

## Logs

Scheduled tasks log to:
- `logs/orchestrator.log` - Orchestrator runs
- `logs/briefing.log` - Briefing generation
- `logs/health.log` - Health checks

## Troubleshooting

### cron not running

```bash
# Check cron service
sudo systemctl status cron

# Start if needed
sudo systemctl start cron
```

### Windows Task not triggering

1. Open Task Scheduler
2. Find "AI Employee" tasks
3. Check "Last Run Result"
4. Ensure "Run whether user is logged on or not"

### Permission issues

**Linux/Mac:**
```bash
# Make scripts executable
chmod +x scripts/*.py
```

**Windows:**
Run PowerShell as Administrator when creating tasks.

## Best Practices

1. **Log everything:** Redirect stdout/stderr to log files
2. **Set PATH:** Include full paths in cron commands
3. **Test manually:** Run commands before scheduling
4. **Monitor logs:** Check logs daily for errors
5. **Rotate logs:** Use logrotate to prevent disk fill

## Example: Full crontab

```cron
# AI Employee Scheduling
# Edit with: crontab -e

SHELL=/bin/bash
PATH=/usr/local/bin:/usr/bin:/bin
MAILTO=you@example.com

# Hourly orchestrator
0 * * * * cd /home/user/AI-Employee && python scripts/orchestrator.py /home/user/AI-Employee/AI_Employee_Vault >> logs/orchestrator.log 2>&1

# Daily briefing at 7 AM
0 7 * * * cd /home/user/AI-Employee && claude "Generate daily briefing" >> logs/briefing.log 2>&1

# Watcher health check every 5 minutes
*/5 * * * * cd /home/user/AI-Employee && python scripts/watcher_health_check.py >> logs/health.log 2>&1

# Weekly audit Sunday 10 PM
0 22 * * 0 cd /home/user/AI-Employee && python scripts/weekly_audit.py >> logs/audit.log 2>&1
```
