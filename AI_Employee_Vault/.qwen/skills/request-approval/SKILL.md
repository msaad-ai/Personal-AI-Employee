# Request Approval Skill

Create approval requests for sensitive actions requiring human review.

## Usage

```
/request-approval [action description]
```

Or automatically triggered when sensitive actions are detected.

## What This Skill Does

1. Identifies actions requiring human approval
2. Creates detailed approval request file
3. Moves file to `/Pending_Approval/` folder
4. Notifies human (via dashboard update)
5. Tracks approval status
6. Executes or archives based on decision

## Actions Requiring Approval

| Action Type | Threshold | Always Approve |
|-------------|-----------|----------------|
| **Payments** | > $100 | New payees, > $500 |
| **Email Sends** | Bulk (>10) | New contacts |
| **Social Posts** | All posts | Replies/DMs |
| **File Operations** | Delete | Move outside vault |
| **Calendar Changes** | Meeting creation | Cancelling meetings |
| **Data Export** | Any export | External sharing |

## Approval Request Template

```markdown
---
type: approval_request
action: payment
amount: 500.00
recipient: Client Name
reason: Invoice #1234 payment
created: 2026-03-17T10:30:00Z
expires: 2026-03-18T10:30:00Z
status: pending
priority: medium
---

## Action Details

**Action Type**: Payment
**Amount**: $500.00
**Recipient**: Client Name (Bank: XXXX1234)
**Reference**: Invoice #1234
**Due Date**: 2026-03-20

## Context

This payment is for services rendered in January 2026.
Invoice was sent on 2026-01-15 and is now due.

## Risk Assessment

- ✅ Recipient is verified (previous payments)
- ✅ Amount matches invoice
- ✅ Within budget allocation
- ⚠️ First payment this month > $500

## To Approve

Move this file to `/Approved/` folder

## To Reject

Move this file to `/Rejected/` folder with reason

## To Request More Information

Add comment below and move back to `/Needs_Action/`

## Deadline

This approval expires in 24 hours. After expiry,
a new approval will be required.
```

## Approval Workflow

```
┌─────────────────┐
│ Action Detected │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Requires        │
│ Approval?       │
└────────┬────────┘
         │ YES
         ▼
┌─────────────────┐
│ Create Request  │
│ File            │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Move to         │
│ Pending_Approval│
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Human Reviews   │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌───────┐ ┌────────┐
│Approve│ │ Reject │
└───┬───┘ └───┬────┘
    │         │
    ▼         ▼
┌────────┐ ┌──────────┐
│Execute │ │ Archive  │
│ Action │ │ + Log    │
└────────┘ └──────────┘
```

## Decision Outcomes

### Approved
- File moved to `/Approved/`
- Orchestrator executes the action
- Result logged to `/Logs/`
- File moves to `/Done/`

### Rejected
- File moved to `/Rejected/`
- Reason documented
- Alternative action considered
- File archived

### More Info Needed
- Comment added to file
- File returned to `/Needs_Action/`
- Task re-queued for review

## Notification Methods

**Silver Tier:**
- Dashboard.md update
- Log entry
- Optional: Email/SMS for urgent items

**Gold Tier:**
- Push notification
- WhatsApp message
- Calendar reminder if expired

## Expiry Handling

If approval expires without decision:
1. Send reminder to human
2. Log expiry event
3. Archive request
4. Create new request if still needed

## Security Rules

**Never Auto-Approve:**
- Payments to new recipients
- Payments > $500
- External data sharing
- File deletions
- Social media replies
- Meeting cancellations

**Can Auto-Approve (if configured):**
- Recurring payments < $100
- Emails to known contacts
- Scheduled social posts
- Internal file moves

## Integration

Works with:
- `/process-tasks` - Detects approval needs
- `/create-plan` - Multi-step approvals
- `/review-vault` - Shows pending approvals
- `/update-dashboard` - Approval queue status
- MCP servers - Executes approved actions

## Best Practices

1. **Be Specific**: Include all relevant details
2. **Set Deadlines**: Define expiry time
3. **Risk Assessment**: Explain why approval needed
4. **Clear Options**: Make decision easy
5. **Audit Trail**: Log all decisions

## Example Scenarios

### Scenario 1: Payment Approval
```
/request-approval Pay $750 to ABC Supplies for office equipment
```

### Scenario 2: Email Approval
```
/request-approval Send bulk email to 50 prospects about new service
```

### Scenario 3: Social Media Approval
```
/request-approval Post LinkedIn update about company milestone
```

## Metrics to Track

- Pending approvals count
- Average approval time
- Approval vs rejection rate
- Expired approvals count
- Most common approval types
