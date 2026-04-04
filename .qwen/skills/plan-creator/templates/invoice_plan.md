---
created: {{timestamp}}
type: task_plan
status: pending
priority: high
estimated_steps: 8
completed_steps: 0
---

# Plan: Generate and Send Invoice

## Objective

Create invoice for services and send to client.

## Context

- **Source:** {{request_file}}
- **Deadline:** Within 1 hour (per Company_Handbook)
- **Related Files:** [[Company_Handbook]], /Accounting/Rates.md

## Steps

- [ ] Identify client details from request
- [ ] Determine service amount from rates
- [ ] Check for any discounts or special terms
- [ ] Generate invoice PDF
- [ ] Save to /Invoices/{{client_name}}_{{date}}.pdf
- [ ] Create email draft with invoice attached
- [ ] Create approval request in /Pending_Approval/
- [ ] Send after human approval
- [ ] Log in /Accounting/Current_Month.md
- [ ] Move request to /Done/

## Resources Needed

- [ ] Client contact information
- [ ] Service rate card
- [ ] Invoice template
- [ ] email-mcp server
- [ ] Human approval

## Potential Blockers

1. Missing client details - Mitigation: Search previous communications
2. Rate not found - Mitigation: Use standard rate, flag for review
3. PDF generation failure - Mitigation: Use text template fallback

## Completion Criteria

Task is complete when:
- [ ] Invoice generated with correct amount
- [ ] Email sent to client
- [ ] Transaction logged in accounting
- [ ] Request file moved to /Done/

---

## Progress Log

| Timestamp | Step Completed | Notes |
|-----------|----------------|-------|
| | | |

*Created by Plan Creator - AI Employee v0.2 (Silver Tier)*
