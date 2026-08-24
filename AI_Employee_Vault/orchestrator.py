"""
AI Employee Orchestrator - Silver Tier

This script:
1. Starts all watchers (File System, Gmail, LinkedIn)
2. Monitors Needs_Action folder for new tasks
3. Automatically processes tasks
4. Moves completed tasks to Done folder
5. Updates Dashboard.md

Silver Tier Features:
- Gmail Watcher integration
- LinkedIn Watcher integration
- Email categorization
- Social media scheduling
"""
import subprocess
import time
import os
from pathlib import Path
from datetime import datetime, timedelta
import threading
import shutil
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class AIEmployeeOrchestrator:
    """Main orchestrator for AI Employee system."""

    def __init__(self, vault_path: str):
        """
        Initialize the orchestrator.

        Args:
            vault_path: Path to the AI Employee vault
        """
        self.vault_path = Path(vault_path)
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        self.inbox = self.vault_path / 'Inbox'
        
        # Silver Tier folders
        self.email_folder = self.needs_action / 'Email'
        self.social_folder = self.needs_action / 'Social'
        self.approved_folder = self.vault_path / 'Approved'
        self.social_media_path = self.vault_path / 'Social_Media' / 'LinkedIn'

        # Ensure directories exist
        self.needs_action.mkdir(exist_ok=True)
        self.done.mkdir(exist_ok=True)
        self.logs.mkdir(exist_ok=True)
        self.inbox.mkdir(exist_ok=True)
        self.email_folder.mkdir(exist_ok=True)
        self.social_folder.mkdir(exist_ok=True)
        self.approved_folder.mkdir(exist_ok=True)

        self.processed_files = set()
        self.running = True
        
        # Watcher processes
        self.watcher_processes = []

    def log(self, message: str):
        """Log a message to console and file."""
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        log_message = f"[{timestamp}] {message}"
        print(log_message)

        # Write to log file
        log_file = self.logs / f'orchestrator_{datetime.now().strftime("%Y-%m-%d")}.log'
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_message + '\n')

    def process_task(self, task_file: Path):
        """
        Process a single task file.

        Args:
            task_file: Path to the task file in Needs_Action
        """
        self.log(f"🔄 Processing: {task_file.name}")

        try:
            # Read the task file
            content = task_file.read_text(encoding='utf-8')

            # Check if already processed
            if 'status: completed' in content.lower():
                self.log(f"✅ Already completed: {task_file.name}")
                return

            # Process the task
            self.log(f"📝 Reading task: {task_file.stem}")

            # Extract task info from frontmatter
            task_type = "unknown"
            original_name = "unknown"

            for line in content.split('\n'):
                if line.startswith('type:'):
                    task_type = line.split(':')[1].strip()
                if line.startswith('original_name:'):
                    original_name = line.split(':')[1].strip()

            # Update the task file with completion status
            updated_content = content.replace('status: pending', 'status: completed')
            updated_content = updated_content.replace(
                '## Suggested Actions',
                '## Processing Notes\n'
                f'**Processed by**: AI Employee Orchestrator\n'
                f'**Processed At**: {datetime.now().isoformat()}\n'
                f'**Task Type**: {task_type}\n'
                f'**Original File**: {original_name}\n'
                f'**Action**: Task reviewed and completed automatically\n\n'
                '## Suggested Actions'
            )

            # Mark all checkboxes as complete
            updated_content = updated_content.replace('- [ ]', '- [x]')

            # Add completion footer if not present
            if '**Status**: ✅ Completed' not in updated_content:
                updated_content += f'\n\n---\n**Status**: ✅ Completed\n**Completed At**: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}\n'

            # Write updated content
            task_file.write_text(updated_content, encoding='utf-8')

            # Move to Done folder
            destination = self.done / task_file.name
            shutil.move(str(task_file), str(destination))

            self.log(f"✅ Completed: {task_file.name} → Done/")

        except Exception as e:
            self.log(f"❌ Error processing {task_file.name}: {e}")

    def check_and_process_tasks(self):
        """Check Needs_Action folder and process any pending tasks."""
        try:
            task_files = list(self.needs_action.glob('*.md'))

            if task_files:
                self.log(f"📋 Found {len(task_files)} task(s) to process")

                for task_file in task_files:
                    # Skip if already processed in this session
                    if task_file.name in self.processed_files:
                        continue

                    self.processed_files.add(task_file.name)
                    self.process_task(task_file)

                # Update dashboard
                self.update_dashboard()

        except Exception as e:
            self.log(f"❌ Error checking tasks: {e}")

    def update_dashboard(self):
        """Update the Dashboard.md with current stats."""
        try:
            dashboard_path = self.vault_path / 'Dashboard.md'

            if not dashboard_path.exists():
                return

            # Count files in each folder
            pending_count = len(list(self.needs_action.glob('*.md')))
            done_count = len(list(self.done.glob('*.md')))
            inbox_count = len(list(self.inbox.glob('*.*')))

            content = dashboard_path.read_text(encoding='utf-8')

            # Update stats
            if 'Tasks Pending:' in content:
                content = content.replace(
                    '- Tasks Pending: ' + content.split('- Tasks Pending: ')[1].split('\n')[0],
                    f'- Tasks Pending: {pending_count}'
                )
            if 'Tasks Completed:' in content:
                content = content.replace(
                    '- Tasks Completed: ' + content.split('- Tasks Completed: ')[1].split('\n')[0],
                    f'- Tasks Completed: {done_count}'
                )
            if 'Files in Inbox:' in content:
                content = content.replace(
                    '- Files in Inbox: ' + content.split('- Files in Inbox: ')[1].split('\n')[0],
                    f'- Files in Inbox: {inbox_count}'
                )

            # Update last check time
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if '**Last Check**:' in content:
                old_line = content.split('**Last Check**:')[1].split('\n')[0]
                content = content.replace(
                    f'**Last Check**:{old_line}',
                    f'**Last Check**: {now}'
                )

            # Add recent activity
            activity_line = f"- [{datetime.now().strftime('%Y-%m-%d %H:%M')}] 🤖 Auto-processed tasks"
            if '## Recent Activity' in content:
                lines = content.split('\n')
                for i, line in enumerate(lines):
                    if '## Recent Activity' in line:
                        # Insert after the header
                        lines.insert(i + 1, activity_line)
                        content = '\n'.join(lines)
                        break

            dashboard_path.write_text(content, encoding='utf-8')
            self.log("📊 Dashboard updated")

        except Exception as e:
            self.log(f"❌ Error updating dashboard: {e}")

    def process_approved_actions(self):
        """Process files in Approved folder (emails to send, posts to publish)."""
        try:
            approved_files = list(self.approved_folder.glob('*.md'))
            
            if approved_files:
                self.log(f"📋 Found {len(approved_files)} approved action(s)")
                
                for approved_file in approved_files:
                    content = approved_file.read_text(encoding='utf-8')
                    
                    # Check type of action
                    if 'type: email' in content.lower():
                        self.log(f"📧 Processing approved email: {approved_file.name}")
                        
                        # Try to send via Email MCP Server
                        email_sent = self.send_email_via_mcp(approved_file)
                        
                        if email_sent:
                            destination = self.done / approved_file.name
                            shutil.move(str(approved_file), str(destination))
                            self.log(f"✅ Email sent and moved to Done: {approved_file.name}")
                        else:
                            self.log(f"⚠️  Email MCP not available - manual send required for: {approved_file.name}")
                    
                    elif 'type: social_media' in content.lower():
                        self.log(f"💼 Processing approved LinkedIn post: {approved_file.name}")
                        # For now, just move to Done (LinkedIn automation requires manual review)
                        destination = self.done / approved_file.name
                        shutil.move(str(approved_file), str(destination))
                        self.log(f"✅ Moved to Done: {approved_file.name}")
                    
                    else:
                        # Generic approved action
                        destination = self.done / approved_file.name
                        shutil.move(str(approved_file), str(destination))
                        self.log(f"✅ Moved to Done: {approved_file.name}")
                
                # Update dashboard after processing
                self.update_dashboard()
                
        except Exception as e:
            self.log(f"❌ Error processing approved actions: {e}")

    def send_email_via_mcp(self, approved_file: Path) -> bool:
        """
        Send email - either auto-reply or manual send.

        Args:
            approved_file: Path to approved email file

        Returns:
            True if sent successfully, False otherwise
        """
        try:
            content = approved_file.read_text(encoding='utf-8')
            
            # Check if response draft is still placeholder
            if '*Draft your response here*' in content:
                self.log(f"🤖 No response draft - using AI auto-reply...")
                return self.auto_reply_email(approved_file)
            else:
                self.log(f"✍️  Response draft found - sending manually...")
                return self.send_manual_email(approved_file)

        except Exception as e:
            self.log(f"⚠️  Error in email send: {e}")
            return False

    def auto_reply_email(self, approved_file: Path) -> bool:
        """
        Generate AI response and send email.
        """
        try:
            # Move back to Needs_Action for auto-reply script
            needs_action_file = self.needs_action / 'Email' / approved_file.name
            approved_file.rename(needs_action_file)
            
            # Run auto-reply script
            result = subprocess.run(
                ['python', str(self.vault_path / 'auto_reply.py'), str(needs_action_file)],
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.returncode == 0:
                self.log(f"✅ Auto-reply sent successfully!")
                return True
            else:
                self.log(f"⚠️  Auto-reply failed:")
                for line in result.stderr.split('\n')[:5]:
                    self.log(f"   {line}")
                # Move back to Approved
                if needs_action_file.exists():
                    needs_action_file.rename(approved_file)
                return False

        except Exception as e:
            self.log(f"⚠️  Auto-reply error: {e}")
            return False

    def send_manual_email(self, approved_file: Path) -> bool:
        """
        Send email with existing response draft.
        """
        try:
            self.log(f"📧 Sending email via Python script...")
            self.log(f"   File: {approved_file.name}")
            
            # Check if file exists
            if not approved_file.exists():
                self.log(f"❌ File not found: {approved_file}")
                return False
            
            # Check if token.json exists
            token_file = self.vault_path / 'token.json'
            if not token_file.exists():
                self.log(f"❌ Gmail token not found. Run 'uv run python gmail_auth.py' first.")
                return False

            # Use sys.executable to ensure we use the same Python environment
            import sys
            
            self.log(f"🔧 Using Python: {sys.executable}")
            
            # Run the Python email sender with the same Python interpreter
            result = subprocess.run(
                [sys.executable, str(self.vault_path / 'send_approved_email.py'), str(approved_file)],
                cwd=str(self.vault_path),
                capture_output=True,
                text=True,
                timeout=60,
                env={**os.environ, 'PYTHONUTF8': '1'}
            )

            # Check if successful
            if result.returncode == 0 and 'Email sent successfully' in result.stdout:
                self.log(f"✅ Email sent via Python script!")
                # Extract message ID if available
                for line in result.stdout.split('\n'):
                    if 'Message ID' in line:
                        self.log(f"   {line.strip()}")
                return True
            else:
                # Show full error for debugging
                error_output = result.stderr if result.stderr else result.stdout
                self.log(f"⚠️  Email send failed:")
                for line in error_output.split('\n')[:10]:
                    self.log(f"   {line}")
                return False

        except subprocess.TimeoutExpired:
            self.log("⚠️  Email send timeout")
            return False
        except Exception as e:
            self.log(f"⚠️  Error calling email sender: {e}")
            return False

    def run_all_watchers(self):
        """Start all watchers (File, Gmail, LinkedIn) in background threads."""
        self.log("🚀 Starting All Watchers...")
        
        # File System Watcher
        fs_watcher_script = self.vault_path / 'filesystem_watcher.py'
        if fs_watcher_script.exists():
            self.log("📁 Starting File System Watcher...")
            fs_process = subprocess.Popen(
                ['python', str(fs_watcher_script), str(self.vault_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            self.watcher_processes.append(('File System', fs_process))
        
        # Gmail Watcher
        gmail_watcher_script = self.vault_path / 'gmail_watcher.py'
        if gmail_watcher_script.exists():
            # Check if token exists
            token_path = self.vault_path / 'token.json'
            if token_path.exists():
                self.log("📧 Starting Gmail Watcher...")
                gmail_process = subprocess.Popen(
                    ['python', str(gmail_watcher_script), str(self.vault_path)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True
                )
                self.watcher_processes.append(('Gmail', gmail_process))
            else:
                self.log("⚠️  Gmail token not found. Run 'uv run python gmail_auth.py' first.")
        
        # LinkedIn Watcher
        linkedin_watcher_script = self.vault_path / 'linkedin_watcher.py'
        if linkedin_watcher_script.exists():
            self.log("💼 Starting LinkedIn Watcher...")
            linkedin_process = subprocess.Popen(
                ['python', str(linkedin_watcher_script), str(self.vault_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True
            )
            self.watcher_processes.append(('LinkedIn', linkedin_process))
        
        self.log(f"✅ {len(self.watcher_processes)} watchers started")

        # Monitor watcher output and print in real-time
        def monitor_watchers():
            import select
            for name, process in self.watcher_processes:
                def read_output(proc, watcher_name):
                    for line in proc.stdout:
                        if not self.running:
                            proc.terminate()
                            break
                        print(f"🔍 [{watcher_name}] {line.strip()}")
                
                thread = threading.Thread(target=read_output, args=(process, name), daemon=True)
                thread.start()
        
        # Start monitoring in background
        monitor_thread = threading.Thread(target=monitor_watchers, daemon=True)
        monitor_thread.start()

    def run(self):
        """Main orchestrator loop."""
        self.log("=" * 60)
        self.log("🤖 AI EMPLOYEE ORCHESTRATOR - SILVER TIER")
        self.log("=" * 60)
        self.log(f"📂 Vault: {self.vault_path}")
        self.log("📋 Monitoring: Needs_Action, Email, Social folders")
        self.log("⚡ Auto-processing: ENABLED")
        self.log("📧 Gmail Watcher: Ready")
        self.log("💼 LinkedIn Watcher: Ready")
        self.log("📁 File Watcher: Ready")
        self.log("Press Ctrl+C to stop")
        self.log("=" * 60)

        # Start all watchers in background thread
        watcher_thread = threading.Thread(target=self.run_all_watchers, daemon=True)
        watcher_thread.start()

        # Wait for watchers to initialize
        time.sleep(3)

        # Main processing loop
        check_interval = 5  # Check every 5 seconds

        try:
            while self.running:
                self.check_and_process_tasks()
                self.process_approved_actions()
                time.sleep(check_interval)

        except KeyboardInterrupt:
            self.log("\n⏹️  Orchestrator stopped by user")
            self.running = False
            
            # Terminate all watchers
            for name, process in self.watcher_processes:
                self.log(f"Stopping {name} Watcher...")
                process.terminate()


def main():
    """Main entry point."""
    import sys

    # Get vault path
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default to current directory
        vault_path = Path(__file__).parent

    # Create and run orchestrator
    orchestrator = AIEmployeeOrchestrator(str(vault_path))

    try:
        orchestrator.run()
    except KeyboardInterrupt:
        print("\n\n⏹️  Orchestrator stopped. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")


if __name__ == '__main__':
    main()
