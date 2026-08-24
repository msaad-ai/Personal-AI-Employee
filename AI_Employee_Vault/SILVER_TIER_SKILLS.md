# Silver Tier Skills - Complete Guide

## Overview

Silver Tier builds upon Bronze Tier by adding **autonomous task processing**, **external integrations**, and **proactive business automation**.

**New Capabilities:**
- ✅ Automated plan creation for complex tasks
- ✅ LinkedIn post generation for business growth
- ✅ Email triage and draft responses
- ✅ Human-in-the-loop approval workflow
- ✅ MCP server integration for external actions
- ✅ Scheduled operations via cron/Task Scheduler

---

## New Skills Added (4 New Skills)

### 1. `/create-plan` - Plan Creation Skill

**Purpose:** Create detailed execution plans for complex multi-step tasks

**Usage:**
```
/create-plan [task description]
```

**Example:**
```
/create-plan Send invoice to Client A for January services
```

**Creates:** `/Plans/PLAN_20260317_send_invoice_client_a.md`

**Workflow:**
1. Analyzes task complexity
2. Creates step-by-step checklist
3. Identifies approval requirements
4. Links related tasks
5. Sets success criteria

**When Used:**
- Multi-step tasks
- Tasks requiring approval
- Complex business operations
- Projects needing tracking

---

### 2. `/linkedin-post` - LinkedIn Content Creation

**Purpose:** Generate professional LinkedIn posts to grow business audience

**Usage:**
```
/linkedin-post [topic or content idea]
```

**Example:**
```
/linkedin-post Share insights about AI automation for small businesses
```

**Creates:** `/Social_Media/LinkedIn/POST_20260317_ai_automation.md`

**Features:**
- Professional post structure
- Relevant hashtags (3-10)
- Call-to-action
- Media suggestions
- Scheduling metadata

**Post Types:**
- Business updates
- Thought leadership
- Case studies
- Educational content
- Engagement posts

**Approval Flow:**
```
Draft → /Social_Media/LinkedIn/Drafts/
  ↓ Human Review
Approved → /Approved/
  ↓ MCP/Manual Post
Posted → /Social_Media/LinkedIn/Posted/
```

---

### 3. `/email-triage` - Email Management

**Purpose:** Process Gmail inbox, categorize emails, draft responses

**Usage:**
```
/email-triage
```

**Features:**
- Connects to Gmail API (read-only)
- Categorizes by priority
- Creates action files
- Drafts responses
- Flags urgent items

**Categories:**
| Category | Response Time | Example |
|----------|--------------|---------|
| Urgent | 4 hours | Emergency, ASAP |
| Client | 24 hours | Client inquiries |
| Invoice | 24 hours | Payment requests |
| Meeting | 24 hours | Schedule requests |
| Newsletter | 48 hours | Subscriptions |
| Spam | Review | Suspicious |

**Workflow:**
```
Gmail API
   ↓
Fetch Unread
   ↓
Categorize
   ↓
Create Action File
   ↓
Draft Response
   ↓
Human Approval
   ↓
Send via MCP
```

---

### 4. `/request-approval` - Approval Workflow

**Purpose:** Create approval requests for sensitive actions

**Usage:**
```
/request-approval [action description]
```

**Or Auto-Triggered** when sensitive actions detected

**Actions Requiring Approval:**
- Payments > $100 (always > $500)
- Bulk emails (>10 recipients)
- Social media posts
- File deletions
- New payees
- External data sharing

**Creates:** `/Pending_Approval/APPROVAL_20260317_payment_client_a.md`

**Decision Options:**
1. **Approve** → Move to `/Approved/` → Execute
2. **Reject** → Move to `/Rejected/` → Archive
3. **More Info** → Add comment → Return to `/Needs_Action/`

**Template Includes:**
- Action details
- Risk assessment
- Context
- Deadline
- Clear decision options

---

## Updated Bronze Skills (Enhanced)

### `/review-vault` - Enhanced
Now includes:
- Plan status tracking
- Approval queue summary
- Social media draft count
- Email triage status

### `/process-tasks` - Enhanced
Now handles:
- Plan creation for complex tasks
- Email processing workflow
- Approval routing
- LinkedIn post drafting

### `/update-dashboard` - Enhanced
Now tracks:
- Active plans count
- Pending approvals
- Email queue size
- Social media drafts
- Engagement metrics

---

## Silver Tier Architecture

