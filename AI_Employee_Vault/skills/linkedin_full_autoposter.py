#!/usr/bin/env python3
"""
Qwen Employee - LinkedIn Full Auto-Poster (NO PLAYWRIGHT)

Fully autonomous LinkedIn posting with:
- Auto-check /Needs_Action/ every 5 minutes
- AI-generated professional posts
- HITL approval workflow
- Manual posting with browser automation
- Dashboard updates

Usage:
    python skills/linkedin_full_autoposter.py
"""
import sys
import time
import json
import webbrowser
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Configuration
VAULT_PATH = Path(__file__).parent.parent
NEEDS_ACTION = VAULT_PATH / 'Needs_Action'
PENDING_APPROVAL = VAULT_PATH / 'Pending_Approval'
APPROVED = VAULT_PATH / 'Approved'
DONE = VAULT_PATH / 'Done'
LOGS_PATH = VAULT_PATH / 'Logs' / 'linkedin_posts'
DASHBOARD = VAULT_PATH / 'Dashboard.md'

# Ensure folders exist
for folder in [NEEDS_ACTION, PENDING_APPROVAL, APPROVED, DONE, LOGS_PATH]:
    folder.mkdir(parents=True, exist_ok=True)


def log(message):
    """Log message with timestamp."""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"[{timestamp}] {message}")


def update_dashboard(message):
    """Update Dashboard.md with new message."""
    try:
        if not DASHBOARD.exists():
            return
        
        content = DASHBOARD.read_text(encoding='utf-8')
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        activity_line = f"- [{timestamp}] {message}"
        
        if '## Recent Activity' in content:
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if '## Recent Activity' in line:
                    lines.insert(i + 1, activity_line)
                    content = '\n'.join(lines)
                    break
        
        DASHBOARD.write_text(content, encoding='utf-8')
        log(f"📊 Dashboard updated: {message}")
    except Exception as e:
        log(f"⚠️  Could not update dashboard: {e}")


def generate_linkedin_post(topic, content):
    """
    Generate professional LinkedIn post using Qwen-style AI reasoning.
    Creates engaging, professional content with emojis and hashtags.
    """
    log(f"🤖 Qwen generating LinkedIn post for: {topic}")
    
    # Qwen-style intelligent post generation
    # Analyzes content and creates professional post
    
    # Detect content type and generate accordingly
    content_lower = content.lower()
    
    # Business/Professional Post
    if any(word in content_lower for word in ['business', 'company', 'startup', 'entrepreneur']):
        post = f"""🚀 {topic}

{content}

💡 Key Insight: Success in business comes from innovation, persistence, and adaptability.

What's your take on this? Share your thoughts below! 👇

#Business #Innovation #Entrepreneurship #Leadership #Success"""

    # Product Launch
    elif any(word in content_lower for word in ['product', 'launch', 'release', 'feature']):
        post = f"""🎉 Exciting Launch: {topic}

{content}

✨ What Makes It Special:
• Built with cutting-edge technology
• Designed for real-world problems
• Ready to transform your workflow

Interested in learning more? Drop a comment! 🚀

#ProductLaunch #Innovation #Technology #AI #Business"""

    # Tips/Educational
    elif any(word in content_lower for word in ['tip', 'advice', 'guide', 'how to', 'learn']):
        post = f"""💡 Expert Tips: {topic}

{content}

📌 Action Steps:
1️⃣ Start with small, manageable steps
2️⃣ Measure progress consistently
3️⃣ Adjust and optimize as you go
4️⃣ Stay committed to the process

Which tip will you implement first? Let me know! 💬

#Tips #Productivity #Growth #Learning #Professional"""

    # Achievement/Milestone
    elif any(word in content_lower for word in ['milestone', 'achievement', 'completed', 'launched', 'anniversary']):
        post = f"""🎯 Milestone Achieved: {topic}

{content}

🙏 Grateful for:
• The amazing team behind this
• The challenges that made us stronger
• The opportunities ahead

Here's to the next chapter! 🥂

#Milestone #Achievement #Success #Gratitude #Growth"""

    # Industry Insights
    elif any(word in content_lower for word in ['industry', 'trend', 'future', 'market', 'analysis']):
        post = f"""📊 Industry Insight: {topic}

{content}

🔮 What This Means:
• Market dynamics are shifting
• Early adopters will have advantage
• Adaptation is key to survival

What's your prediction for the future? Share below! 👇

#Industry #Trends #Future #Business #Strategy"""

    # Default Professional Post
    else:
        post = f"""🌟 {topic}

{content}

💭 Food for Thought:
"The best way to predict the future is to create it." - Peter Drucker

I'd love to hear your perspective on this topic!

#Professional #Business #Innovation #Growth #Leadership"""
    
    # Ensure under 3000 characters (LinkedIn limit)
    if len(post) > 3000:
        post = post[:2997] + "..."
    
    log(f"✅ Qwen generated post ({len(post)} chars)")
    log(f"📝 Preview: {post[:200]}...")
    
    return post


def check_for_linkedin_ideas():
    """Check /Needs_Action/ for new business ideas or LINKEDIN_IDEA_*.md files."""
    ideas = []
    
    try:
        # Check for LINKEDIN_IDEA_*.md files
        idea_files = list(NEEDS_ACTION.glob('LINKEDIN_IDEA_*.md'))
        
        for idea_file in idea_files:
            content = idea_file.read_text(encoding='utf-8')
            
            # Parse frontmatter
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
            
            # Extract main content
            main_content = ''
            in_content = False
            for line in lines:
                if '## Content' in line or '## Idea' in line:
                    in_content = True
                    continue
                if in_content:
                    if line.startswith('---'):
                        break
                    main_content += line + '\n'
            
            topic = metadata.get('topic', metadata.get('title', 'Business Update'))
            ideas.append((idea_file, topic, main_content.strip()))
        
    except Exception as e:
        log(f"❌ Error checking for ideas: {e}")
    
    return ideas


