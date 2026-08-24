# 🚀 LINKEDIN AUTO-POSTER - RUNNING INSTRUCTIONS

**Complete guide for running the autonomous LinkedIn auto-poster**

---

## 📋 WHAT THIS SCRIPT DOES:

1. ✅ Checks `/Needs_Action/` every 5 minutes for business ideas
2. ✅ Generates professional LinkedIn posts (AI-powered)
3. ✅ Creates approval files in `/Pending_Approval/`
4. ✅ **Waits for your approval** (HITL safety)
5. ✅ Auto-posts when you move to `/Approved/`
6. ✅ Takes screenshots and logs everything
7. ✅ Updates Dashboard.md

---

## 🔧 STEP 1: INSTALL DEPENDENCIES

```bash
cd AI_Employee_Vault
uv pip install playwright python-dotenv
uv run playwright install chromium
```

---

## 🔧 STEP 2: SETUP CREDENTIALS

Edit `.env` file:

```bash
notepad .env
```

**Add your LinkedIn credentials:**

```
LINKEDIN_EMAIL=your_linkedin_email@example.com
LINKEDIN_PASSWORD=your_linkedin_password
```

**Save and close!**

⚠️ **SECURITY:** Never share your .env file!

---

## 🚀 STEP 3: RUN THE AUTO-POSTER

### **Option A: Direct Run (Testing)**

```bash
cd AI_Employee_Vault
uv run python skills/linkedin_full_autoposter.py
```

**Output:**
```
============================================================
🤖 QWEN EMPLOYEE - LINKEDIN AUTO-POSTER
============================================================
📂 Vault: C:\...\AI_Employee_Vault
⏰ Check interval: 5 minutes
🔒 HITL: Approval required before posting
Press Ctrl+C to stop
============================================================

🔄 Iteration 1 - Checking for new ideas...
📝 Found 1 idea(s)
🤖 Generating LinkedIn post for: Business Update
✅ Post generated (450 chars)
📄 Approval file created: LINKEDIN_POST_20260320_143022.md
📊 Dashboard updated: 📝 New LinkedIn post generated: Business Update
⏳ Waiting 5 minutes...
```

**Leave it running in a terminal!**

---

### **Option B: PM2 (Recommended for Production)**

**Install PM2:**

```bash
npm install -g pm2
```

**Start the auto-poster:**

```bash
cd AI_Employee_Vault
pm2 start skills/linkedin_full_autoposter.py --name "linkedin-autoposter" --interpreter python
```

**PM2 Commands:**

```bash
# Check status
pm2 status

# View logs
pm2 logs linkedin-autoposter

# Stop
pm2 stop linkedin-autoposter

# Restart
pm2 restart linkedin-autoposter

# Save to run on startup
pm2 save
pm2 startup
```

**Benefits of PM2:**
- ✅ Auto-restart on crash
- ✅ Run on system startup
- ✅ Log management
- ✅ Memory monitoring
- ✅ Easy stop/start

---

## 📝 STEP 4: CREATE LINKEDIN IDEA

Create a file in `/Needs_Action/`:

**Example:** `Needs_Action/LINKEDIN_IDEA_AI_LAUNCH.md`

```markdown
---
type: linkedin_idea
topic: AI Employee System Launch
priority: high
---

## Content

We just launched our AI Employee system!

Features:
- Auto-email responses
- LinkedIn automation
- Task management
- 24/7 operation

This is a major milestone for our company.

## Target Audience
Business owners, entrepreneurs, consultants

## Call to Action
Interested in learning more? Comment below!
```

---

## 🔄 STEP 5: AUTO-POSTER WORKFLOW

### **What Happens:**

```
1. You create LINKEDIN_IDEA_*.md in Needs_Action/
   ↓
2. Auto-poster detects (within 5 min)
   ↓
3. AI generates professional post
   ↓
4. Creates: Pending_Approval/LINKEDIN_POST_*.md
   ↓
5. Updates Dashboard.md
   ↓
6. WAITS for your approval (HITL)
   ↓
7. You review and move to Approved/
   ↓
8. Auto-poster detects (within 5 min)
   ↓
9. Opens browser, logs into LinkedIn
   ↓
10. Types and posts content
   ↓
11. Takes screenshot
   ↓
12. Moves file to Done/
   ↓
13. Updates Dashboard.md with success
```

---

## ✅ STEP 6: FIRST-TIME SESSION SETUP

### **Manual Login (Recommended):**

1. **Run the auto-poster:**
   ```bash
   uv run python skills/linkedin_full_autoposter.py
   ```

