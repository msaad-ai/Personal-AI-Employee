"""
AI Employee - Orchestrator Startup Script

This script starts the complete AI Employee system:
1. File System Watcher (monitors Inbox)
2. Auto-processor (processes tasks automatically)
3. Dashboard updater

Usage:
    uv run python start_orchestrator.py
"""
import sys
from pathlib import Path


def main():
    """Main entry point for the orchestrator system."""
    print("=" * 60)
    print("🤖 AI EMPLOYEE - ORCHESTRATOR")
    print("=" * 60)
    print()

    vault_path = Path(__file__).parent
    inbox_path = vault_path / 'Inbox'

    print(f"📂 Vault Location: {vault_path}")
    print(f"📁 Monitoring: {inbox_path}")
    print()
    print("✨ System will:")
    print("  • Monitor Inbox folder for new files")
    print("  • Auto-create tasks in Needs_Action/")
    print("  • Auto-process tasks (no manual Qwen needed!)")
    print("  • Move completed tasks to Done/")
    print("  • Update Dashboard.md automatically")
    print("  • Log all activity to Logs/")
    print()
    print("🧪 To test: Drop a file into Inbox/")
    print("⏹️  Press Ctrl+C to stop")
    print()
    print("-" * 60)
    print()

    # Import and run the orchestrator
    try:
        from orchestrator import AIEmployeeOrchestrator
        
        orchestrator = AIEmployeeOrchestrator(str(vault_path))
        orchestrator.run()
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Orchestrator stopped. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error starting orchestrator: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
