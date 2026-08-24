# 🥈 Silver Tier - Complete Setup Guide

## Overview

Silver Tier adds **Gmail integration**, **LinkedIn automation**, and **advanced task processing** to your AI Employee system.

**New Features:**
- 📧 Gmail Watcher - Auto-detect and categorize emails
- 💼 LinkedIn Watcher - Schedule and publish posts
- 🤖 Enhanced Orchestrator - Multi-watcher coordination
- ✅ Approval Workflow - Human-in-the-loop for all external actions
- 📊 Business Goals - Track KPIs and metrics

---

## Quick Start (5 Minutes)

### Step 1: Install Dependencies

```bash
cd AI_Employee_Vault
uv sync
```

This installs:
- `google-api-python-client` - Gmail API
- `google-auth-httplib2` - OAuth2 authentication
- `google-auth-oauthlib` - Gmail OAuth flow
- `playwright` - LinkedIn automation
- `python-dotenv` - Environment variables

### Step 2: Authenticate Gmail

```bash
# Run the authentication script
uv run python gmail_auth.py
```

**What happens:**
1. Opens browser to Google OAuth page
2. You authorize the application
3. Token saved to `token.json`
4. Ready to monitor Gmail!

**If browser doesn't open:**
- Copy the URL from console
- Paste in browser
- Authorize
- Copy authorization code back to console

### Step 3: Configure Environment

Edit `.env` file:

```bash
# Add your Gmail address
GMAIL_ADDRESS=your_email@gmail.com

# VIP contacts (optional)
VIP_CONTACTS=ceo@company.com,boss@company.com

# LinkedIn credentials (for automation)
LINKEDIN_EMAIL=your_linkedin@email.com
LINKEDIN_PASSWORD=your_password
```

⚠️ **Security Note:** Never commit `.env` to version control!

### Step 4: Start Orchestrator

```bash
# Start the complete Silver Tier system
uv run python start_orchestrator.py
```

**What starts:**
- ✅ File System Watcher
- ✅ Gmail Watcher (if token exists)
- ✅ LinkedIn Watcher
- ✅ Task Processor
- ✅ Dashboard Updater

---

## Detailed Setup

### Gmail Integration

#### 1. Enable Gmail API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project or select existing
3. Enable **Gmail API**
4. Go to **Credentials**
5. Create **OAuth 2.0 Client ID**
   - Application type: **Desktop app**
6. Download `credentials.json`
7. Place in project root: `Personal-AI-Employee/credentials.json`

#### 2. Authenticate

```bash
uv run python gmail_auth.py
```

Token will be saved to `AI_Employee_Vault/token.json`

#### 3. Test Gmail Watcher

```bash
# Send yourself a test email
# Wait 2 minutes
# Check: AI_Employee_Vault/Needs_Action/Email/
```

You should see a new action file created!

### LinkedIn Integration

#### 1. Update .env with LinkedIn credentials

```bash
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password
```

⚠️ **Warning:** LinkedIn automation uses web scraping. Use with caution.

#### 2. Install Playwright browsers

```bash
uv run playwright install chromium
```

#### 3. Create Your First LinkedIn Post

**Option A: Use Qwen Code Skill**

```bash
cd AI_Employee_Vault
qwen

# In Qwen Code:
/linkedin-post Share insights about AI automation for small businesses
```

**Option B: Manual Creation**

Create file: `Social_Media/LinkedIn/Scheduled/POST_test.md`

```markdown
---
type: linkedin_post
topic: AI Automation
scheduled_time: 2026-03-18T09:00:00
hashtags: "#AI #Automation #Business"
---

## Post Content

Excited to share insights on AI automation for small businesses!

Here are 3 key takeaways:
1. Start with repetitive tasks
2. Focus on high-ROI processes
3. Always keep human oversight

#AI #Automation #Business
```

#### 4. Test LinkedIn Watcher

```bash
# Move post to Approved folder
mv Social_Media/LinkedIn/Scheduled/POST_*.md Approved/

# Wait 5 minutes
# Check: Needs_Action/Social/
```

---

## Usage Examples

### Example 1: Process Emails

```bash
# 1. Start orchestrator
uv run python start_orchestrator.py

# 2. Send test email to your Gmail
# Wait 2 minutes

# 3. Check created action file
ls Needs_Action/Email/

# 4. Review and draft response
cat Needs_Action/Email/EMAIL_*.md

# 5. Add response draft, move to Approved to send
```

### Example 2: Create LinkedIn Content

```bash
# 1. Launch Qwen Code
cd AI_Employee_Vault
qwen

# 2. Create post
/linkedin-post 5 tips for remote work productivity

# 3. Review draft
cat Social_Media/LinkedIn/Scheduled/POST_*.md

# 4. Approve for posting
mv Social_Media/LinkedIn/Scheduled/POST_*.md Approved/

# 5. Orchestrator will post at scheduled time
```

### Example 3: Review System Status

```bash
# In Qwen Code:
/review-vault
```

Shows:
- Pending emails
- Scheduled posts
- Approval queue
- Recent activity

---

## Folder Structure

