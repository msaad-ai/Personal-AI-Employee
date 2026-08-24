# Email MCP Server - Complete Setup Guide

## Overview

The Email MCP Server automatically sends emails from your `/Approved/` folder via Gmail API.

**Workflow:**
```
1. Gmail receives email
   ↓
2. Gmail Watcher creates action file in Needs_Action/Email/
   ↓
3. You add response draft
   ↓
4. Move file to Approved/
   ↓
5. Orchestrator detects & calls MCP Server
   ↓
6. MCP Server sends email via Gmail API
   ↓
7. File moved to Done/
```

---

## Quick Setup (5 Minutes)

### Step 1: Install Node.js Dependencies

```bash
# Navigate to vault
cd AI_Employee_Vault

# Install required packages
npm install googleapis
```

### Step 2: Start Email MCP Server

```bash
# Start the MCP server
node email_mcp_server.js
```

**Expected output:**
```
============================================================
📧 EMAIL MCP SERVER
============================================================
Server running on http://localhost:3000
Credentials: ../credentials.json
Token: ./token.json

Endpoints:
  POST /send - Send email or process approved file
  GET  /health - Health check
============================================================
```

**Keep this terminal running!**

### Step 3: Test MCP Server

```bash
# In another terminal, test health endpoint
curl http://localhost:3000/health
```

**Expected response:**
```json
{"status":"ok","timestamp":"2026-03-20T..."}
```

---

## Complete Workflow Test

### 1. Create Test Email

Move an email from `Needs_Action/Email/` to `Approved/`:

```bash
# Check pending emails
ls Needs_Action/Email/

# Edit the file and add response draft
notepad Needs_Action/Email/EMAIL_*.md

# Move to Approved
move Needs_Action/Email\EMAIL_*.md Approved/
```

### 2. Watch Orchestrator Process

The orchestrator (if running) will:
1. Detect file in `Approved/`
2. Call MCP Server at `http://localhost:3000/send`
3. MCP sends email via Gmail API
4. File moved to `Done/`

**Logs will show:**
```
📧 Processing approved email: EMAIL_*.md
📡 Calling Email MCP Server at http://localhost:3000/send
✅ Email sent! Message ID: 19d08...
✅ Email sent and moved to Done: EMAIL_*.md
```

---

## Manual Testing

### Test 1: Direct Email Send

```bash
curl -X POST http://localhost:3000/send \
  -H "Content-Type: application/json" \
  -d "{\"to\":\"test@example.com\",\"subject\":\"Test Email\",\"body\":\"This is a test\"}"
```

**Expected response:**
```json
{
  "success": true,
  "messageId": "19d08...",
  "threadId": "19d08..."
}
```

### Test 2: Send from Approved File

```bash
curl -X POST http://localhost:3000/send \
  -H "Content-Type: application/json" \
  -d "{\"filePath\":\"C:/Users/kk/Desktop/Personal-AI-Employee/AI_Employee_Vault/Approved/EMAIL_*.md\"}"
```

---

## Run Both Servers (Orchestrator + MCP)

### Terminal 1: Email MCP Server

```bash
cd AI_Employee_Vault
node email_mcp_server.js
```

### Terminal 2: Orchestrator

```bash
cd AI_Employee_Vault
uv run python start_orchestrator.py
```

**Both should be running for automatic email sending!**

---

## Configuration

### Environment Variables

Create `.env` or set directly:

```bash
# MCP Server port
EMAIL_MCP_PORT=3000

# Paths (optional - defaults shown)
GMAIL_CREDENTIALS=../credentials.json
GMAIL_TOKEN_PATH=./token.json

# Orchestrator MCP URL
EMAIL_MCP_URL=http://localhost:3000/send
```

### Qwen Code MCP Configuration

For direct Qwen Code integration, create `~/.config/qwen-code/mcp.json`:

