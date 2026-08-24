# Create Plan Skill

Create a detailed execution plan for complex tasks in the Plans folder.

## Usage

```
/create-plan [task description or objective]
```

## What This Skill Does

1. Analyzes the task complexity
2. Creates a structured Plan.md file with:
   - Clear objective
   - Step-by-step checklist
   - Required resources
   - Approval requirements
   - Success criteria
3. Links related tasks from Needs_Action
4. Sets up tracking metadata

## Plan Template

Creates a file with:
- Frontmatter (status, priority, created date, estimated duration)
- Objective statement
- Prerequisites
- Step-by-step action items
- Approval checkpoints
- Completion criteria

## Example

```
/create-plan Send invoice to Client A for January services
```

Creates: `/Plans/PLAN_20260317_send_invoice_client_a.md`

## Plan Structure

```markdown
---
type: plan
status: pending
priority: medium
created: 2026-03-17
estimated_duration: 30 minutes
requires_approval: true
---

## Objective
Clear statement of what needs to be accomplished

## Prerequisites
- [ ] List of required items/information

## Action Steps
- [ ] Step 1
- [ ] Step 2
- [ ] Step 3

## Approval Checkpoints
Items requiring human approval before proceeding

## Success Criteria
How to verify the plan is complete

## Related Tasks
Links to files in Needs_Action

## Notes
Additional context or observations
```

## When to Use

Use this skill when:
- Task requires multiple steps
- Task involves external actions (email, payments)
- Task needs approval workflow
- Task should be tracked over time
- Complex business operations

## Integration

This skill works with:
- `/process-tasks` - Creates plans for complex tasks
- `/review-vault` - Shows active plans
- `/update-dashboard` - Reports plan progress
