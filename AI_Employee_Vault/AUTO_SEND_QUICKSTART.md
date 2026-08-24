# 🚀 Email Auto-Send - Quick Start

## Want emails to send automatically when you move them to Approved/?

Follow these steps:

---

## Step 1: Install Node.js (if not installed)

Download from: https://nodejs.org/

**Check if installed:**
```bash
node --version
```

---

## Step 2: Install Email MCP Dependencies

```bash
cd AI_Employee_Vault
npm install googleapis
```

**Wait for installation to complete** (takes ~1 minute)

---

## Step 3: Start Email MCP Server

**Option A: Use the batch file (Windows)**
```bash
# Double-click this file:
start_email_mcp.bat

# Or run:
start_email_mcp.bat
```

**Option B: Run manually**
```bash
node email_mcp_server.js
```

**You should see:**
```
============================================================
📧 EMAIL MCP SERVER
============================================================
Server running on http://localhost:3000
...
```

**✅ Keep this terminal running!**

---

## Step 4: Start Orchestrator

**In a NEW terminal:**
```bash
cd AI_Employee_Vault
uv run python start_orchestrator.py
```

**You should see:**
```
============================================================
🤖 AI EMPLOYEE ORCHESTRATOR - SILVER TIER
============================================================
📧 Gmail Watcher: Ready
💼 LinkedIn Watcher: Ready
📁 File Watcher: Ready
...
```

**✅ Keep this terminal running too!**

---

## Step 5: Test Auto-Send

### 5.1: Check Pending Emails

```bash
ls Needs_Action/Email/
```

You should see files like:
```
EMAIL_20260320_034438_Security alert.md
EMAIL_20260320_035040_Usama accepted.md
```

### 5.2: Add Response Draft

Edit one file and add a response draft:

```bash
notepad Needs_Action/Email/EMAIL_*.md
```

Add this in the "Response Draft" section:

```
Dear Recipient,

This is a test email to verify auto-send is working.

Best regards,
Your Name
```

Save and close.

### 5.3: Move to Approved

```bash
move Needs_Action/Email/EMAIL_*.md Approved/
```

### 5.4: Watch It Send!

**Check both terminals:**

**Orchestrator will show:**
```
📧 Processing approved email: EMAIL_*.md
📡 Calling Email MCP Server at http://localhost:3000/send
✅ Email sent! Message ID: 19d08...
✅ Email sent and moved to Done: EMAIL_*.md
```

**MCP Server will show:**
```
📧 Sending email to: recipient@example.com
   Subject: Test Email
✅ Email sent successfully!
   Message ID: 19d08...
```

### 5.5: Verify Email Sent

**Check your Gmail Sent folder:**
https://mail.google.com/mail/u/0/#sent

You should see the email there! ✅

---

## Troubleshooting

### ❌ "Cannot find module 'googleapis'"

```bash
# Install the package
npm install googleapis
```

### ❌ "Gmail credentials not found"

Make sure:
1. `credentials.json` is at: `C:\Users\kk\Desktop\Personal-AI-Employee\credentials.json`
2. `token.json` exists at: `AI_Employee_Vault\token.json`

If not, run:
```bash
uv run python gmail_auth.py
```

### ❌ "Connection refused"

**MCP Server not running!**

Start it:
```bash
node email_mcp_server.js
```

### ❌ Email not sending

**Check:**
1. ✅ MCP Server is running (terminal 1)
2. ✅ Orchestrator is running (terminal 2)
3. ✅ File is in `Approved/` (not `Needs_Action/`)
4. ✅ Response draft is added

**View logs:**
```bash
type Logs\orchestrator_*.log
```

---

## Daily Workflow

### Morning: Start Servers

**Terminal 1:**
```bash
cd AI_Employee_Vault
start_email_mcp.bat
```

**Terminal 2:**
```bash
cd AI_Employee_Vault
uv run python start_orchestrator.py
```

### Throughout Day

1. **Gmail Watcher** auto-detects new emails
2. **You** review and add response drafts
3. **You** move to `Approved/`
4. **Orchestrator** auto-sends via MCP
5. **Files** moved to `Done/`

### Evening: Check Logs

```bash
type Logs\orchestrator_*.log
```

---

## Summary

| Component | Command | Status |
|-----------|---------|--------|
| **Email MCP Server** | `node email_mcp_server.js` | Must be running |
| **Orchestrator** | `uv run python start_orchestrator.py` | Must be running |
| **Gmail Watcher** | Auto-started by orchestrator | ✅ |

**Both servers must run at the same time for auto-send!**

---

## Quick Commands

```bash
# Start MCP Server
node email_mcp_server.js

# Start Orchestrator
uv run python start_orchestrator.py

# Check emails pending
ls Needs_Action/Email/

# Check approved (waiting to send)
ls Approved/

# Check sent
ls Done/

# View logs
type Logs\*.log
```

---

**That's it!** Your emails will now send automatically! 📧✅

**Questions?** See `EMAIL_MCP_SETUP.md` for detailed documentation.
