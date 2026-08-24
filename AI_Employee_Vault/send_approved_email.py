#!/usr/bin/env python3
"""
Simple Email Sender for AI Employee

Sends approved emails via Gmail API

Usage:
    python send_approved_email.py [email_file.md]
    
If no file specified, sends first file in Approved/ folder
"""
import sys
import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Configuration
VAULT_PATH = Path(__file__).parent
TOKEN_PATH = VAULT_PATH / 'token.json'
CREDENTIALS_PATH = VAULT_PATH.parent / 'credentials.json'
APPROVED_PATH = VAULT_PATH / 'Approved'


def load_credentials():
    """Load Gmail OAuth2 credentials and token."""
    with open(CREDENTIALS_PATH, 'r') as f:
        credentials = json.load(f)
    
    with open(TOKEN_PATH, 'r') as f:
        token = json.load(f)
    
    creds = Credentials(
        token=token.get('token'),
        refresh_token=token.get('refresh_token'),
        token_uri=token.get('token_uri'),
        client_id=token.get('client_id'),
        client_secret=token.get('client_secret'),
        scopes=['https://www.googleapis.com/auth/gmail.send']
    )
    
    return creds


def parse_email_file(filepath):
    """Parse approved email markdown file."""
    content = filepath.read_text(encoding='utf-8')
    
    # Parse frontmatter
    metadata = {}
    lines = content.split('\n')
    in_frontmatter = False
    body_start = 0
    
    for i, line in enumerate(lines):
        if line.strip() == '---':
            if not in_frontmatter:
                in_frontmatter = True
                continue
            else:
                body_start = i + 1
                break
        
        if in_frontmatter and ':' in line:
            colon_idx = line.index(':')
            key = line[:colon_idx].strip()
            value = line[colon_idx + 1:].strip()
            metadata[key] = value
    
    # Extract response draft
    draft_body = ''
    in_draft = False
    
    for i in range(body_start, len(lines)):
        line = lines[i]
        if '## Response Draft' in line:
            in_draft = True
            continue
        
        if in_draft:
            if line.startswith('---'):
                break
            if '*Draft your response here*' in line:
                continue
            if line.strip():
                draft_body += line + '\n'
    
    # Parse "from" field (original sender) - THIS is who we reply to!
    from_address = metadata.get('from', '')
    if '<' in from_address:
        import re
        match = re.search(r'<([^>]+)>', from_address)
        to_address = match.group(1) if match else from_address
    else:
        to_address = from_address

    # Also get the original "to" field (for reference)
    original_to = metadata.get('to', '')

    return {
        'to': to_address.strip(),  # Send to ORIGINAL SENDER
        'original_to': original_to.strip(),  # You were the recipient
        'subject': metadata.get('subject', 'No Subject'),
        'body': draft_body.strip(),
        'gmail_id': metadata.get('gmail_id', ''),
        'from': from_address,  # Original sender
    }


def create_message(to, subject, body):
    """Create RFC 2822 email message."""
    message = f"""To: {to}
Subject: {subject}
MIME-Version: 1.0
Content-Type: text/plain; charset="UTF-8"

{body}
"""
    # Base64 encode and make URL-safe
    import base64
    encoded = base64.urlsafe_b64encode(message.encode('utf-8')).decode('utf-8')
    return {'raw': encoded}


def send_email(to, subject, body):
    """Send email via Gmail API."""
    print(f"\n📧 Sending email...")
    print(f"   To: {to}")
    print(f"   Subject: {subject}")
    print(f"   Body: {body[:100]}...")
    
    creds = load_credentials()
    service = build('gmail', 'v1', credentials=creds)
    
    message = create_message(to, subject, body)
    
    result = service.users().messages().send(userId='me', body=message).execute()
    
    print(f"\n✅ Email sent successfully!")
    print(f"   Message ID: {result['id']}")
    print(f"   Thread ID: {result['threadId']}")
    
    return result


def main():
    """Main function."""
    print("=" * 60)
    print("📧 AI EMPLOYEE - EMAIL SENDER")
    print("=" * 60)
    
    # Get email file
    if len(sys.argv) > 1:
        email_file = Path(sys.argv[1])
    else:
        # Find first approved email
        approved_files = list(APPROVED_PATH.glob('*.md'))
        if not approved_files:
            print("\n❌ No approved emails found!")
            print(f"   Check: {APPROVED_PATH}")
            sys.exit(1)
        
        email_file = approved_files[0]
    
    print(f"\n📄 Processing: {email_file.name}")
    
    # Check file exists
    if not email_file.exists():
        print(f"\n❌ File not found: {email_file}")
        sys.exit(1)
    
    # Parse email
    email = parse_email_file(email_file)
    
    print(f"\n📋 Email details:")
    print(f"   Replying to: {email['from']}")
    print(f"   Original To: {email['original_to']} (You)")
    print(f"   Subject: {email['subject']}")
    print(f"   Body length: {len(email['body'])} chars")

    # Validate
    if not email['to']:
        print("\n❌ Error: No sender email address!")
        print("   Cannot reply - original sender not found.")
        sys.exit(1)

    if not email['body']:
        print("\n❌ Error: No response draft found!")
        print("   Add your response in the 'Response Draft' section.")
        sys.exit(1)

    # Send - REPLY TO ORIGINAL SENDER
    try:
        print(f"\n📧 Sending REPLY to: {email['to']}")
        result = send_email(email['to'], f"Re: {email['subject']}", email['body'])

        print(f"\n✅ Success! Check your Gmail Sent folder:")
        print(f"   https://mail.google.com/mail/u/0/#sent")

        # Move to Done
        done_path = VAULT_PATH / 'Done' / email_file.name
        email_file.rename(done_path)
        print(f"\n📁 Moved to: {done_path}")

    except Exception as e:
        print(f"\n❌ Error sending email: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
