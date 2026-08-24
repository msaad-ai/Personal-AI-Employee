"""
Startup script for AI Employee Watcher system.

This script provides a simple interface to start the file system watcher.
"""
import sys
from pathlib import Path


def main():
    """Main entry point for the watcher system."""
    print("=" * 60)
    print("AI EMPLOYEE - FILE SYSTEM WATCHER")
    print("=" * 60)
    print()

    vault_path = Path(__file__).parent
    inbox_path = vault_path / 'Inbox'

    print(f"Vault Location: {vault_path}")
    print(f"Monitoring: {inbox_path}")
    print()
    print("The watcher will:")
    print("  • Monitor the Inbox folder for new files")
    print("  • Create task files in Needs_Action folder")
    print("  • Log all activity to Logs folder")
    print()
    print("To test: Drop a file into the Inbox folder")
    print("Press Ctrl+C to stop the watcher")
    print()
    print("-" * 60)
    print()

    # Import and run the watcher
    try:
        from filesystem_watcher import run_filesystem_watcher
        run_filesystem_watcher(str(vault_path))
    except KeyboardInterrupt:
        print("\n\nWatcher stopped. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nError starting watcher: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
