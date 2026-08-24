#!/usr/bin/env python3
"""
Qwen Code LinkedIn Auto-Poster

Posts to LinkedIn automatically using Qwen Code + Playwright.

Usage:
    qwen
    /linkedin-post [topic]
    
Or directly:
    python qwen_linkedin_post.py "Your post content"
"""
import sys
import time
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError


def post_to_linkedin(content, email=None, password=None):
    """
    Post content to LinkedIn using browser automation.
    
    Args:
        content: Post content to publish
        email: LinkedIn email (optional, will prompt if not provided)
        password: LinkedIn password (optional, will prompt if not provided)
    
    Returns:
        True if successful, False otherwise
    """
    print("\n🔗 Opening LinkedIn...")
    
    try:
        with sync_playwright() as p:
            # Launch browser
            browser = p.chromium.launch(
                headless=False,  # Show browser for security/verification
                args=['--no-sandbox', '--disable-setuid-sandbox']
            )
            
            context = browser.new_context(
                viewport={'width': 1280, 'height': 720}
            )
            page = context.new_page()
            
            # Go to LinkedIn
            print("📍 Navigating to LinkedIn...")
            page.goto('https://www.linkedin.com/feed/', timeout=30000)
            
            # Wait for page to load
            page.wait_for_load_state('networkidle', timeout=30000)
            time.sleep(2)
            
            # Check if logged in
            if 'login' in page.url.lower():
                print("🔐 Login required...")
                
                if not email or not password:
                    print("⚠️  Please login manually in the browser")
                    print("⏳ Waiting 60 seconds for manual login...")
                    time.sleep(60)
                
                else:
                    # Auto login
                    print("📧 Entering credentials...")
                    page.fill('#username', email)
                    page.fill('#password', password)
                    page.click('button[type="submit"]')
                    page.wait_for_load_state('networkidle', timeout=30000)
                    time.sleep(2)
            
            # Check if still on login page
            if 'login' in page.url.lower():
                print("❌ Login failed. Please login manually.")
                print("⏳ Waiting for manual login...")
                time.sleep(60)
            
            # Navigate to feed if not already there
            if 'feed' not in page.url.lower():
                page.goto('https://www.linkedin.com/feed/', timeout=30000)
                time.sleep(2)
            
            # Find and click "Start a post"
            print("📝 Finding post editor...")
            try:
                # Try different selectors for "Start a post"
                post_button = None
                selectors = [
                    '[aria-label="Start a post"]',
                    'button:has-text("Start a post")',
                    '.share-box-feed-entry__trigger',
                ]
                
                for selector in selectors:
                    try:
                        post_button = page.locator(selector).first
                        if post_button.is_visible(timeout=5000):
                            break
                    except:
                        continue
                
                if post_button and post_button.is_visible():
                    post_button.click(timeout=5000)
                    print("✅ Post editor opened")
                    time.sleep(2)
                else:
                    print("❌ Could not find post editor")
                    browser.close()
                    return False
                    
            except Exception as e:
                print(f"❌ Error opening post editor: {e}")
                browser.close()
                return False
            
            # Find text editor and paste content
            print("📋 Entering post content...")
            try:
                # Find the text editor
                text_editor = page.locator('[role="textbox"]').first
                
                # Wait for editor to be ready
                text_editor.wait_for(state='visible', timeout=10000)
                time.sleep(1)
                
                # Clear any existing content
                text_editor.fill('')
                time.sleep(0.5)
                
                # Type or paste content
                # Truncate if too long (LinkedIn limit: 3000 characters)
                max_length = 3000
                if len(content) > max_length:
                    print(f"⚠️  Content truncated from {len(content)} to {max_length} chars")
                    content = content[:max_length]
                
                # Type content (simulate typing for reliability)
                text_editor.type(content, delay=10)
                print(f"✅ Content entered ({len(content)} chars)")
                time.sleep(1)
                
            except Exception as e:
                print(f"❌ Error entering content: {e}")
                browser.close()
                return False
            
            # Find and click "Post" button
            print("🚀 Posting...")
            try:
                # Try different selectors for Post button
                post_submit = None
                selectors = [
                    'button:has-text("Post")',
                    '[aria-label="Post"]',
                    '.share-actions__primary-action',
                ]
                
                for selector in selectors:
                    try:
                        post_submit = page.locator(selector).first
                        if post_submit.is_visible(timeout=5000):
                            break
                    except:
                        continue
                
                if post_submit and post_submit.is_enabled():
                    post_submit.click(timeout=5000)
                    print("✅ Post button clicked!")
                    time.sleep(3)
                    
                    # Wait for confirmation
                    page.wait_for_load_state('networkidle', timeout=10000)
                    
                    # Check if post was successful
                    if 'feed' in page.url.lower():
                        print("✅ Post published successfully!")
                        browser.close()
                        return True
                    else:
                        print("⚠️  Unclear if post succeeded")
                        browser.close()
                        return False
                else:
                    print("❌ Post button not found or disabled")
                    browser.close()
                    return False
                    
            except Exception as e:
                print(f"❌ Error posting: {e}")
                browser.close()
                return False
            
    except TimeoutError:
        print("❌ Timeout - LinkedIn may be slow or blocking automation")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


def main():
    """Main function."""
    print("=" * 60)
    print("🔗 QWEN LINKEDIN AUTO-POSTER")
    print("=" * 60)
    
    # Get content from command line or prompt
    if len(sys.argv) > 1:
        content = ' '.join(sys.argv[1:])
    else:
        print("\n📝 Enter your LinkedIn post content:")
        print("(Press Enter twice to finish)\n")
        lines = []
        empty_line_count = 0
        
        while True:
            try:
                line = input()
                if line == '':
                    empty_line_count += 1
                    if empty_line_count >= 2:
                        break
                else:
                    empty_line_count = 0
                lines.append(line)
            except EOFError:
                break
        
        content = '\n'.join(lines)
    
    if not content.strip():
        print("\n❌ No content provided!")
        sys.exit(1)
    
    print(f"\n📊 Content length: {len(content)} chars")
    
    # Get credentials from environment or prompt
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    email = os.getenv('LINKEDIN_EMAIL', '')
    password = os.getenv('LINKEDIN_PASSWORD', '')
    
    if not email:
        print("\n⚠️  LinkedIn email not found in .env")
        email = input("Enter LinkedIn email: ").strip()
    
    if not password and email:
        print("⚠️  LinkedIn password not found in .env")
        import getpass
        password = getpass.getpass("Enter LinkedIn password: ")
    
    # Post to LinkedIn
    success = post_to_linkedin(content, email, password)
    
    if success:
        print("\n" + "=" * 60)
        print("✅ LINKEDIN POST SUCCESSFUL!")
        print("=" * 60)
        print("\n💡 Check your LinkedIn profile to verify the post.")
    else:
        print("\n" + "=" * 60)
        print("❌ LINKEDIN POST FAILED")
        print("=" * 60)
        print("\n💡 Try manual posting:")
        print("   1. Go to https://www.linkedin.com/feed/")
        print("   2. Click 'Start a post'")
        print("   3. Paste your content")
        print("   4. Click 'Post'")
        sys.exit(1)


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
