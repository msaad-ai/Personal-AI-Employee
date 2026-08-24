# Email Triage Skill

Read, categorize, and draft responses to emails from Gmail.

## Usage

```
/email-triage
```

## What This Skill Does

1. Connects to Gmail API (read-only by default)
2. Fetches unread emails from inbox
3. Categorizes by priority and type
4. Creates action files in `/Needs_Action/Email/`
5. Drafts responses for review
6. Flags urgent items for immediate attention

## Email Categories

| Category | Criteria | Action |
|----------|----------|--------|
| **Urgent** | Keywords: urgent, asap, emergency | Immediate attention |
| **Client** | From known clients/customers | Priority response |
| **Invoice/Payment** | Keywords: invoice, payment, billing | Finance workflow |
| **Meeting** | Keywords: meeting, schedule, calendar | Calendar integration |
| **Newsletter** | Bulk emails, subscriptions | Archive or unsubscribe |
| **Spam** | Suspicious senders/content | Flag for review |

## Action File Template

```markdown
---
type: email
from: sender@email.com
subject: Email Subject Line
received: 2026-03-17T10:30:00
priority: high
category: client
status: pending
---

## Email Content

Full email body text...

## Attachments
- filename.pdf (if any)

## Suggested Response

Draft response for review...

## Actions Required
- [ ] Review email
- [ ] Approve draft response
- [ ] Send reply
- [ ] Archive after sending

## Metadata
- Gmail ID: message_id
- Thread: thread_id
- Labels: important, unread
```

## Priority Rules

**High Priority (respond within 4 hours):**
- From VIP contacts (CEO, key clients)
- Contains "urgent", "asap", "emergency"
- Payment/invoice related
- Meeting requests within 48 hours

**Medium Priority (respond within 24 hours):**
- Regular client emails
- General business inquiries
- Team communications

**Low Priority (respond within 48 hours):**
- Informational emails
- Newsletter subscriptions
- Non-urgent updates

## Draft Response Guidelines

**Tone:** Professional, concise, helpful

**Structure:**
1. Acknowledge receipt
2. Address main points
3. Provide requested information
4. Clear next steps
5. Professional sign-off

**Example:**
```
Dear [Name],

Thank you for your email regarding [topic].

[Address their main point/concern]

[Provide information/next steps]

Please let me know if you have any questions.

Best regards,
[Your Name]
```

## Approval Workflow

1. Skill creates draft in `/Needs_Action/Email/`
2. Human reviews draft
3. Move to `/Approved/` to send
4. Email MCP sends the response
5. File moves to `/Done/`

## Gmail Integration Setup

Required:
- Google Cloud Project
- Gmail API enabled
- OAuth 2.0 credentials
- Token file stored securely

Environment variables:
```
GMAIL_CLIENT_ID=your_client_id
GMAIL_CLIENT_SECRET=your_client_secret
GMAIL_TOKEN_PATH=/secure/path/token.json
```

## Security Considerations

- **Read-only by default** - Cannot send without approval
- **Credentials in .env** - Never commit to vault
- **Audit logging** - All emails logged
- **HITL required** - Human must approve sends
- **Rate limiting** - Max 10 emails/hour

## Error Handling

| Error | Recovery |
|-------|----------|
| API quota exceeded | Wait and retry |
| Authentication failed | Refresh token |
| Network timeout | Exponential backoff |
| Invalid email format | Flag for manual review |

## Integration

Works with:
- `/review-vault` - Shows pending emails
- `/process-tasks` - Processes email tasks
- `/create-plan` - Complex email workflows
- Email MCP Server - For sending emails

## Metrics to Track

- Emails processed per day
- Average response time
- Emails requiring approval
- Spam detection accuracy