```json
{
  "servers": [
    {
      "name": "email",
      "command": "node",
      "args": ["C:/Users/kk/Desktop/Personal-AI-Employee/AI_Employee_Vault/email_mcp_server.js"],
      "env": {
        "GMAIL_CREDENTIALS": "C:/Users/kk/Desktop/Personal-AI-Employee/credentials.json",
        "GMAIL_TOKEN_PATH": "C:/Users/kk/Desktop/Personal-AI-Employee/AI_Employee_Vault/token.json"
      }
    }
  ]
}
```

---

## Troubleshooting

### Error: Cannot find module 'googleapis'

```bash
# Install the package
npm install googleapis
```

### Error: Gmail credentials not found

```bash
# Make sure credentials.json is in the right place
# C:\Users\kk\Desktop\Personal-AI-Employee\credentials.json

# And token.json exists
# AI_Employee_Vault\token.json

# If not, run authentication
uv run python gmail_auth.py
```

### Error: Connection refused

**Orchestrator can't connect to MCP Server:**
- Make sure MCP Server is running
- Check port 3000 is not blocked
- Verify EMAIL_MCP_URL in .env

### Email not sending

**Check:**
1. MCP Server is running (`node email_mcp_server.js`)
2. Orchestrator is running (`uv run python start_orchestrator.py`)
3. File is in `Approved/` folder (not `Needs_Action/`)
4. Response draft is added to the file

**View logs:**
```bash
cat Logs/orchestrator_*.log
cat Logs/GmailWatcher_*.log
```

---

## Security Notes

⚠️ **Important Security Practices:**

1. **Never expose MCP Server to internet** - It has no authentication!
2. **Run only on localhost** - Default is `http://localhost:3000`
3. **Keep credentials secure** - Don't share `credentials.json`
4. **Rotate tokens regularly** - Re-authenticate monthly
5. **Review sent emails** - Check logs for unexpected sends

---

## API Reference

### POST /send

Send email or process approved file.

**Request body (JSON):**

```json
{
  "to": "recipient@example.com",
  "subject": "Email Subject",
  "body": "Email body text",
  "html": "<p>HTML body</p>",  // Optional
  "filePath": "path/to/file.md" // Or use this for file-based sending
}
```

**Response:**

```json
{
  "success": true,
  "messageId": "19d08...",
  "threadId": "19d08..."
}
```

### GET /health

Check server health.

**Response:**

```json
{
  "status": "ok",
  "timestamp": "2026-03-20T03:50:00.000Z"
}
```

---

## Complete Example

### 1. Receive Email

```
From: client@example.com
Subject: Project Update Request
```

### 2. Gmail Watcher Creates File

`Needs_Action/Email/EMAIL_20260320_Project_Update.md`

### 3. Add Response Draft

Edit the file:

```markdown
## Response Draft

Dear Client,

Thank you for your inquiry. The project is on track...

Best regards,
Your Name
```

### 4. Move to Approved

```bash
move Needs_Action/Email/EMAIL_*.md Approved/
```

### 5. Automatic Send

Orchestrator detects and sends:

```
📧 Processing approved email: EMAIL_*.md
📡 Calling Email MCP Server
✅ Email sent! Message ID: 19d08...
✅ Moved to Done
```

---

## Next Steps

### Production Setup

For production use:

1. **Run as Windows Service**
   ```bash
   # Use NSSM or similar
   nssm install EmailMCP "node" "C:\path\to\email_mcp_server.js"
   nssm start EmailMCP
   ```

2. **Add Authentication**
   - Add API key validation
   - Use HTTPS
   - Restrict to specific IPs

3. **Monitor Logs**
   - Set up log rotation
   - Alert on failures
   - Track sent emails

### Advanced Features

- **Attachments**: Add support for file attachments
- **CC/BCC**: Support carbon copy
- **Templates**: Email template system
- **Retry Logic**: Automatic retry on failure
- **Rate Limiting**: Prevent Gmail API quota issues

---

**Created**: 2026-03-20
**Version**: 1.0
**Status**: ✅ Ready for Use