```
┌─────────────────────────────────────────────────────────┐
│                  EXTERNAL SOURCES                       │
│    Gmail API     LinkedIn      WhatsApp     Files       │
└────────┬──────────┬──────────────┬──────────┬──────────┘
         │          │              │          │
         ▼          ▼              ▼          ▼
┌─────────────────────────────────────────────────────────┐
│                 WATCHERS (Sensors)                      │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │  Gmail   │ │ LinkedIn │ │ WhatsApp │ │  File    │   │
│  │ Watcher  │ │ Scheduler│ │ Watcher  │ │ Watcher  │   │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘   │
└───────┼───────────┼─────────────┼───────────┼──────────┘
        │           │             │           │
        ▼           ▼             ▼           ▼
┌─────────────────────────────────────────────────────────┐
│                  OBSIDIAN VAULT                         │
│  /Needs_Action/  /Plans/  /Social_Media/  /Email/      │
│  /Pending_Approval/  /Approved/  /Rejected/  /Done/    │
│  Dashboard.md  Company_Handbook.md  Business_Goals.md  │
└────────────────────────┬────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────┐
│              CLAUDE CODE + QWEN SKILLS                  │
│  /review-vault  /process-tasks  /create-plan            │
│  /linkedin-post  /email-triage  /request-approval       │
│  /update-dashboard  /create-task                        │
└────────────────────────┬────────────────────────────────┘
                         │
              ┌──────────┴──────────┐
              │                     │
              ▼                     ▼
┌─────────────────────┐   ┌──────────────────────┐
│  HUMAN-IN-THE-LOOP  │   │    MCP SERVERS       │
│  Review & Approve   │   │  ┌──────┐ ┌───────┐  │
│  /Pending_Approval/ │   │  │Email │ │Browser│  │
│                     │   │  │ MCP  │ │  MCP  │  │
└─────────────────────┘   │  └──┬───┘ └───┬───┘  │
                          └─────┼─────────┼──────┘
                                │         │
                                ▼         ▼
                          Send Email   Web Actions
```

---

## Folder Structure (Silver Tier)

```
AI_Employee_Vault/
├── Inbox/                      # File drops
├── Needs_Action/               # Pending tasks
│   ├── Email/                  # Email action files
│   ├── WhatsApp/               # WhatsApp messages
│   └── Files/                  # File processing
├── Plans/                      # Execution plans
├── Social_Media/               # Social content
│   ├── LinkedIn/
│   │   ├── Drafts/
│   │   ├── Scheduled/
│   │   └── Posted/
│   └── Twitter/                # Future expansion
├── Email/                      # Email archives
│   ├── Sent/
│   └── Drafts/
├── Pending_Approval/           # Awaiting human
├── Approved/                   # Ready to execute
├── Rejected/                   # Declined actions
├── Done/                       # Completed
├── Logs/                       # Activity logs
├── Dashboard.md                # Status overview
├── Company_Handbook.md         # Operating rules
├── Business_Goals.md           # Q1/Q2 objectives
└── .qwen/skills/               # 8 skills total
    ├── review-vault/
    ├── create-task/
    ├── process-tasks/
    ├── update-dashboard/
    ├── create-plan/           ⭐ NEW
    ├── linkedin-post/         ⭐ NEW
    ├── email-triage/          ⭐ NEW
    └── request-approval/      ⭐ NEW
```

---

## Silver Tier Requirements Checklist

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| **All Bronze Requirements** | ✅ | Complete |
| **2+ Watcher Scripts** | ⏳ | Gmail + WhatsApp |
| **LinkedIn Auto-Post** | ⏳ | `/linkedin-post` skill |
| **Plan.md Creation** | ⏳ | `/create-plan` skill |
| **One MCP Server** | ⏳ | Email MCP |
| **HITL Approval Workflow** | ⏳ | `/request-approval` skill |
| **Basic Scheduling** | ⏳ | Cron/Task Scheduler |

---

## Setup Instructions

### 1. Install Additional Dependencies

```bash
cd AI_Employee_Vault
uv add google-api-python-client
uv add google-auth-httplib2
uv add google-auth-oauthlib
uv add playwright
```

### 2. Set Up Gmail API

```bash
# 1. Create Google Cloud Project
# 2. Enable Gmail API
# 3. Create OAuth 2.0 credentials
# 4. Download credentials.json

# 5. Set environment variables
export GMAIL_CLIENT_ID="your_client_id"
export GMAIL_CLIENT_SECRET="your_client_secret"
export GMAIL_TOKEN_PATH="/secure/path/token.json"
```

### 3. Configure MCP Servers

Create `~/.config/qwen-code/mcp.json`:

```json
{
  "servers": [
    {
      "name": "email",
      "command": "node",
      "args": ["/path/to/email-mcp/index.js"],
      "env": {
        "GMAIL_CREDENTIALS": "/path/to/credentials.json"
      }
    },
    {
      "name": "browser",
      "command": "npx",
      "args": ["@anthropic/browser-mcp"],
      "env": {
        "HEADLESS": "true"
      }
    }
  ]
}
```

