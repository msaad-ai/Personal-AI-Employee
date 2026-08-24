# Qwen Code Skill - LinkedIn Post

Automatically post to LinkedIn using Qwen Code.

## Usage

```
/linkedin-post [topic or content idea]
```

## What This Skill Does

1. Generates professional LinkedIn post content
2. Saves to Scheduled folder
3. **Automatically posts via Qwen Code browser automation**
4. Tracks engagement metrics
5. Updates Dashboard

## Workflow

```
1. User: /linkedin-post Share AI automation tips
   ↓
2. Qwen generates content
   ↓
3. Saves to: Social_Media/LinkedIn/Scheduled/
   ↓
4. Qwen opens browser
   ↓
5. Logs into LinkedIn
   ↓
6. Posts content
   ↓
7. Returns success
   ↓
8. Moves to Posted/
```

## Example

```
/linkedin-post 5 tips for business automation
```

**Creates and posts:**
```markdown
5 Tips for Business Automation:

1. Start small with repetitive tasks
2. Choose tools that integrate well
3. Train your team properly
4. Monitor and optimize regularly
5. Keep human oversight

#Automation #Business #Productivity #AI
```

## Browser Automation

Qwen Code uses Playwright to:
- Open LinkedIn.com
- Login (if needed)
- Click "Start a post"
- Paste content
- Click "Post"
- Verify success

## Configuration

**LinkedIn Credentials** (in .env):
```
LINKEDIN_EMAIL=your_email@example.com
LINKEDIN_PASSWORD=your_password
```

**Browser Settings**:
- Headless: false (shows browser for security)
- Timeout: 60 seconds
- Wait for network idle: true

## Error Handling

| Error | Recovery |
|-------|----------|
| Login failed | Check credentials |
| Post button not found | Refresh page |
| Network error | Retry once |
| Session expired | Re-login |

## Security Notes

⚠️ **Important:**
- Never share LinkedIn credentials
- Use dedicated browser profile
- LinkedIn may detect automation
- Use at your own risk
- Consider manual posting for safety

## Output

**Success:**
```
✅ LinkedIn post published!
📊 Post URL: https://linkedin.com/posts/...
📁 Moved to: Social_Media/LinkedIn/Posted/
```

**Failure:**
```
❌ Posting failed: [error message]
📁 File remains in: Scheduled/
💡 Try manual posting
```

## Manual Fallback

If auto-post fails:
1. Copy generated content
2. Go to LinkedIn.com manually
3. Paste and post
4. Update file status

## Integration

Works with:
- `/review-vault` - Shows recent posts
- `/update-dashboard` - Updates metrics
- Orchestrator - Auto-schedules posts
