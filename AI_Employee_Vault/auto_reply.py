#!/usr/bin/env python3
"""
AI Auto-Reply for AI Employee

Automatically generates and sends email replies using AI.

Usage:
    python auto_reply.py [email_file.md]
    
If no file specified, processes first email in Needs_Action/Email/
"""
import sys
import subprocess
from pathlib import Path

# Configuration
VAULT_PATH = Path(__file__).parent
NEEDS_ACTION = VAULT_PATH / 'Needs_Action' / 'Email'
APPROVED = VAULT_PATH / 'Approved'


def get_email_content(filepath):
    """Extract email content from file."""
    content = filepath.read_text(encoding='utf-8')
    
    # Parse frontmatter
    metadata = {}
    lines = content.split('\n')
    in_frontmatter = False
    
    for line in lines:
        if line.strip() == '---':
            in_frontmatter = not in_frontmatter
            continue
        
        if in_frontmatter and ':' in line:
            colon_idx = line.index(':')
            key = line[:colon_idx].strip()
            value = line[colon_idx + 1:].strip()
            metadata[key] = value
    
    # Extract email content
    email_body = ''
    in_content = False
    
    for line in lines:
        if '## Email Content' in line:
            in_content = True
            continue
        
        if in_content:
            if line.startswith('---'):
                break
            email_body += line + '\n'
    
    return {
        'from': metadata.get('from', ''),
        'subject': metadata.get('subject', ''),
        'body': email_body.strip(),
        'filepath': filepath,
    }


def generate_ai_response(email_data):
    """
    Generate AI response using Qwen Code.
    
    Returns the generated response text.
    """
    print(f"\n🤖 Generating AI response...")
    print(f"   From: {email_data['from']}")
    print(f"   Subject: {email_data['subject']}")
    
    # Create prompt for Qwen Code
    prompt = f"""
You are an AI Email Assistant. Generate a professional email response based on this incoming email:

**From:** {email_data['from']}
**Subject:** {email_data['subject']}

**Email Content:**
{email_data['body']}

**Instructions:**
- Write a professional, friendly response
- Keep it concise (3-5 sentences)
- If it's a greeting, respond warmly
- If it's a question, provide helpful information
- If it requires action, acknowledge and propose next steps
- Sign off with "Best regards, AI Employee"

**Generate ONLY the response body (no subject line, no explanations):**
"""
    
    try:
        # Call Qwen Code to generate response
        result = subprocess.run(
            ['qwen', prompt],
            capture_output=True,
            text=True,
            timeout=60,
            cwd=str(VAULT_PATH)
        )
        
        if result.returncode == 0:
            response = result.stdout.strip()
            print(f"   ✅ Response generated ({len(response)} chars)")
            return response
        else:
            print(f"   ⚠️  Qwen Code failed, using template response")
            return generate_template_response(email_data)
            
    except subprocess.TimeoutExpired:
        print(f"   ⚠️  AI timeout, using template response")
        return generate_template_response(email_data)
    except FileNotFoundError:
        print(f"   ⚠️  Qwen Code not found, using template response")
        return generate_template_response(email_data)
    except Exception as e:
        print(f"   ⚠️  Error: {e}, using template response")
        return generate_template_response(email_data)


