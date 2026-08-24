# Create Task Skill

Create a new task in the Needs_Action folder.

## Usage

```
/create-task [task description]
```

## What This Skill Does

1. Takes a task description from the user
2. Creates a properly formatted markdown file in /Needs_Action
3. Adds metadata (timestamp, priority, status)
4. Logs the task creation

## Task Template

Creates a file with:
- Frontmatter metadata (type, priority, status, created date)
- Task description
- Suggested actions checklist
- Notes section

## Example

```
/create-task Review and respond to client email about project timeline
```

Creates: `/Needs_Action/TASK_20260220_143022_review_client_email.md`
