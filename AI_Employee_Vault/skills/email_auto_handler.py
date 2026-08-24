#!/usr/bin/env python3
"""
Qwen Employee - FULLY AUTOMATIC Email Handler

When email arrives:
1. Gmail Watcher detects
2. Qwen generates AI response
3. Automatically sends email
4. No manual work needed!

Usage:
    python skills/email_auto_handler.py
"""
import sys
import time
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import os

load_dotenv()

# Configuration
VAULT_PATH = Path(__file__).parent.parent
NEEDS_ACTION = VAULT_PATH / 'Needs_Action' / 'Email'
APPROVED = VAULT_PATH / 'Approved'
DONE = VAULT_PATH / 'Done'
LOGS_PATH = VAULT_PATH / 'Logs' / 'email'
DASHBOARD = VAULT_PATH / 'Dashboard.md'
TOKEN_PATH = VAULT_PATH / 'token.json'
CREDENTIALS_PATH = VAULT_PATH.parent / 'credentials.json'

for folder in [NEEDS_ACTION, APPROVED, DONE, LOGS_PATH]:
    folder.mkdir(parents=True, exist_ok=True)


def log(message):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] {message}")


def update_dashboard(message):
    try:
        if not DASHBOARD.exists():
            return
        content = DASHBOARD.read_text(encoding='utf-8')
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        activity_line = f"- [{timestamp}] 📧 {message}"
        if '## Recent Activity' in content:
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if '## Recent Activity' in line:
                    lines.insert(i + 1, activity_line)
                    content = '\n'.join(lines)
                    break
        DASHBOARD.write_text(content, encoding='utf-8')
        log(f"📊 Dashboard updated")
    except Exception as e:
        log(f"⚠️  Dashboard update failed: {e}")


def generate_ai_response(email_content):
    """
    Generate AI response using Qwen-style reasoning.
    """
    content_lower = email_content.lower()
    
    # Greeting
    if any(word in content_lower for word in ['hello', 'hi', 'greeting', 'hal', 'kaise']):
        return """Walaikum Assalam!

Thank you for reaching out! I hope you're doing well.

How can I assist you today? Please feel free to share your requirements.

Best regards,
AI Employee"""

    # Thank you
    elif any(word in content_lower for word in ['thank', 'shukriya', 'thanks']):
        return """You're welcome!

I'm glad I could help. Please don't hesitate to reach out if you need anything else.

Best regards,
AI Employee"""

    # Meeting request
    elif any(word in content_lower for word in ['meeting', 'call', 'schedule']):
        return """Thank you for reaching out!

I'd be happy to schedule a meeting. Please let me know your availability for this week, and I'll confirm a time that works.

Looking forward to connecting!

Best regards,
AI Employee"""

    # Pricing inquiry
    elif any(word in content_lower for word in ['price', 'rate', 'cost', 'pricing', 'invoice']):
        return """Thank you for your inquiry!

I'd be happy to discuss pricing. Our rates vary based on project scope. Could you please share more details about your requirements?

I'll send you a detailed proposal once I understand your needs better.

Best regards,
AI Employee"""

    # General inquiry
    elif any(word in content_lower for word in ['interested', 'inquiry', 'information']):
        return """Thank you for your interest!

I'd be happy to provide more information. Our AI Employee system includes:
- Auto-email responses
- LinkedIn automation
- Task management
- 24/7 autonomous operation

Would you like to schedule a call to discuss your specific needs?

Best regards,
AI Employee"""

    # Default response
    else:
        return """Thank you for your email!

I've received your message and will review it carefully. I'll get back to you with a detailed response soon.

If this is urgent, please let me know.

Best regards,
AI Employee"""


def send_email(to, subject, body):
    """Send email via Gmail API."""
    log(f"📧 Sending email to: {to}")
    
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        from email.mime.text import MIMEText
        import base64
        
        # Load credentials
        import json
        with open(CREDENTIALS_PATH, 'r') as f:
            credentials = json.load(f)
        with open(TOKEN_PATH, 'r') as f:
            token = json.load(f)
        
        creds = Credentials(
            token=token.get('access_token') or token.get('token'),
            refresh_token=token.get('refresh_token'),
            token_uri=token.get('token_uri'),
            client_id=token.get('client_id'),
            client_secret=token.get('client_secret'),
            scopes=['https://www.googleapis.com/auth/gmail.send']
        )
        
        # Create message
        message = MIMEText(body, 'plain', 'utf-8')
        message['to'] = to
        message['subject'] = f"Re: {subject}"
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        # Send
        service = build('gmail', 'v1', credentials=creds)
        result = service.users().messages().send(userId='me', body={'raw': raw_message}).execute()
        
        log(f"✅ Email sent! Message ID: {result['id']}")
        return True, result
        
    except Exception as e:
        log(f"❌ Error sending email: {e}")
        return False, str(e)