2. **Browser will open** to LinkedIn

3. **Manually login** to LinkedIn in the browser

4. **Script saves session** automatically to `.linkedin_session/state.json`

5. **Future runs** will use saved session (no need to login again)

### **Session Location:**
```
AI_Employee_Vault/.linkedin_session/state.json
```

⚠️ **Keep this file secure!** It contains your LinkedIn session.

---

## 📊 STEP 7: MONITORING

### **Check Logs:**

```bash
# PM2 logs
pm2 logs linkedin-autoposter

# Or view log files
type Logs\linkedin_posts\post_log_*.json
```

### **Check Screenshots:**

```bash
dir Logs\linkedin_posts\
```

### **Check Dashboard:**

```bash
type Dashboard.md
```

---

## 🎯 EXAMPLE WORKFLOW:

### **Complete Example:**

```bash
# 1. Start auto-poster (Terminal 1)
pm2 start skills/linkedin_full_autoposter.py --name "linkedin-autoposter"

# 2. Create idea (Terminal 2)
notepad Needs_Action\LINKEDIN_IDEA_PRODUCT_LAUNCH.md

# Add content:
# ---
# type: linkedin_idea
# topic: New Product Launch
# ---
# ## Content
# Excited to announce our new AI Employee system!
# Features include auto-email, LinkedIn automation, and more.

# 3. Wait 5 minutes
# Auto-poster will detect and create approval file

# 4. Check approval file
notepad Pending_Approval\LINKEDIN_POST_*.md

# 5. Review and approve
move Pending_Approval\LINKEDIN_POST_*.md Approved\

# 6. Wait 5 minutes
# Auto-poster will post to LinkedIn!

# 7. Check results
dir Logs\linkedin_posts\
type Dashboard.md
```

---

## 🔒 SAFETY RULES:

### **Strictly Enforced:**

1. ✅ **No post without approval** - File must be in Approved/
2. ✅ **Session saved securely** - `.linkedin_session/` folder
3. ✅ **Random delays** - 3-8 seconds between actions (human-like)
4. ✅ **Screenshots logged** - Proof of every post
5. ✅ **Dashboard updated** - Full audit trail

### **Never Happens:**

- ❌ Auto-posting without approval
- ❌ Posting from unverified content
- ❌ Skipping screenshot logging
- ❌ Session shared or exposed

---

## 🔧 TROUBLESHOOTING:

### **Error: Playwright not installed**

```bash
uv run playwright install chromium
```

### **Error: Credentials not found**

```bash
# Check .env file
notepad .env

# Verify credentials are set:
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password
```

### **Error: Login failed**

```bash
# Delete saved session
rmdir /s /q .linkedin_session

# Run again and login manually
uv run python skills/linkedin_full_autoposter.py
```

### **Error: Post button not found**

LinkedIn UI may have changed. Try:
1. Manual login first
2. Check for CAPTCHA
3. Try manual posting as fallback

---

## 📁 FILE STRUCTURE:

```
AI_Employee_Vault/
├── skills/
│   └── linkedin_full_autoposter.py ⭐ Main script
├── Needs_Action/
│   └── LINKEDIN_IDEA_*.md ← Create ideas here
├── Pending_Approval/
│   └── LINKEDIN_POST_*.md ← Auto-generated posts
├── Approved/
│   └── *.md ← Move here to approve
├── Done/
│   └── *.md ← Completed posts
├── Logs/linkedin_posts/
│   ├── post_before_*.png ← Screenshots
│   ├── post_after_*.png
│   └── post_log_*.json ← Activity logs
├── .linkedin_session/
│   └── state.json ← Saved session
└── Dashboard.md ← Updated automatically
```

---

## 🎉 QUICK START SUMMARY:

```bash
# 1. Install dependencies
uv pip install playwright
uv run playwright install chromium

# 2. Setup credentials
notepad .env
# Add: LINKEDIN_EMAIL=... and LINKEDIN_PASSWORD=...

# 3. Start auto-poster
pm2 start skills/linkedin_full_autoposter.py --name "linkedin-autoposter"

# 4. Create ideas
notepad Needs_Action\LINKEDIN_IDEA_*.md

# 5. Review and approve
move Pending_Approval\*.md Approved\

# 6. Check results
type Dashboard.md
dir Logs\linkedin_posts\
```

**That's it!** 🚀✅

---

**Last Updated**: 2026-03-20
**Status**: ✅ READY FOR PRODUCTION
**HITL**: ✅ Approval Required
**Session**: ✅ Persistent
