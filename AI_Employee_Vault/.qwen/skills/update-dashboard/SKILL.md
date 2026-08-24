# Update Dashboard Skill

Update the Dashboard.md with current system status and recent activity.

## Usage

```
/update-dashboard
```

## What This Skill Does

1. Reads current state of all vault folders
2. Counts pending, in-progress, and completed tasks
3. Lists recent activity from logs
4. Updates system status
5. Writes updated Dashboard.md

## Information Gathered

- Number of items in /Needs_Action
- Number of items in /Pending_Approval
- Number of items completed today in /Done
- Recent log entries from /Logs
- Watcher status (if available)

## Output

Updates Dashboard.md with:
- Current timestamp
- System status
- Task counts
- Recent activity summary
- Quick stats