def create_approval_file(topic, post_content, source_file=None):
    """Create approval file in /Pending_Approval/."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'LINKEDIN_POST_{timestamp}.md'
    approval_file = PENDING_APPROVAL / filename
    
    approval_content = f"""---
type: social_media
platform: linkedin
topic: {topic}
generated: {datetime.now().isoformat()}
status: pending_approval
source: {source_file.name if source_file else 'Manual'}
---

## LinkedIn Post Ready for Approval

**Topic**: {topic}
**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

---

## Post Content

{post_content}

---

## Instructions

**To Approve:**
1. Review the post content above
2. Check for typos and accuracy
3. Move this file to `/Approved/` folder
4. Auto-poster will guide you to post within 5 minutes

**To Reject:**
1. Add comments below with reasons
2. Move to `/Rejected/` folder

---

*Created by Qwen Employee - LinkedIn Auto-Poster*
"""
    
    approval_file.write_text(approval_content, encoding='utf-8')
    log(f"📄 Approval file created: {filename}")
    
    return approval_file


def guide_manual_posting(post_content):
    """
    Guide user through manual LinkedIn posting.
    Opens LinkedIn in browser and shows post content.
    """
    log("\n" + "=" * 60)
    log("📝 LINKEDIN POSTING GUIDE")
    log("=" * 60)
    
    print("\n" + post_content)
    
    print("\n" + "=" * 60)
    print("📲 POSTING INSTRUCTIONS:")
    print("=" * 60)
    print("""
1. Opening LinkedIn in your default browser...
   
2. Click "Start a post" at the top of your feed

3. Copy the post content above (select all and Ctrl+C)

4. Paste into LinkedIn post editor (Ctrl+V)

5. Click "Post" button

6. Come back here and confirm
""")
    
    # Open LinkedIn in browser
    log("🌐 Opening LinkedIn...")
    webbrowser.open('https://www.linkedin.com/feed/')
    
    # Wait for confirmation
    while True:
        confirm = input("\nDid you post to LinkedIn? (y/n): ").strip().lower()
        if confirm in ['y', 'yes']:
            return True
        elif confirm in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' or 'n'")


def process_approved_posts():
    """Process approved LinkedIn posts and guide posting."""
    try:
        approved_files = [f for f in APPROVED.glob('*.md') 
                         if f.exists() and 'type: social_media' in f.read_text().lower()
                         and 'platform: linkedin' in f.read_text().lower()]
        
        if not approved_files:
            return
        
        log(f"💼 Found {len(approved_files)} approved LinkedIn post(s)")
        
        for approved_file in approved_files:
            content = approved_file.read_text(encoding='utf-8')
            
            # Parse post content
            post_body = ''
            in_post = False
            for line in content.split('\n'):
                if '## Post Content' in line:
                    in_post = True
                    continue
                if in_post:
                    if line.startswith('---'):
                        break
                    post_body += line + '\n'
            
            if not post_body.strip():
                log(f"⚠️  No post content in {approved_file.name}")
                continue
            
            # Guide manual posting
            success = guide_manual_posting(post_body.strip())
            
            if success:
                # Move to Done
                destination = DONE / approved_file.name
                approved_file.rename(destination)
                log(f"📁 Moved to Done: {destination.name}")
                
                # Update dashboard
                update_dashboard(f"📬 LinkedIn post published: {approved_file.stem}")
                
                # Log success
                log_file = LOGS_PATH / f'post_log_{datetime.now().strftime("%Y-%m-%d")}.json'
                log_entry = {
                    'timestamp': datetime.now().isoformat(),
                    'file': approved_file.name,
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
                
            else:
                log(f"⚠️  Posting cancelled for {approved_file.name}")
    
    except Exception as e:
        log(f"❌ Error processing approved posts: {e}")


def main_loop():
    """Main autonomous loop."""
    log("=" * 60)
    log("🤖 QWEN EMPLOYEE - LINKEDIN AUTO-POSTER")
    log("=" * 60)
    log("📂 Vault: " + str(VAULT_PATH))
    log("⏰ Check interval: 5 minutes")
    log("🔒 HITL: Approval required before posting")
    log("🌐 Browser: Opens LinkedIn for manual posting")
    log("Press Ctrl+C to stop")
    log("=" * 60)
    
    iteration = 0
    
    while True:
        try:
            iteration += 1
            log(f"\n🔄 Iteration {iteration} - Checking for new ideas...")
            
            # Step 1: Check for new LinkedIn ideas
            ideas = check_for_linkedin_ideas()
            
            if ideas:
                log(f"📝 Found {len(ideas)} idea(s)")
                
                for idea_file, topic, content in ideas:
                    # Generate professional post
                    post_content = generate_linkedin_post(topic, content)
                    
                    # Create approval file
                    approval_file = create_approval_file(topic, post_content, idea_file)
                    
                    # Update dashboard
                    update_dashboard(f"📝 New LinkedIn post generated: {topic}")
                    
                    # Move source file to Done
                    destination = DONE / idea_file.name
                    idea_file.rename(destination)
                    log(f"📁 Moved source to Done: {destination.name}")
            
            # Step 2: Process approved posts
            process_approved_posts()
            
            # Step 3: Wait 5 minutes
            log(f"\n⏳ Waiting 5 minutes...")
            for i in range(300, 0, -1):
                time.sleep(1)
                if i % 60 == 0:
                    log(f"   {i//60} minutes remaining...")
        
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