```
AI_Employee_Vault/
├── Inbox/                          # File drops
├── Needs_Action/
│   ├── Email/                      # Gmail action files ⭐ NEW
│   ├── Social/                     # LinkedIn posts ⭐ NEW
│   └── Files/                      # Regular tasks
├── Social_Media/LinkedIn/          ⭐ NEW
│   ├── Drafts/                     # Unreviewed posts
│   ├── Scheduled/                  # Ready to post
│   └── Posted/                     # Published posts
├── Approved/                       # Ready to execute
├── Rejected/                       # Declined actions
├── Done/                           # Completed
├── Logs/                           # Activity logs
├── Dashboard.md                    # System status
├── Business_Goals.md               # ⭐ NEW - KPIs & targets
├── Company_Handbook.md             # Operating rules (updated)
├── .env                            # ⭐ NEW - Environment vars
├── token.json                      # ⭐ NEW - Gmail OAuth token
└── .qwen/skills/
    ├── review-vault/
    ├── create-task/
    ├── process-tasks/
    ├── update-dashboard/
    ├── create-plan/
    ├── linkedin-post/              # ⭐ NEW
    ├── email-triage/               # ⭐ NEW
    └── request-approval/           # ⭐ NEW
```

---

## Troubleshooting

### Gmail Issues

**Error: credentials.json not found**
```bash
# Download from Google Cloud Console
# Place in: Personal-AI-Employee/credentials.json
```

**Error: Token expired**
```bash
# Re-run authentication
uv run python gmail_auth.py
```

**Gmail Watcher not detecting emails**
- Check token.json exists
- Verify Gmail API is enabled
- Check logs: `cat Logs/gmail_watcher_*.log`

### LinkedIn Issues

**Error: Playwright not installed**
```bash
uv run playwright install chromium
```

**LinkedIn login fails**
- Check credentials in .env
- LinkedIn may require 2FA
- Try manual login first to save session

**Post not publishing**
- Check scheduled_time is in the past
- Verify post is in Approved/ folder
- Check logs: `cat Logs/linkedin_watcher_*.log`

### Orchestrator Issues

**Watchers not starting**
```bash
# Check Python version
python --version  # Should be 3.13+

# Reinstall dependencies
uv sync

# Run with verbose logging
uv run python orchestrator.py
```

---

## Testing Checklist

### ✅ Gmail Integration
- [ ] credentials.json downloaded
- [ ] OAuth authentication complete
- [ ] token.json created
- [ ] Gmail Watcher starts without errors
- [ ] Test email detected
- [ ] Action file created in Needs_Action/Email/
- [ ] Email categorized correctly
- [ ] Draft response prepared

### ✅ LinkedIn Integration
- [ ] Playwright installed
- [ ] Credentials in .env
- [ ] LinkedIn Watcher starts
- [ ] Post created with /linkedin-post
- [ ] Post scheduled correctly
- [ ] Post approved and published
- [ ] Engagement tracked

### ✅ Orchestrator
- [ ] All watchers start
- [ ] Tasks auto-processed
- [ ] Approved actions executed
- [ ] Dashboard updates
- [ ] Logs created

### ✅ Qwen Code Skills
- [ ] /review-vault works
- [ ] /email-triage works
- [ ] /linkedin-post works
- [ ] /create-plan works
- [ ] /request-approval works
- [ ] /process-tasks works
- [ ] /update-dashboard works

---

## Next Steps

### Daily Operations

1. **Morning Check** (5 min)
   ```bash
   # Review Dashboard
   cat Dashboard.md
   
   # Check pending emails
   ls Needs_Action/Email/
   
   # Review approvals
   ls Approved/
   ```

2. **Throughout Day**
   - Orchestrator auto-processes tasks
   - Gmail Watcher detects new emails
   - LinkedIn posts publish automatically

3. **Evening Review** (5 min)
   ```bash
   # Check what was completed
   ls Done/
   
   # Review logs
   cat Logs/orchestrator_*.log
   ```

### Weekly Review

1. **Metrics Review**
   - Emails processed
   - Response times
   - LinkedIn engagement
   - Tasks completed

2. **Update Business_Goals.md**
   - Progress on objectives
   - Adjust targets if needed

3. **Content Planning**
   - Plan next week's LinkedIn posts
   - Review email templates

---

## Resources

- **Gmail API Docs**: https://developers.google.com/gmail/api
- **Playwright Docs**: https://playwright.dev
- **LinkedIn Marketing**: https://business.linkedin.com/marketing-solutions
- **Hackathon Guide**: `../Personal AI Employee Hackathon 0_ Building Autonomous FTEs in 2026.md`

---

## Security Best Practices

1. **Never commit credentials**
   ```bash
   # Add to .gitignore
   echo ".env" >> .gitignore
   echo "token.json" >> .gitignore
   echo "credentials.json" >> .gitignore
   ```

2. **Rotate tokens monthly**
   ```bash
   # Delete old token
   rm token.json
   
   # Re-authenticate
   uv run python gmail_auth.py
   ```

3. **Use separate Gmail account**
   - Create dedicated account for AI Employee
   - Forward important emails
   - Limits exposure

4. **Review logs regularly**
   ```bash
   # Check for suspicious activity
   cat Logs/*.log | grep -i "error\|warning"
   ```

---

**Created**: 2026-03-17
**Version**: 2.0 - Silver Tier
**Status**: ✅ Complete & Tested
