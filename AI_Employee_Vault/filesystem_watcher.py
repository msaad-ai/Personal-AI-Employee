"""File System Watcher for monitoring Inbox folder."""
from pathlib import Path
from datetime import datetime
import shutil
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import logging
import time


class InboxHandler(FileSystemEventHandler):
    """Handler for file system events in the Inbox folder."""

    def __init__(self, vault_path: str):
        """
        Initialize the inbox handler.

        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = Path(vault_path)
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.logger = self._setup_logger()

        # Ensure directories exist
        self.inbox.mkdir(exist_ok=True)
        self.needs_action.mkdir(exist_ok=True)

    def _setup_logger(self):
        """Configure logging."""
        logger = logging.getLogger('InboxHandler')
        logger.setLevel(logging.INFO)

        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)

        log_dir = self.vault_path / 'Logs'
        log_dir.mkdir(exist_ok=True)
        log_file = log_dir / f'filesystem_watcher_{datetime.now().strftime("%Y-%m-%d")}.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)

        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(formatter)
        file_handler.setFormatter(formatter)

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

        return logger

    def on_created(self, event):
        """Handle file creation events."""
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Ignore temporary files and hidden files
        if source.name.startswith('.') or source.name.startswith('~'):
            return

        self.logger.info(f'New file detected: {source.name}')

        try:
            # Wait a moment to ensure file is fully written
            time.sleep(0.5)

            # Create action file in Needs_Action
            self.create_action_file(source)

        except Exception as e:
            self.logger.error(f'Error processing file {source.name}: {e}', exc_info=True)

    def create_action_file(self, source: Path):
        """
        Create a markdown action file for the dropped file.

        Args:
            source: Path to the source file
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        action_file = self.needs_action / f'FILE_{timestamp}_{source.stem}.md'

        # Get file info
        file_size = source.stat().st_size
        file_type = source.suffix

        content = f"""---
type: file_drop
original_name: {source.name}
file_path: {source.absolute()}
size_bytes: {file_size}
file_type: {file_type}
detected: {datetime.now().isoformat()}
priority: medium
status: pending
---

## New File Dropped for Processing

**File**: `{source.name}`
**Size**: {self._format_size(file_size)}
**Type**: {file_type or 'Unknown'}
**Location**: `{source.parent}`

## Suggested Actions
- [ ] Review file contents
- [ ] Determine appropriate action
- [ ] Process or categorize the file
- [ ] Move to appropriate folder when complete

## Notes
Add any relevant notes or observations here.
"""

        action_file.write_text(content, encoding='utf-8')
        self.logger.info(f'Created action file: {action_file.name}')

    def _format_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"


def run_filesystem_watcher(vault_path: str):
    """
    Run the file system watcher.

    Args:
        vault_path: Path to the Obsidian vault
    """
    vault = Path(vault_path)
    inbox = vault / 'Inbox'
    inbox.mkdir(exist_ok=True)

    event_handler = InboxHandler(vault_path)
    observer = Observer()
    observer.schedule(event_handler, str(inbox), recursive=False)

    print(f"Starting File System Watcher...")
    print(f"Monitoring: {inbox}")
    print(f"Press Ctrl+C to stop")

    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print("\nWatcher stopped by user")

    observer.join()


if __name__ == '__main__':
    import sys

    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        # Default to current directory
        vault_path = Path(__file__).parent

    run_filesystem_watcher(vault_path)
