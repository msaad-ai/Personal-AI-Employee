# Process Tasks Skill

Process pending tasks from the Needs_Action folder and move them to Done when complete.

## Usage

```
/process-tasks
```

## What This Skill Does

1. Reads all files in the /Needs_Action folder
2. Reviews each task according to Company_Handbook.md guidelines
3. Creates a plan in /Plans folder if needed
4. Processes tasks that don't require approval
5. Creates approval requests in /Pending_Approval for sensitive actions
6. Moves completed tasks to /Done folder
7. Updates Dashboard.md with recent activity

## Workflow

- Check /Needs_Action for pending items
- Read Company_Handbook.md for processing rules
- For each task:
  - Assess priority and type
  - Determine if approval is needed
  - Create plan if multi-step
  - Execute or request approval
  - Log action
  - Move to /Done when complete
- Update Dashboard.md

## Safety

- Always follows HITL (Human-in-the-Loop) principles
- Requests approval for sensitive actions
- Logs all activities
- Never makes irreversible decisions without approval
