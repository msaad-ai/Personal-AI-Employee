#!/usr/bin/env python3
"""
AI LinkedIn Auto-Poster

Automatically posts to LinkedIn from approved action files.

Usage:
    python linkedin_poster.py [action_file.md]
    
If no file specified, posts first approved LinkedIn post.
"""
import sys
import subprocess
from pathlib import Path
from datetime import datetime

# Configuration
VAULT_PATH = Path(__file__).parent
APPROVED = VAULT_PATH / 'Approved'
DONE = VAULT_PATH / 'Done'
SOCIAL_MEDIA = VAULT_PATH / 'Social_Media' / 'LinkedIn'
POSTED = SOCIAL_MEDIA / 'Posted'


def parse_linkedin_post(filepath):
    """Parse LinkedIn post from action file."""
    content = filepath.read_text(encoding='utf-8')
    
    # Parse frontmatter
    metadata = {}
    lines = content.split('\n')
    in_frontmatter = False
    content_start = 0
    
    for i, line in enumerate(lines):
        if line.strip() == '---':
            if not in_frontmatter:
                in_frontmatter = True
                continue
            else:
                content_start = i + 1
                break
        
        if in_frontmatter and ':' in line:
            key, value = line.split(':', 1)
            metadata[key.strip()] = value.strip()
    
    # Extract post content (after "## Post Content")
    post_body = ''
    in_content = False
    
    for line in lines[content_start:]:
        if '## Post Content' in line or '## LinkedIn Post' in line:
            in_content = True
            continue
        
        if in_content:
            if line.startswith('---'):
                break
            if line.startswith('## '):
                break
            post_body += line + '\n'
    
    return {
        'topic': metadata.get('topic', 'General'),
        'hashtags': metadata.get('hashtags', ''),
        'body': post_body.strip(),
        'filepath': filepath,
    }


def generate_hashtags(post_data):
    """Extract or generate hashtags."""
    hashtags = post_data['hashtags']
    
    # Remove markdown formatting
    hashtags = hashtags.replace('**', '').replace('*', '')
    
    # If no hashtags, generate some
    if not hashtags or hashtags == 'None':
        topic = post_data['topic'].lower()
        if 'ai' in topic or 'automation' in topic:
            hashtags = '#AI #Automation #Technology #Business #Innovation'
        elif 'business' in topic:
            hashtags = '#Business #Entrepreneurship #Success #Growth'
        else:
            hashtags = '#LinkedIn #Professional #Network #Career'
    
    return hashtags


def post_to_linkedin_manual(post_data):
    """
    Guide user to post manually to LinkedIn.
    Returns True if user confirms posting.
    """
    print("\n" + "=" * 60)
    print("📝 LINKEDIN POST READY")
    print("=" * 60)
    
    print(f"\n📌 Topic: {post_data['topic']}")
    print(f"\n📝 Content:\n")
    print("-" * 60)
    print(post_data['body'])
    print("-" * 60)
    
    hashtags = generate_hashtags(post_data)
    print(f"\n#️⃣ Hashtags:\n{hashtags}")
    print()
    
    print("=" * 60)
    print("📲 POSTING INSTRUCTIONS:")
    print("=" * 60)
    print("""
1. Open LinkedIn: https://www.linkedin.com/feed/

2. Click "Start a post"

3. Copy and paste this content:

""")
    
    # Full post content
    full_post = f"{post_data['body']}\n\n{hashtags}"
    print(full_post)
    
    print("""
4. Click "Post"

5. Come back here and confirm: Did you post? (y/n)
""")
    
    # Wait for confirmation
    while True:
        confirm = input("Did you post to LinkedIn? (y/n): ").strip().lower()
        if confirm in ['y', 'yes']:
            return True
        elif confirm in ['n', 'no']:
            return False
        else:
            print("Please enter 'y' or 'n'")


def post_to_linkedin_auto(post_data):
    """
    Attempt automatic posting via browser automation.
    Note: This requires Playwright and LinkedIn session.
    """
    print("\n⚠️  Automatic posting requires Playwright setup.")
    print("   For now, using manual posting method.")
    
    return post_to_linkedin_manual(post_data)


def update_dashboard(post_data):
    """Update Dashboard.md with recent post."""
    dashboard_path = VAULT_PATH / 'Dashboard.md'
    
    if not dashboard_path.exists():
        return
    
    try:
        content = dashboard_path.read_text(encoding='utf-8')
        
        # Add to recent activity
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M')
        activity_line = f"- [{timestamp}] 📬 LinkedIn posted: {post_data['topic']}"
        
        if '## Recent Activity' in content:
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if '## Recent Activity' in line:
                    lines.insert(i + 1, activity_line)
                    content = '\n'.join(lines)
                    break
        
        dashboard_path.write_text(content, encoding='utf-8')
        print("📊 Dashboard updated")
        
    except Exception as e:
        print(f"⚠️  Could not update dashboard: {e}")


def main():
    """Main function."""
    print("=" * 60)
    print("📬 AI LINKEDIN POSTER")
    print("=" * 60)
    
    # Get post file
    if len(sys.argv) > 1:
        post_file = Path(sys.argv[1])
    else:
        # Find first approved LinkedIn post
        approved_files = [f for f in APPROVED.glob('*.md') 
                         if f.exists() and 'type: social_media' in f.read_text().lower()]
        
        if not approved_files:
            print("\n❌ No approved LinkedIn posts found!")
            print(f"   Check: {APPROVED}")
            print("\n   To approve a post:")
            print(f"   move Needs_Action\\Social\\LINKEDIN_*.md Approved\\")
            sys.exit(0)
        
        post_file = approved_files[0]
    
    print(f"\n📄 Processing: {post_file.name}")
    
    # Check file exists
    if not post_file.exists():
        print(f"\n❌ File not found: {post_file}")
        sys.exit(1)
    
    # Parse post
    post_data = parse_linkedin_post(post_file)
    
    print(f"\n📌 Topic: {post_data['topic']}")
    print(f"📝 Content length: {len(post_data['body'])} chars")
    
    # Post to LinkedIn
    posted = post_to_linkedin_manual(post_data)
    
    if posted:
        print("\n✅ Great! Post published to LinkedIn!")
        
        # Update engagement tracking in file
        content = post_file.read_text(encoding='utf-8')
        content = content.replace(
            '## Engagement Tracking',
            f'## Engagement Tracking\n\n**Posted**: {datetime.now().isoformat()}\n\n*Update metrics below:*'
        )
        post_file.write_text(content, encoding='utf-8')
        
        # Move to Posted folder
        POSTED.mkdir(exist_ok=True)
        destination = POSTED / post_file.name
        post_file.rename(destination)
        print(f"📁 Moved to: {destination}")
        
        # Update dashboard
        update_dashboard(post_data)
        
        print("\n" + "=" * 60)
        print("✅ LINKEDIN POST COMPLETE!")
        print("=" * 60)
        print("\n💡 Tip: Check engagement after 24 hours and update the file.")
        
    else:
        print("\n⚠️  Post not published.")
        print("   File remains in Approved/ for later posting.")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Posting cancelled")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
