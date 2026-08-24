# AI Employee - Bronze Tier Implementation

A local-first AI Employee system using Qwen Code and Obsidian for autonomous task management.

## Overview

This is a **Bronze Tier** implementation of the Personal AI Employee system that:
- ✅ Monitors an Inbox folder for new files
- ✅ Creates actionable tasks in the Needs_Action folder
- ✅ Provides Qwen Code skills for task management
- ✅ Maintains a dashboard for system status
- ✅ Follows human-in-the-loop principles for safety

## Architecture

```
AI_Employee_Vault/
├── Inbox/              # Drop files here to create tasks
├── Needs_Action/       # Tasks awaiting processing
├── Done/               # Completed tasks
├── Plans/              # Task execution plans
├── Logs/               # System logs
├── Pending_Approval/   # Items requiring human approval
├── Approved/           # Approved actions
├── Rejected/           # Rejected actions
├── Dashboard.md        # System status overview
├── Company_Handbook.md # Operating guidelines
├── .qwen/skills/       # Qwen Code agent skills
├── filesystem_watcher.py  # File monitoring script
├── base_watcher.py     # Base watcher class
└── start_watcher.py    # Startup script
```

## Prerequisites

- Python 3.13+
- Qwen Code CLI
- UV package manager
- Obsidian (optional, for GUI)

## Quick Start

1. **Navigate to the vault:**
   ```bash
   cd AI_Employee_Vault
   ```

2. **Start the file system watcher:**
   ```bash
   uv run python filesystem_watcher.py
   ```

3. **In another terminal, test by dropping a file:**
   ```bash
   echo "Test task" > AI_Employee_Vault/Inbox/test.txt
   ```

4. **Check that a task was created:**
   ```bash
   ls AI_Employee_Vault/Needs_Action/
   ```

5. **Use Claude Code to process tasks:**
   ```bash
   cd AI_Employee_Vault
   claude "Read Dashboard.md and summarize the status"
   ```

## Installation

### 1. Install Dependencies

The UV package manager handles all Python dependencies:

```bash
cd AI_Employee_Vault
uv sync
```

This installs:
- `watchdog` - File system monitoring library

### 2. Verify Claude Code

Ensure Claude Code CLI is installed:

```bash
claude --version
```

If not installed, visit: https://claude.com/product/claude-code

## Usage

### Starting the File System Watcher

The watcher monitors the Inbox folder for new files and automatically creates tasks:

```bash
# From the AI_Employee_Vault directory
uv run python filesystem_watcher.py

# Or use the startup script
uv run python start_watcher.py
```

**What the watcher does:**
- Monitors `Inbox/` folder continuously
- Detects new files (ignores hidden/temp files)
- Creates detailed task files in `Needs_Action/`
- Logs all activity to `Logs/`
- Runs until stopped with Ctrl+C

### Using Claude Code Skills

Navigate to the vault and launch Claude Code:

```bash
cd AI_Employee_Vault
claude
```

**Available Skills:**

1. **Review Vault Status**
   ```
   /review-vault
   ```
   Provides comprehensive overview of all pending tasks and system status.

2. **Create a New Task**
   ```
   /create-task Review client proposal and send feedback
   ```
   Manually create a task in the Needs_Action folder.

3. **Process Pending Tasks**
   ```
   /process-tasks
   ```
   Process all tasks in Needs_Action according to Company_Handbook.md rules.

4. **Update Dashboard**
   ```
   /update-dashboard
   ```
   Refresh Dashboard.md with current system status.

### Manual Claude Code Interaction

You can also interact directly without skills:

```bash
claude "Read all files in Needs_Action and create a summary"
claude "Check Dashboard.md and tell me what needs attention"
claude "Process the oldest task in Needs_Action"
```

## Testing the System

### Test 1: File Drop Detection

1. **Start the watcher in one terminal:**
   ```bash
   cd AI_Employee_Vault
   uv run python filesystem_watcher.py
   ```

2. **In another terminal, drop a test file:**
   ```bash
   echo "Test document content" > AI_Employee_Vault/Inbox/test.txt
   ```

3. **Verify task creation:**
   ```bash
   ls AI_Employee_Vault/Needs_Action/
   cat AI_Employee_Vault/Needs_Action/FILE_*.md
   ```

4. **Check logs:**
   ```bash
   cat AI_Employee_Vault/Logs/filesystem_watcher_*.log
   ```

### Test 2: Claude Code Integration

1. **Navigate to vault:**
   ```bash
   cd AI_Employee_Vault
   ```

2. **Read the dashboard:**
   ```bash
   claude "Read Dashboard.md and summarize current status"
   ```

3. **Check pending tasks:**
   ```bash
   claude "List all files in Needs_Action and summarize what needs to be done"
   ```

4. **Update dashboard:**
   ```bash
   claude "Count items in each folder and update Dashboard.md with current stats"
   ```

## Bronze Tier Requirements ✅

- ✅ **Obsidian vault** with Dashboard.md and Company_Handbook.md
- ✅ **One working Watcher script** (filesystem monitoring)
- ✅ **Claude Code integration** - successfully reading from and writing to the vault
- ✅ **Basic folder structure** - /Inbox, /Needs_Action, /Done
- ✅ **Agent Skills** - All AI functionality implemented as skills

## File System Watcher Details

