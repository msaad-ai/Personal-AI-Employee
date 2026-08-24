# Welcome to Your AI Employee Vault

This is your AI Employee's workspace. Drop files in the **Inbox** folder to create tasks automatically.

## Quick Start

### Option 1: Orchestrator (Recommended - Automatic Processing)
```bash
uv run python start_orchestrator.py
```
This starts BOTH the watcher AND auto-processor. Tasks will be processed automatically!

### Option 2: Manual Processing
```bash
# Start watcher only
uv run python start_watcher.py

# Then in another terminal, process manually with Qwen
qwen
/process-tasks
```

## Folder Guide

- **Inbox/** - Drop files here to create tasks
- **Needs_Action/** - Tasks waiting to be processed
- **Done/** - Completed tasks archive
- **Dashboard.md** - Your system overview (check this first!)
- **Company_Handbook.md** - Operating rules and guidelines

## First Steps

1. Read `Dashboard.md` to see system status
2. Read `Company_Handbook.md` to understand how the AI operates
3. Check `README.md` for detailed setup instructions
4. Start the orchestrator and drop a test file in Inbox/

## Need Help?

- Check `README.md` for full documentation
- Review `Logs/` folder for activity history
- See the main hackathon document for architecture details
