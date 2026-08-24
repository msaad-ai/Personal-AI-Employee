"""
Simple Orchestrator for AI Employee

Minimal, reliable orchestrator that just works!
"""
import subprocess
import time
from pathlib import Path
from datetime import datetime
import shutil


class SimpleOrchestrator:
    """Simple orchestrator - no frills, just works."""

    def __init__(self, vault_path: str):
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        
        # Ensure folders exist
        for folder in [self.needs_action, self.approved, self.done, self.logs]:
            folder.mkdir(exist_ok=True)
        
        self.running = True

    def log(self, message):
        """Simple logging."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        msg = f"[{timestamp}] {message}"
        print(msg)
        
        # Write to log file
        log_file = self.logs / f'orchestrator_{datetime.now().strftime("%Y-%m-%d")}.log'
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(msg + '\n')

    def process_approved_emails(self):
        """Process emails and LinkedIn posts in Approved folder."""
        try:
            approved_files = list(self.approved.glob('*.md'))
            
            if not approved_files:
                return
            
            self.log(f"📋 Found {len(approved_files)} approved action(s)")
            
            for approved_file in approved_files:
                content = approved_file.read_text(encoding='utf-8')
                
                # Check if it's an email
                if 'type: email' in content.lower():
                    # Check if response draft exists
                    if '*Draft your response here*' in content:
                        self.log(f"   ⚠️  No response draft - skipping: {approved_file.name}")
                        continue
                    
                    # Send email
                    self.log(f"   📧 Sending email: {approved_file.name}")
                    
                    result = subprocess.run(
                        ['uv', 'run', 'python', 'send_approved_email.py', str(approved_file)],
                        cwd=str(self.vault_path),
                        capture_output=True,
                        text=True,
                        timeout=60
                    )
                    
                    if 'Email sent successfully' in result.stdout:
                        self.log(f"   ✅ Email sent!")
                    else:
                        self.log(f"   ⚠️  Email send failed")
                
                # Check if it's a LinkedIn post
                elif 'type: social_media' in content.lower() and 'platform: linkedin' in content.lower():
                    self.log(f"   💼 Posting to LinkedIn: {approved_file.name}")
                    
                    result = subprocess.run(
                        ['uv', 'run', 'python', 'linkedin_poster.py', str(approved_file)],
                        cwd=str(self.vault_path),
                        capture_output=True,
                        text=True,
                        timeout=120
                    )
                    
                    if 'LINKEDIN POST COMPLETE' in result.stdout:
                        self.log(f"   ✅ LinkedIn posted!")
                    else:
                        self.log(f"   ⚠️  LinkedIn post pending manual action")
                    
        except Exception as e:
            self.log(f"❌ Error processing approved: {e}")

    def run(self):
        """Main loop."""
        self.log("=" * 60)
        self.log("🤖 SIMPLE ORCHESTRATOR - STARTING")
        self.log("=" * 60)
        self.log(f"📂 Vault: {self.vault_path}")
        self.log("⚡ Processing approved emails every 10 seconds")
        self.log("Press Ctrl+C to stop")
        self.log("=" * 60)
        
        try:
            while self.running:
                self.process_approved_emails()
                time.sleep(10)
        except KeyboardInterrupt:
            self.log("\n⏹️  Stopped by user")
            self.running = False


def main():
    """Main entry point."""
    vault_path = Path(__file__).parent
    
    orchestrator = SimpleOrchestrator(str(vault_path))
    
    try:
        orchestrator.run()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
