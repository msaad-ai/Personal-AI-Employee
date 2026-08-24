#!/usr/bin/env python3
"""
One-Command LinkedIn Poster

Usage:
    uv run python post_linkedin.py "Your post content here"
    
That's it! No setup needed.
"""
import sys
import os
from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError


def post_to_linkedin_simple(content):
    """
    Post to LinkedIn with minimal setup.
    Shows browser for manual login if needed.
    """
    print("\n" + "=" * 60)
    print("🔗 LINKEDIN AUTO-POSTER")
    print("=" * 60)
    
    print(f"\n📝 Content ({len(content)} chars):")
    print("-" * 60)
    print(content)
    print("-" * 60)
    
    print("\n🚀 Opening LinkedIn...")
    
    try:
        with sync_playwright() as p:
            # Launch browser (visible for security)
            browser = p.chromium.launch(
                headless=False,
                args=['--no-sandbox', '--disable-setuid-sandbox']
            )
            
            context = browser.new_context(viewport={'width': 1280, 'height': 720})
            page = context.new_page()
            
            # Go to LinkedIn
            print("📍 Navigate to LinkedIn...")
            page.goto('https://www.linkedin.com/feed/', timeout=30000)
            page.wait_for_load_state('networkidle', timeout=30000)
            
            # Wait for user to login if needed
            if 'login' in page.url:
                print("\n⚠️  Please login to LinkedIn in the browser...")
                print("⏳ Waiting 60 seconds...")
                
                for i in range(60, 0, -1):
                    print(f"   {i} seconds remaining...", end='\r')
                    time.sleep(1)
                
                print("\n✓ Continuing...")
            
            # Navigate to feed
            if 'feed' not in page.url:
                page.goto('https://www.linkedin.com/feed/', timeout=30000)
            
            # Find and click "Start a post"
            print("\n📝 Opening post editor...")
            time.sleep(2)
            
            try:
                # Try multiple selectors
                selectors = [
                    '[aria-label="Start a post"]',
                    'button:has-text("Start a post")',
                    '.share-box-feed-entry__trigger',
                ]
                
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
                    print("💡 Try manual posting")
                    browser.close()
                    return False
                    
            except Exception as e:
                print(f"❌ Error: {e}")
                browser.close()
                return False
            
            time.sleep(2)
            
            # Enter content
            print("\n📋 Entering content...")
            try:
                textbox = page.locator('[role="textbox"]').first
                textbox.wait_for(state='visible', timeout=10000)
                
                # Clear and type
                textbox.fill('')
                time.sleep(0.5)
                
                # Truncate if needed
                if len(content) > 3000:
                    print(f"⚠️  Truncating to 3000 chars")
                    content = content[:3000]
                
                textbox.type(content, delay=10)
                print(f"✅ Content entered")
                
            except Exception as e:
                print(f"❌ Error entering content: {e}")
                browser.close()
                return False
            
            time.sleep(2)
            
            # Click Post button
            print("\n🚀 Posting...")
            try:
                selectors = [
                    'button:has-text("Post")',
                    '[aria-label="Post"]',
                ]
                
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
                    print("\n" + "=" * 60)
                    print("✅ LINKEDIN POST SUCCESSFUL!")
                    print("=" * 60)
                    print("\n💡 Check your LinkedIn to verify the post.")
                    browser.close()
                    return True
                else:
                    print("❌ Post button not found")
                    browser.close()
                    return False
                    
            except Exception as e:
                print(f"❌ Error posting: {e}")
                browser.close()
                return False
                
    except TimeoutError:
        print("\n❌ Timeout - LinkedIn may be slow")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False


def main():
    """Main function."""
    if len(sys.argv) < 2:
        print("\n" + "=" * 60)
        print("🔗 ONE-COMMAND LINKEDIN POSTER")
        print("=" * 60)
        print("\nUsage:")
        print('  uv run python post_linkedin.py "Your post content"')
        print("\nExample:")
        print('  uv run python post_linkedin.py "5 tips for AI automation"')
        print("\n" + "=" * 60)
        sys.exit(1)
    
    # Get content
    content = ' '.join(sys.argv[1:])
    
    # Post
    import time
    success = post_to_linkedin_simple(content)
    
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Cancelled")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        sys.exit(1)
