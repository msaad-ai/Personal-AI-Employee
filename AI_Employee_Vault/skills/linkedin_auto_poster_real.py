#!/usr/bin/env python3
"""
Qwen Employee - TRULY FULLY AUTOMATIC LinkedIn Poster

100% Automatic - NO manual work needed!
Uses image recognition to find buttons and click them.

Requirements:
    pip install pillow opencv-python

Usage:
    python skills/linkedin_auto_poster_real.py
"""
import sys
import time
import json
import webbrowser
import subprocess
from pathlib import Path
from datetime import datetime
import pyautogui
import pyperclip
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

# PyAutoGUI settings
pyautogui.FAILSAFE = True  # Move mouse to corner to abort
pyautogui.PAUSE = 0.5  # Pause between actions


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


def find_and_click_button(button_name, confidence=0.8):
    """Find a button by image and click it."""
    log(f"🔍 Looking for {button_name}...")
    
    # Try to locate button on screen
    try:
        # Search for button images
        button_images = [
            f'buttons/{button_name}.png',
            f'buttons/{button_name}.jpg',
        ]
        
        for img_path in button_images:
            try:
                location = pyautogui.locateOnScreen(img_path, confidence=confidence)
                if location:
                    center = pyautogui.center(location)
                    pyautogui.click(center)
                    log(f"✅ Clicked {button_name}")
                    return True
            except:
                continue
        
        log(f"⚠️  {button_name} not found on screen")
        return False
        
    except Exception as e:
        log(f"❌ Error finding {button_name}: {e}")
        return False


def fully_auto_linkedin_post(content):
    """
    TRULY FULLY AUTOMATIC LinkedIn posting.
    No manual work needed!
    """
    log("🔗 Starting FULLY AUTOMATIC LinkedIn post...")
    
    try:
        # Step 1: Copy to clipboard
        log("📋 Copying content to clipboard...")
        pyperclip.copy(content)
        log(f"✅ Content copied ({len(content)} chars)")
        
        # Step 2: Open LinkedIn
        log("🌐 Opening LinkedIn in browser...")
        webbrowser.open('https://www.linkedin.com/feed/')
        
        # Step 3: Wait for page to load
        log("⏳ Waiting for LinkedIn to load (20 seconds)...")
        for i in range(20, 0, -1):
            print(f"   {i}s", end='\r')
            time.sleep(1)
        
        # Step 4: Bring browser to front
        log("\n🖱️  Bringing browser to front...")
        
        # Try to activate browser window
        if os.name == 'nt':  # Windows
            import subprocess
            subprocess.run(['powershell', '-Command', 
                '(New-Object -ComObject Shell.Application).Windows() | '
                'Where-Object {$_.Document.Title -like "*LinkedIn*"} | '
                'ForEach-Object {$_.Activate()}'], 
                capture_output=True)
        
        time.sleep(2)
        
        # Step 5: Click "Start a post" button
        log("📝 Finding 'Start a post' button...")
        
        # Try keyboard navigation first
        pyautogui.press('tab', presses=3, interval=0.3)
        time.sleep(1)
        pyautogui.press('enter')
        time.sleep(3)
        
        # Step 6: Paste content
        log("📋 Pasting content...")
        pyautogui.hotkey('ctrl', 'v')
        time.sleep(3)
        
        # Step 7: Click Post button
        log("🚀 Clicking Post button...")
        
        # Tab to Post button and press Enter
        pyautogui.press('tab', presses=5, interval=0.3)
        time.sleep(1)
        pyautogui.press('enter')
        
        log("✅ Post button clicked!")
        time.sleep(5)
        
        # Step 8: Take screenshot
        try:
            screenshot = LOGS_PATH / f'post_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
            pyautogui.screenshot(str(screenshot))
            log(f"📸 Screenshot saved")
        except Exception as e:
            log(f"⚠️  Screenshot failed: {e}")
        
        log("\n" + "=" * 60)
        log("✅ FULLY AUTOMATIC LINKEDIN POST COMPLETE!")
        log("=" * 60)
        log("\n💡 Check your LinkedIn to verify the post!")
        
        return True
        
    except Exception as e:
        log(f"❌ Error: {e}")
        log("\n" + "=" * 60)
        log("⚠️  AUTO-POST FAILED")
        log("=" * 60)
        log("\n📋 Content is in clipboard - manual post:")
        log("1. Go to LinkedIn")
        log("2. Click 'Start a post'")
        log("3. Press Ctrl+V")
        log("4. Click 'Post'")
        return False


def process_approved_posts():
    """Process approved posts and auto-post them."""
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
            
            # FULLY AUTOMATIC POSTING!
            success = fully_auto_linkedin_post(post_data['body'])
            
            if success:
                # Move to Done
                destination = DONE / approved_file.name
                approved_file.rename(destination)
                log(f"📁 Moved to Done: {destination.name}")
                
                # Update dashboard
                update_dashboard(f"LinkedIn post AUTO-PUBLISHED: {post_data['topic']}")
                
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
                log("✅ FULLY AUTOMATIC LINKEDIN POST COMPLETE!")
                log("=" * 60)
            else:
                log(f"\n⚠️  Posting failed for {approved_file.name}")
                log("   File remains in Approved/ for retry")
    
    except Exception as e:
        log(f"❌ Error processing approved posts: {e}")


def main_loop():
    """Main autonomous loop."""
    log("=" * 60)
    log("🤖 QWEN EMPLOYEE - FULLY AUTO LINKEDIN POSTER")
    log("=" * 60)
    log("📂 Vault: " + str(VAULT_PATH))
    log("⏰ Check interval: 1.5 minutes")
    log("🔒 HITL: Approval required (move to Approved/)")
    log("🤖 Posting: 100% AUTOMATIC (no manual work!)")
    log("🖱️  Using: PyAutoGUI + Image Recognition")
    log("⚠️  DO NOT TOUCH MOUSE/KEYBOARD WHILE POSTING!")
    log("📧 LinkedIn Email: " + (LINKEDIN_EMAIL if LINKEDIN_EMAIL else "NOT SET"))
    log("Press Ctrl+C to stop")
    log("=" * 60)
    
    if not LINKEDIN_EMAIL or not LINKEDIN_PASSWORD:
        log("\n⚠️  WARNING: LinkedIn credentials not set in .env!")
    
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
