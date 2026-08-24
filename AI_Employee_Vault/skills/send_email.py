#!/usr/bin/env python3
"""
Reliable Email Sender for Qwen Employee

Sends emails via Gmail API with proper HITL approval.

Usage:
    python skills/send_email.py [approved_file.md]
"""
import sys
import json
from pathlib import Path

# Configuration
VAULT_PATH = Path(__file__).parent.parent
CREDENTIALS_PATH = VAULT_PATH.parent / 'credentials.json'
TOKEN_PATH = VAULT_PATH / 'token.json'
APPROVED_PATH = VAULT_PATH / 'Approved'
DONE_PATH = VAULT_PATH / 'Done'
LOGS_PATH = VAULT_PATH / 'Logs'


def load_credentials():
    """Load Gmail OAuth2 credentials."""
    print(f"📂 Loading credentials from: {CREDENTIALS_PATH}")
    
    if not CREDENTIALS_PATH.exists():
        print("❌ credentials.json not found!")
        print("   Run: uv run python gmail_auth.py")
        return None
    
    with open(CREDENTIALS_PATH, 'r') as f:
        credentials = json.load(f)
    
    if not TOKEN_PATH.exists():
        print("❌ token.json not found!")
        print("   Run: uv run python gmail_auth.py")
        return None
    
    with open(TOKEN_PATH, 'r') as f:
        token = json.load(f)
    
    from google.oauth2.credentials import Credentials
    
    creds = Credentials(
        token=token.get('access_token') or token.get('token'),
        refresh_token=token.get('refresh_token'),
        token_uri=token.get('token_uri'),
        client_id=token.get('client_id'),
        client_secret=token.get('client_secret'),
        scopes=['https://www.googleapis.com/auth/gmail.send']
    )
    
    print("✅ Credentials loaded")
    return creds


def parse_email_file(filepath):
    """Parse approved email file."""
    content = filepath.read_text(encoding='utf-8')
    
    metadata = {}
    lines = content.split('\n')
    in_frontmatter = False
    
    for line in lines:
        if line.strip() == '---':
            in_frontmatter = not in_frontmatter
            continue
        if in_frontmatter and ':' in line:
            colon_idx = line.index(':')
            metadata[line[:colon_idx].strip()] = line[colon_idx + 1:].strip()
    
    draft_body = ''
    in_draft = False
    for line in lines:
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
    
    from_address = metadata.get('from', '')
    if '<' in from_address:
        import re
        match = re.search(r'<([^>]+)>', from_address)
        to_address = match.group(1) if match else from_address
    else:
        to_address = from_address
    
    return {
        'to': to_address.strip(),
        'subject': metadata.get('subject', 'No Subject'),
        'body': draft_body.strip(),
        'filepath': filepath,
    }


def send_email(to, subject, body, creds):
    """Send email via Gmail API."""
    print(f"\n📧 Sending email...")
    print(f"   To: {to}")
    print(f"   Subject: {subject}")
    
    from googleapiclient.discovery import build
    from email.mime.text import MIMEText
    import base64
    
    message = MIMEText(body, 'plain', 'utf-8')
    message['to'] = to
    message['subject'] = subject
    
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
    
    service = build('gmail', 'v1', credentials=creds)
    result = service.users().messages().send(userId='me', body={'raw': raw_message}).execute()
    
    print(f"✅ Email sent! Message ID: {result['id']}")
    return True, result


def main():
    print("=" * 60)
    print("📧 QWEN EMPLOYEE - EMAIL SENDER")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        email_file = Path(sys.argv[1])
    else:
        approved_files = [f for f in APPROVED_PATH.glob('*.md') 
                         if 'type: email' in f.read_text().lower()]
        if not approved_files:
            print("\n❌ No approved emails found!")
            sys.exit(0)
        email_file = approved_files[0]
    
    creds = load_credentials()
    if not creds:
        sys.exit(1)
    
    email_data = parse_email_file(email_file)
    print(f"\n📋 To: {email_data['to']}")
    print(f"   Subject: {email_data['subject']}")
    
    if not email_data['body'] or '*Draft your response here*' in email_data['body']:
        print("\n❌ No response draft! Add response before sending.")
        sys.exit(1)
    
    success, result = send_email(email_data['to'], email_data['subject'], 
                                  email_data['body'], creds)
    
    if success:
        email_file.rename(DONE_PATH / email_file.name)
        print(f"📁 Moved to Done/")
        print("\n✅ EMAIL SENT!")
    else:
        print("\n❌ FAILED")
        sys.exit(1)


if __name__ == '__main__':
    main()