def process_email_auto(email_file):
    """
    Process email automatically:
    1. Read email
    2. Generate AI response
    3. Send email
    4. Move to Done
    """
    log(f"\n📧 Processing: {email_file.name}")
    
    try:
        # Read email
        content = email_file.read_text(encoding='utf-8')
        
        # Parse metadata
        metadata = {}
        lines = content.split('\n')
        in_frontmatter = False
        
        for line in lines:
            if line.strip() == '---':
                in_frontmatter = not in_frontmatter
                continue
            if in_frontmatter and ':' in line:
                key, value = line.split(':', 1)
                metadata[key.strip()] = value.strip()
        
        # Extract email content
        email_body = ''
        in_content = False
        for line in lines:
            if '## Email Content' in line or '## Content' in line:
                in_content = True
                continue
            if in_content:
                if line.startswith('---'):
                    break
                email_body += line + '\n'
        
        # Get sender
        from_address = metadata.get('from', '')
        if '<' in from_address:
            import re
            match = re.search(r'<([^>]+)>', from_address)
            to_address = match.group(1) if match else from_address
        else:
            to_address = from_address
        
        subject = metadata.get('subject', 'No Subject')
        
        log(f"   From: {from_address}")
        log(f"   Subject: {subject}")
        
        # Generate AI response
        log("🤖 Generating AI response...")
        ai_response = generate_ai_response(email_body)
        log(f"✅ Response generated ({len(ai_response)} chars)")
        
        # Send email
        log("📧 Sending email...")
        success, result = send_email(to_address, subject, ai_response)
        
        if success:
            # Move to Done
            destination = DONE / email_file.name
            email_file.rename(destination)
            log(f"📁 Moved to Done: {destination.name}")
            
            # Update dashboard
            update_dashboard(f"Email AUTO-SENT to {to_address}")
            
            # Log success
            log_file = LOGS_PATH / f'email_log_{datetime.now().strftime("%Y-%m-%d")}.json'
            log_entry = {
                'timestamp': datetime.now().isoformat(),
                'file': email_file.name,
                'to': to_address,
                'subject': subject,
                'success': True
            }
            
            logs = []
            if log_file.exists():
                try:
                    with open(log_file, 'r') as f:
                        logs = json.load(f)
                except:
                    logs = []
            
            logs.append(log_entry)
            with open(log_file, 'w') as f:
                json.dump(logs, f, indent=2)
            
            log("\n" + "=" * 60)
            log("✅ FULLY AUTOMATIC EMAIL COMPLETE!")
            log("=" * 60)
            
            return True
        else:
            log(f"\n⚠️  Email send failed")
            return False
        
    except Exception as e:
        log(f"❌ Error processing email: {e}")
        return False


def check_and_process_emails():
    """Check Needs_Action/Email/ and process emails automatically."""
    try:
        email_files = list(NEEDS_ACTION.glob('EMAIL_*.md'))
        
        if not email_files:
            return
        
        log(f"📧 Found {len(email_files)} email(s) to process")
        
        for email_file in email_files:
            # Check if already processed
            content = email_file.read_text(encoding='utf-8')
            if 'auto_response: true' in content.lower():
                log(f"⏭️  Skipping (already processed): {email_file.name}")
                continue
            
            # Process email automatically
            process_email_auto(email_file)
    
    except Exception as e:
        log(f"❌ Error checking emails: {e}")


def main_loop():
    """Main autonomous loop."""
    log("=" * 60)
    log("🤖 QWEN EMPLOYEE - AUTO EMAIL HANDLER")
    log("=" * 60)
    log("📂 Vault: " + str(VAULT_PATH))
    log("⏰ Check interval: 1.5 minutes")
    log("🤖 Processing: FULLY AUTOMATIC (AI response + send)")
    log("📧 Credentials: " + ("✅" if TOKEN_PATH.exists() else "❌"))
    log("Press Ctrl+C to stop")
    log("=" * 60)
    
    if not TOKEN_PATH.exists():
        log("\n⚠️  WARNING: Gmail token not found!")
        log("   Run: uv run python gmail_auth.py")
    
    iteration = 0
    
    while True:
        try:
            iteration += 1
            log(f"\n🔄 Iteration {iteration} - Checking for emails...")
            
            # Check and process emails
            check_and_process_emails()
            
            # Wait 1.5 minutes
            log(f"\n⏳ Waiting 1.5 minutes...")
            for i in range(90, 0, -1):
                time.sleep(1)
                if i % 30 == 0:
                    log(f"   {i} seconds remaining...")
        
        except KeyboardInterrupt:
            log("\n\n⏹️  Stopped by user")
            break
        except Exception as e:
            log(f"❌ Error in loop: {e}")
            time.sleep(10)


if __name__ == '__main__':
    try:
        main_loop()
    except KeyboardInterrupt:
        print("\n\n⏹️  Stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
