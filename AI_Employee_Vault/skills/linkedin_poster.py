#!/usr/bin/env python3
"""
Reliable LinkedIn Poster for Qwen Employee

Posts to LinkedIn using Playwright with HITL approval.

Usage:
    python skills/linkedin_poster.py [approved_file.md]
"""
import sys
import time
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError

VAULT_PATH = Path(__file__).parent.parent
APPROVED_PATH = VAULT_PATH / 'Approved'
DONE_PATH = VAULT_PATH / 'Done'
POSTED_PATH = VAULT_PATH / 'Social_Media' / 'LinkedIn' / 'Posted'
LOGS_PATH = VAULT_PATH / 'Logs'


def parse_linkedin_post(filepath):
    """Parse LinkedIn post from file."""
    content = filepath.read_text(encoding='utf-8')
    
    metadata = {}
    lines = content.split('\n')
    in_frontmatter = False
    
    for line in lines:
        if line.strip() == '---':
            in_frontmatter = not in_frontmatter
            continue
        if in_frontmatter and ':' in line:
            metadata[line[:line.index(':')].strip()] = line[line.index(':')+1:].strip()
    
    post_body = ''
    in_content = False
    for line in lines:
        if '## Post Content' in line or '## LinkedIn Post' in line:
            in_content = True
            continue
        if in_content:
            if line.startswith('---') or line.startswith('## '):
                break
            post_body += line + '\n'
    
    return {
        'topic': metadata.get('topic', 'General'),
        'hashtags': metadata.get('hashtags', ''),
        'body': post_body.strip(),
        'filepath': filepath,
    }


def post_to_linkedin(content, email=None, password=None):
    """Post to LinkedIn using browser automation."""
    print("\n🔗 Opening LinkedIn...")
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, args=['--no-sandbox'])
            context = browser.new_context(viewport={'width': 1280, 'height': 720})
            page = context.new_page()
            
            print("📍 Navigating to LinkedIn...")
            page.goto('https://www.linkedin.com/feed/', timeout=30000)
            page.wait_for_load_state('networkidle', timeout=30000)
            
            if 'login' in page.url.lower():
                print("\n⚠️  Please login in the browser...")
                print("⏳ Waiting 60 seconds...")
                for i in range(60, 0, -1):
                    print(f"   {i}s", end='\r')
                    time.sleep(1)
            
            if 'feed' not in page.url.lower():
                page.goto('https://www.linkedin.com/feed/', timeout=30000)
            
            print("\n📝 Opening post editor...")
            time.sleep(2)
            
            selectors = ['[aria-label="Start a post"]', 'button:has-text("Start a post")']
            clicked = False
            for selector in selectors:
                try:
                    button = page.locator(selector).first
                    if button.is_visible(timeout=3000):
                        button.click()
                        clicked = True
                        print("✅ Post editor opened")
                        break
                except:
                    continue
            
            if not clicked:
                print("❌ Could not open post editor")
                browser.close()
                return False
            
            time.sleep(2)
            
            print("\n📋 Entering content...")
            textbox = page.locator('[role="textbox"]').first
            textbox.wait_for(state='visible', timeout=10000)
            textbox.fill('')
            time.sleep(0.5)
            
            if len(content) > 3000:
                print(f"⚠️  Truncating to 3000 chars")
                content = content[:3000]
            
            textbox.type(content, delay=10)
            print(f"✅ Content entered ({len(content)} chars)")
            time.sleep(2)
            
            print("\n🚀 Posting...")
            selectors = ['button:has-text("Post")', '[aria-label="Post"]']
            posted = False
            for selector in selectors:
                try:
                    button = page.locator(selector).first
                    if button.is_enabled(timeout=3000):
                        button.click(timeout=5000)
                        posted = True
                        print("✅ Post button clicked!")
                        break
                except:
                    continue
            
            if posted:
                time.sleep(3)
                print("\n✅ LINKEDIN POST SUCCESSFUL!")
                browser.close()
                return True
            else:
                print("❌ Post button not found")
                browser.close()
                return False
                
    except TimeoutError:
        print("\n❌ Timeout - LinkedIn may be slow")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False


def main():
    print("=" * 60)
    print("💼 QWEN EMPLOYEE - LINKEDIN POSTER")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        post_file = Path(sys.argv[1])
    else:
        approved_files = [f for f in APPROVED_PATH.glob('*.md') 
                         if 'type: social_media' in f.read_text().lower()]
        if not approved_files:
            print("\n❌ No approved LinkedIn posts found!")
            sys.exit(0)
        post_file = approved_files[0]
    
    post_data = parse_linkedin_post(post_file)
    print(f"\n📌 Topic: {post_data['topic']}")
    print(f"📝 Content: {len(post_data['body'])} chars")
    
    hashtags = post_data['hashtags'].replace('**', '').replace('*', '')
    if not hashtags or hashtags == 'None':
        hashtags = '#LinkedIn #Professional #Business'
    
    full_post = f"{post_data['body']}\n\n{hashtags}"
    
    print("\n" + "=" * 60)
    print("📝 POST CONTENT:")
    print("=" * 60)
    print(full_post)
    print("=" * 60)
    
    print("\n1. Opening LinkedIn...")
    print("2. Login if needed")
    print("3. Click 'Start a post'")
    print("4. Copy content above and paste")
    print("5. Click 'Post'")
    print()
    
    confirm = input("Did you post? (y/n): ").strip().lower()
    
    if confirm in ['y', 'yes']:
        print("\n✅ Great!")
        
        POSTED_PATH.mkdir(parents=True, exist_ok=True)
        post_file.rename(POSTED_PATH / post_file.name)
        print(f"📁 Moved to Posted/")
        
        print("\n✅ LINKEDIN POST COMPLETE!")
    else:
        print("\n⚠️  Post not confirmed. File remains in Approved/")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Cancelled")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