def generate_template_response(email_data):
    """Generate simple template-based response."""
    body_lower = email_data['body'].lower()
    
    # Detect email type and respond accordingly
    if any(word in body_lower for word in ['hello', 'hi', 'greeting', 'hal', 'kaise']):
        return """Walaikum Assalam!

Main theek hoon, shukr hai. Aap sunayen, kaise hain?

Kya main aapki koi madad kar sakta hoon?

Best regards,
AI Employee"""

    elif any(word in body_lower for word in ['thank', 'shukriya', 'thanks']):
        return """You're welcome!

I'm glad I could help. Please don't hesitate to reach out if you need anything else.

Best regards,
AI Employee"""

    elif any(word in body_lower for word in ['meeting', 'call', 'schedule']):
        return """Thank you for reaching out!

I'd be happy to schedule a meeting. Please let me know your availability for this week, and I'll confirm a time that works.

Looking forward to connecting!

Best regards,
AI Employee"""

    elif any(word in body_lower for word in ['price', 'rate', 'cost', 'pricing']):
        return """Thank you for your interest in our services!

I'd be happy to discuss pricing. Our rates vary based on project scope. Could you please share more details about your requirements?

I'll send you a detailed proposal once I understand your needs better.

Best regards,
AI Employee"""

    else:
        return """Thank you for your email!

I've received your message and will review it carefully. I'll get back to you with a detailed response soon.

If this is urgent, please let me know.

Best regards,
AI Employee"""


def add_response_to_file(filepath, response):
    """Add AI-generated response to email file."""
    content = filepath.read_text(encoding='utf-8')
    
    # Replace placeholder with actual response
    content = content.replace(
        '*Draft your response here...*',
        response
    )
    
    # Update status
    content = content.replace('status: unread', 'status: ready_to_send')
    
    # Add AI note
    if '## Processing Notes' in content:
        content = content.replace(
            '## Processing Notes',
            '## Processing Notes\n\n- [x] AI response generated\n- [x] Ready to send\n'
        )
    
    filepath.write_text(content, encoding='utf-8')
    print(f"   ✅ Response added to file")


def main():
    """Main function."""
    print("=" * 60)
    print("🤖 AI AUTO-REPLY - EMAIL SENDER")
    print("=" * 60)
    
    # Get email file
    if len(sys.argv) > 1:
        email_file = Path(sys.argv[1])
    else:
        # Find first unread email
        email_files = list(NEEDS_ACTION.glob('*.md'))
        if not email_files:
            print("\n❌ No new emails in Needs_Action/Email/")
            print("   Gmail Watcher will auto-detect new emails")
            sys.exit(0)
        
        email_file = email_files[0]
    
    print(f"\n📄 Processing: {email_file.name}")
    
    # Check file exists
    if not email_file.exists():
        print(f"\n❌ File not found: {email_file}")
        sys.exit(1)
    
    # Get email content
    email = get_email_content(email_file)
    
    print(f"\n📧 Email from: {email['from']}")
    print(f"   Subject: {email['subject']}")
    print(f"   Preview: {email['body'][:100]}...")
    
    # Generate AI response
    response = generate_ai_response(email)
    
    print(f"\n📝 Generated Response:")
    print("-" * 60)
    print(response[:300] + "..." if len(response) > 300 else response)
    print("-" * 60)
    
    # Add response to file
    add_response_to_file(email_file, response)
    
    # Move to Approved
    approved_file = APPROVED / email_file.name
    email_file.rename(approved_file)
    print(f"\n📁 Moved to: {approved_file}")
    
    # Send email
    print(f"\n📧 Sending email...")
    
    # Find send_approved_email.py
    send_script = VAULT_PATH / 'send_approved_email.py'
    
    if not send_script.exists():
        print(f"❌ Send script not found: {send_script}")
        sys.exit(1)
    
    # Run with uv to ensure dependencies
    result = subprocess.run(
        ['uv', 'run', 'python', 'send_approved_email.py', str(approved_file)],
        cwd=str(VAULT_PATH),
        capture_output=True,
        text=True,
        timeout=60
    )
    
    if result.returncode == 0 and 'Email sent successfully' in result.stdout:
        print(f"\n✅ Email sent successfully!")
        for line in result.stdout.split('\n'):
            if 'Message ID' in line:
                print(f"   {line.strip()}")
    else:
        print(f"\n⚠️  Email send may have failed")
        print(f"   File moved to Approved/ for manual send")
        print(f"   Run: uv run python send_approved_email.py")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Auto-reply cancelled")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