### 4. Set Up Scheduling (Windows)

Create Task Scheduler task:
- **Trigger:** Daily at 8:00 AM
- **Action:** `uv run python orchestrator.py`
- **Start in:** `C:\Users\kk\Desktop\Personal-AI-Employee\AI_Employee_Vault`

### 5. Update Company Handbook

Add Silver Tier rules to `Company_Handbook.md`:

```markdown
## Silver Tier Rules

### Email Processing
- Respond to clients within 24 hours
- Flag urgent emails immediately
- Draft all responses for approval

### Social Media
- Post 3x per week on LinkedIn
- All posts require approval
- Track engagement metrics

### Approval Thresholds
- Payments > $100 require approval
- Bulk emails > 10 recipients require approval
- All social posts require approval
```

---

## Usage Examples

### Example 1: Process Email Inbox

```bash
# Start orchestrator
uv run python start_orchestrator.py

# In Qwen Code
/email-triage

# Review created action files
/review-vault

# Process emails
/process-tasks
```

### Example 2: Create LinkedIn Content

```bash
# In Qwen Code
/linkedin-post Share 5 tips for AI automation

# Review draft
cat Social_Media/LinkedIn/Drafts/POST_*.md

# Approve and schedule
# Move to /Approved/ when ready
```

### Example 3: Complex Task with Plan

```bash
# Create plan for invoice workflow
/create-plan Send monthly invoices to all clients

# Review plan
cat Plans/PLAN_*.md

# Execute plan steps
/process-tasks

# Approve payment actions
# Check /Pending_Approval/
```

---

## Testing Silver Tier

### Test 1: Email Triage

```bash
# 1. Add test email to Gmail (or use test account)
# 2. Run email triage
qwen
/email-triage

# 3. Check Needs_Action/Email/ for created files
# 4. Verify categorization is correct
# 5. Review draft responses
```

### Test 2: LinkedIn Post

```bash
# 1. Create LinkedIn post
qwen
/linkedin-post Announce new AI service offering

# 2. Check Social_Media/LinkedIn/Drafts/
# 3. Review content and hashtags
# 4. Move to Approved when satisfied
```

### Test 3: Approval Workflow

```bash
# 1. Create task requiring approval
qwen
/create-task Pay $200 to Office Supplies Co

# 2. Process task
/process-tasks

# 3. Check /Pending_Approval/ for approval request
# 4. Review and approve
# 5. Verify execution
```

---

## Metrics Dashboard

Add to `Dashboard.md`:

```markdown
## Silver Tier Metrics

### Email
- Processed Today: 0
- Pending Response: 0
- Avg Response Time: N/A

### Social Media
- Posts This Week: 0
- Total Impressions: 0
- Engagement Rate: N/A

### Approvals
- Pending: 0
- Approved Today: 0
- Rejected Today: 0

### Plans
- Active Plans: 0
- Completed Today: 0
```

---

## Next Steps (Gold Tier)

After completing Silver Tier:

1. **Odoo Integration**
   - Set up Odoo Community on local/VM
   - Create Odoo MCP server
   - Integrate accounting workflows

2. **Social Media Expansion**
   - Add Facebook/Instagram integration
   - Add Twitter (X) integration
   - Cross-post automation

3. **Weekly CEO Briefing**
   - Automated business audit
   - Revenue tracking
   - Bottleneck analysis

4. **Ralph Wiggum Loop**
   - Autonomous multi-step completion
   - Self-correction
   - Error recovery

---

## Troubleshooting

### Gmail API Issues

**Error: 403 Forbidden**
- Check Gmail API is enabled in Google Cloud
- Verify OAuth consent screen is configured
- Ensure credentials have proper scopes

**Error: Token expired**
- Refresh OAuth token
- Run authentication flow again

### LinkedIn Post Issues

**Post not generating:**
- Check skill file exists in `.qwen/skills/linkedin-post/`
- Verify Qwen Code can read the skill
- Try manual prompt: "Create a LinkedIn post about..."

### Approval Workflow Issues

**Approval not requested:**
- Check `/request-approval` skill is installed
- Verify Company_Handbook.md approval thresholds
- Review task processing logic

---

## Resources

- [Claude Code Documentation](https://claude.com/claude-code)
- [Agent Skills Guide](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview)
- [Gmail API Quickstart](https://developers.google.com/gmail/api/quickstart)
- [MCP Server Examples](https://github.com/anthropics/mcp-servers)
- [Playwright Documentation](https://playwright.dev/python/docs/intro)

---

**Silver Tier Status**: Skills Created ✅ | Implementation In Progress ⏳

**Created**: 2026-03-17
**Skills Count**: 8 (4 Bronze + 4 Silver)
