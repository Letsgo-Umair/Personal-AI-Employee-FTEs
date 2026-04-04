---
name: plan-creator
description: |
  Plan creator skill for Claude Code reasoning loop. Automatically generates
  Plan.md files with task breakdowns, checkboxes, and progress tracking.
  Essential for multi-step task management and Ralph Wiggum persistence.
---

# Plan Creator Skill

Automated task breakdown and planning for Claude Code.

## Overview

When Claude receives a complex task, this skill helps create structured plans:

```
┌─────────────────┐     ┌──────────────┐     ┌─────────────────┐
│ Task Request    │ ──▶ │ Plan Creator │ ──▶ │ Plan.md with    │
│ (Needs_Action)  │     │ (Claude)     │     │ checkboxes      │
└─────────────────┘     └──────────────┘     └─────────────────┘
```

## Plan.md Template Structure

```markdown
---
created: 2026-03-29T16:00:00Z
type: task_plan
status: in_progress
priority: high
estimated_steps: 5
completed_steps: 0
---

# Plan: [Task Name]

## Objective

Clear description of what needs to be accomplished.

## Context

- **Source:** [Where did this task come from?]
- **Deadline:** [If applicable]
- **Related Files:** [Links to relevant files]

## Steps

- [ ] Step 1: First action
- [ ] Step 2: Second action
- [ ] Step 3: Third action
- [ ] Step 4: Fourth action
- [ ] Step 5: Final action

## Resources Needed

- [ ] Access to [system/tool]
- [ ] Information from [source]
- [ ] Approval from [person]

## Potential Blockers

1. [Blocker 1] - Mitigation: [solution]
2. [Blocker 2] - Mitigation: [solution]

## Completion Criteria

Task is complete when:
- [ ] Criterion 1 met
- [ ] Criterion 2 met
- [ ] Criterion 3 met

---

## Progress Log

| Timestamp | Step Completed | Notes |
|-----------|----------------|-------|
| | | |

*Created by Plan Creator - AI Employee v0.2 (Silver Tier)*
```

## Usage with Claude Code

### Trigger Plan Creation

```bash
cd AI_Employee_Vault
claude "Create a plan for processing the email in Needs_Action/EMAIL_*.md"
```

### Claude's Process

1. Read the task file in `/Needs_Action/`
2. Check `Company_Handbook.md` for rules
3. Check `Business_Goals.md` for priorities
4. Create `Plan.md` in `/Plans/` folder
5. Begin executing steps

## Ralph Wiggum Integration

For multi-step tasks, use Ralph Wiggum loop:

```bash
/ralph-loop "Execute Plan.md in /Plans/PLAN_*.md" \
  --completion-promise "TASK_COMPLETE" \
  --max-iterations 20
```

## Plan Templates

### Email Response Plan

```markdown
# Plan: Respond to Client Email

## Objective
Draft and send a professional response to the client inquiry.

## Steps
- [ ] Read full email content
- [ ] Identify client's request
- [ ] Check Company_Handbook for response guidelines
- [ ] Draft response email
- [ ] Create approval request in /Pending_Approval/
- [ ] Wait for approval
- [ ] Send email via email-mcp
- [ ] Log action and move to /Done/
```

### Invoice Generation Plan

```markdown
# Plan: Generate and Send Invoice

## Objective
Create invoice for services and send to client.

## Steps
- [ ] Identify client details from request
- [ ] Determine service amount from rates
- [ ] Generate invoice PDF
- [ ] Save to /Invoices/
- [ ] Create email draft with invoice
- [ ] Create approval request
- [ ] Send after approval
- [ ] Log in /Accounting/
```

### Social Media Post Plan

```markdown
# Plan: Create LinkedIn Post

## Objective
Create and schedule a business update post.

## Steps
- [ ] Identify topic from Business_Goals
- [ ] Draft post content (max 3000 chars)
- [ ] Add relevant hashtags
- [ ] Create post draft via linkedin-mcp
- [ ] Create approval request
- [ ] Schedule or publish after approval
- [ ] Track analytics
```

## Progress Tracking

Update plans as work progresses:

```markdown
## Progress Log

| Timestamp | Step Completed | Notes |
|-----------|----------------|-------|
| 16:05 | Read full email content | Client requesting invoice |
| 16:10 | Identified request | Invoice for January services |
| 16:15 | Drafted response | Used template from Handbook |
```

## Integration with Orchestrator

The orchestrator tracks plan progress:

```python
# In orchestrator.py
def get_plan_status(plan_file: Path) -> dict:
    content = plan_file.read_text()
    
    # Count checkboxes
    total = content.count('- [ ]') + content.count('- [x]')
    completed = content.count('- [x]')
    
    return {
        'total_steps': total,
        'completed_steps': completed,
        'progress_percent': (completed / total * 100) if total > 0 else 0
    }
```

## Best Practices

1. **One Plan per Task:** Keep plans focused and atomic
2. **Clear Completion Criteria:** Define "done" explicitly
3. **Track Progress:** Update checkboxes as you go
4. **Log as You Go:** Fill in progress log immediately
5. **Archive Completed:** Move to `/Done/` when finished

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Plan too vague | Break down into smaller, specific steps |
| Missing resources | Add to "Resources Needed" section |
| Blocked | Document in "Potential Blockers" |
| Scope creep | Create new plan for additional work |
