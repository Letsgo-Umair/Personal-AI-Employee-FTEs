---
created: {{timestamp}}
type: task_plan
status: pending
priority: {{priority}}
estimated_steps: {{steps}}
completed_steps: 0
---

# Plan: {{task_name}}

## Objective

{{Clear description of what needs to be accomplished}}

## Context

- **Source:** {{Where did this task come from?}}
- **Deadline:** {{If applicable}}
- **Related Files:** {{Links to relevant files}}

## Steps

{% for step in steps %}
- [ ] {{step}}
{% endfor %}

## Resources Needed

- [ ] Access to {{system/tool}}
- [ ] Information from {{source}}
- [ ] Approval from {{person}}

## Potential Blockers

1. {{Blocker 1}} - Mitigation: {{solution}}
2. {{Blocker 2}} - Mitigation: {{solution}}

## Completion Criteria

Task is complete when:
- [ ] {{criterion_1}}
- [ ] {{criterion_2}}
- [ ] {{criterion_3}}

---

## Progress Log

| Timestamp | Step Completed | Notes |
|-----------|----------------|-------|
| | | |

*Created by Plan Creator - AI Employee v0.2 (Silver Tier)*
