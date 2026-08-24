#!/usr/bin/env python3
"""
Qwen Employee - PRACTICAL LinkedIn Poster

Most reliable approach:
- Auto-copies to clipboard
- Opens LinkedIn
- Shows clear instructions
- You paste and post (10 seconds!)

Usage:
    python skills/linkedin_poster_practical.py
"""
import sys
import time
import json
import webbrowser
from pathlib import Path
from datetime import datetime
import pyperclip  # Clipboard
from dotenv import load_dotenv
import os

load_dotenv()

# Configuration
VAULT_PATH = Path(__file__).parent.parent
APPROVED = VAULT_PATH / 'Approved'
DONE = VAULT_PATH / 'Done'
LOGS_PATH = VAULT_PATH / 'Logs' / 'linkedin'
DASHBOARD = VAULT_PATH / 'Dashboard.md'

for folder in [APPROVED, DONE, LOGS_PATH]:
    folder.mkdir(parents=True, exist_ok=True)

LINKEDIN_EMAIL = os.getenv('LINKEDIN_EMAIL', '')
LINKEDIN_PASSWORD = os.getenv('LINKEDIN_PASSWORD', '')


def log(message):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] {message}")


def update_dashboard(message):
    try:
        if not DASHBOARD.exists():
            return
        content = DASHBOARD.read_text(encoding='utf-8')
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        activity_line = f"- [{timestamp}] 📬 {message}"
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


def parse_linkedin_post(filepath):
    """Parse LinkedIn post from approved file."""
    content = filepath.read_text(encoding='utf-8')
    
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
    
    post_body = ''
    in_post = False
    for line in lines:
        if '## Post Content' in line:
            in_post = True
            continue
        if in_post:
            if line.startswith('---') or line.startswith('## '):
                break
            post_body += line + '\n'
    
    return {
        'topic': metadata.get('topic', 'General'),
        'body': post_body.strip(),
        'filepath': filepath,
    }


def practical_linkedin_post(content):
    """
    PRACTICAL approach - Auto-copy to clipboard, you paste!
    Most reliable method.
    """
    log("🔗 Starting LinkedIn post...")
    
    # Step 1: Copy to clipboard
    log("📋 Copying to clipboard...")
    pyperclip.copy(content)
    log(f"✅ Content copied to clipboard! ({len(content)} chars)")
    
    # Step 2: Open LinkedIn
    log("🌐 Opening LinkedIn...")
    webbrowser.open('https://www.linkedin.com/feed/')
    
    # Step 3: Show instructions
    print("\n" + "=" * 80)
    print("🚀 QUICK POSTING (10 SECONDS!)")
    print("=" * 80)
    print("""
LinkedIn is opening in your browser...

SIMPLE STEPS:
1. Click "Start a post" button
2. Press Ctrl+V (paste from clipboard)
3. Click "Post"
4. Type 'y' below

That's it! Takes 10 seconds!
""")
    print("=" * 80)
    
    # Wait for confirmation
    start_time = time.time()
    while True:
        elapsed = time.time() - start_time
        confirm = input(f"\nDid you post? (y/n) [{elapsed:.0f}s]: ").strip().lower()
        if confirm in ['y', 'yes']:
            return True
        elif confirm in ['n', 'no']:
            log("⚠️  Posting cancelled")
            return False
        # If no input, keep waiting


def process_approved_posts():
    """Process approved posts."""
    try:
        approved_files = [f for f in APPROVED.glob('*.md') 
                         if f.exists() and 'type: social_media' in f.read_text().lower()
                         and 'platform: linkedin' in f.read_text().lower()]
        
        if not approved_files:
            return
        
        log(f"💼 Found {len(approved_files)} approved post(s)")
        
        for approved_file in approved_files:
            post_data = parse_linkedin_post(approved_file)
            
            if not post_data['body']:
                log(f"⚠️  No content in {approved_file.name}")
                continue
            
            log(f"\n📝 Posting: {post_data['topic']}")
            log("=" * 60)
            
            # Practical posting
            success = practical_linkedin_post(post_data['body'])
            
            if success:
                # Move to Done
                destination = DONE / approved_file.name
                approved_file.rename(destination)
                log(f"📁 Moved to Done: {destination.name}")
                
                # Update dashboard
                update_dashboard(f"LinkedIn post published: {post_data['topic']}")
                
                # Log success
                log_file = LOGS_PATH / f'post_log_{datetime.now().strftime("%Y-%m-%d")}.json'
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'file': approved_file.name,
                    'topic': post_data['topic'],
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
                log("✅ LINKEDIN POST COMPLETE!")
                log("=" * 60)
            else:
                log(f"\n⚠️  Posting cancelled for {approved_file.name}")
    
    except Exception as e:
        log(f"❌ Error processing approved posts: {e}")


def main_loop():
    """Main autonomous loop."""
    log("=" * 60)
    log("🤖 QWEN EMPLOYEE - LINKEDIN POSTER (PRACTICAL)")
    log("=" * 60)
    log("📂 Vault: " + str(VAULT_PATH))
    log("⏰ Check interval: 1.5 minutes")
    log("🔒 HITL: Approval required (move to Approved/)")
    log("📋 Clipboard: Auto-copies content")
    log("🌐 Browser: Opens LinkedIn automatically")
    log("⚡ Posting: Takes 10 seconds (Ctrl+V + Post)")
    log("Press Ctrl+C to stop")
    log("=" * 60)
    
    iteration = 0
    
    while True:
        try:
            iteration += 1
            log(f"\n🔄 Iteration {iteration} - Checking for approved posts...")
            
            # Process approved posts
            process_approved_posts()
            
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