The `filesystem_watcher.py` script provides:

**Features:**
- Real-time monitoring using `watchdog` library
- Monitors only `Inbox/` folder (non-recursive)
- Ignores temporary and hidden files (`.` or `~` prefix)
- Creates detailed task files with metadata
- Comprehensive logging with timestamps
- Graceful shutdown with Ctrl+C

**Task File Format:**
```markdown
---
type: file_drop
original_name: document.pdf
file_path: /full/path/to/document.pdf
size_bytes: 1024
file_type: .pdf
detected: 2026-02-20T10:30:00
priority: medium
status: pending
---

## New File Dropped for Processing

**File**: `document.pdf`
**Size**: 1.0 KB
**Type**: .pdf

## Suggested Actions
- [ ] Review file contents
- [ ] Determine appropriate action
- [ ] Process or categorize the file
- [ ] Move to appropriate folder when complete
```

## Security & Privacy

- **Local-first**: All data stays on your machine
- **No external APIs**: Watcher operates entirely locally
- **Human-in-the-loop**: Sensitive actions require approval
- **Audit logging**: All activities logged to `Logs/`
- **No auto-execution**: Tasks are created, not automatically executed

## Folder Guide

| Folder | Purpose |
|--------|---------|
| `Inbox/` | Drop zone for new files |
| `Needs_Action/` | Tasks awaiting processing |
| `Done/` | Completed tasks archive |
| `Plans/` | Multi-step execution plans |
| `Logs/` | Activity and error logs |
| `Pending_Approval/` | Actions requiring human approval |
| `Approved/` | Approved actions ready to execute |
| `Rejected/` | Rejected action requests |

## Key Files

- **Dashboard.md** - System status overview, check this first
- **Company_Handbook.md** - Operating rules and guidelines for the AI
- **WELCOME.md** - Quick start guide
- **README.md** - This comprehensive documentation

## Next Steps (Silver Tier)

To upgrade to Silver Tier, add:
- Gmail watcher for email monitoring
- WhatsApp watcher for message monitoring
- MCP server for external actions (email sending)
- Automated scheduling with cron/Task Scheduler
- Plan.md generation for multi-step tasks
- Human-in-the-loop approval workflow

## Troubleshooting

### Watcher Issues

**Watcher not detecting files:**
- Ensure you're dropping files in the `Inbox/` folder
- Check that the watcher is running (should show "Monitoring: ..." message)
- Look at logs in `Logs/` folder for errors
- Verify file permissions on the vault directory

**Watcher crashes:**
- Check `Logs/` for error messages
- Ensure `watchdog` is installed: `uv sync`
- Try running with: `uv run python filesystem_watcher.py`

### Claude Code Issues

**Claude Code can't find skills:**
- Ensure you're running Claude from the `AI_Employee_Vault` directory
- Check that `.claude/skills/` folder exists
- Verify each skill has a `SKILL.md` file
- Skills are loaded from the current working directory

**Claude Code can't read/write files:**
- Verify you're in the correct directory
- Check file permissions
- Ensure paths are correct (use absolute paths if needed)

### General Issues

**Permission errors:**
- Ensure the vault directory is writable
- Check that Python has permission to create files and folders
- On Windows, run terminal as administrator if needed

**UV not found:**
- Install UV: `pip install uv`
- Or follow: https://github.com/astral-sh/uv

## Project Structure

```
AI_Employee_Vault/
├── .venv/                      # Python virtual environment (auto-created)
├── .claude/
│   └── skills/                 # Agent Skills
│       ├── review-vault/
│       │   └── SKILL.md
│       ├── create-task/
│       │   └── SKILL.md
│       ├── process-tasks/
│       │   └── SKILL.md
│       └── update-dashboard/
│           └── SKILL.md
├── Inbox/                      # File drop zone
├── Needs_Action/               # Pending tasks
├── Done/                       # Completed tasks
├── Plans/                      # Execution plans
├── Logs/                       # Activity logs
├── Pending_Approval/           # Awaiting approval
├── Approved/                   # Approved actions
├── Rejected/                   # Rejected actions
├── Dashboard.md                # Status overview
├── Company_Handbook.md         # Operating rules
├── WELCOME.md                  # Quick start
├── README.md                   # This file
├── base_watcher.py             # Base watcher class
├── filesystem_watcher.py       # File monitoring script
├── start_watcher.py            # Startup script
├── pyproject.toml              # Python project config
└── uv.lock                     # Dependency lock file
```

## Resources

- [Hackathon Documentation](../Personal%20AI%20Employee%20Hackathon%200_%20Building%20Autonomous%20FTEs%20in%202026.md)
- [Claude Code Documentation](https://agentfactory.panaversity.org/docs/AI-Tool-Landscape/claude-code-features-and-workflows)
- [Agent Skills Guide](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Watchdog Documentation](https://python-watchdog.readthedocs.io/)

## License

This is a hackathon project for educational purposes.

## Support

For questions or issues:
- Review the troubleshooting section above
- Check the main hackathon documentation
- Review logs in the `Logs/` folder
- Join the Wednesday Research Meeting (details in main hackathon doc)

---

**Bronze Tier Complete! 🎉**

You now have a working AI Employee foundation. The system monitors files, creates tasks, and integrates with Claude Code for intelligent processing.
