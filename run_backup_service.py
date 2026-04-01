"""
Backup Service Runner
Starts the automatic backup scheduler for daily backups at midnight.
"""

import os
import sys
import time
from datetime import datetime

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from services.backup_scheduler import BackupScheduler


def main():
    """Main entry point for backup scheduler service."""
    
    # Configuration
    DB_PATH = os.getenv("DB_PATH", "pharmacy.db")
    DRIVE_FOLDER_ID = "1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S"
    RETENTION_DAYS = 7
    BACKUP_TIME = "00:00"  # 12:00 AM Midnight
    
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Initializing backup scheduler...")
    print(f"  Database: {DB_PATH}")
    print(f"  Backup Time: {BACKUP_TIME} (Midnight)")
    print(f"  Retention: {RETENTION_DAYS} days")
    print()
    
    # Check if database exists
    if not os.path.exists(DB_PATH):
        print(f"WARNING: Database file '{DB_PATH}' not found!")
        print("Scheduler will start but backups may fail until database is created.")
        print()
    
    # Check if OAuth credentials exist
    if not os.path.exists("oauth_credentials.json"):
        print("WARNING: oauth_credentials.json not found!")
        print("Google Drive uploads will fail. See OAUTH_SETUP_INSTRUCTIONS.md")
        print()
    
    # Initialize and start scheduler
    scheduler = BackupScheduler(
        db_path=DB_PATH,
        folder_id=DRIVE_FOLDER_ID,
        retention_days=RETENTION_DAYS
    )
    
    # Start the scheduler (daily at midnight)
    scheduler.start(backup_time=BACKUP_TIME)
    
    print()
    print("=" * 60)
    print("  BACKUP SCHEDULER IS NOW RUNNING")
    print("=" * 60)
    print()
    print(f"  Next backup: {scheduler.get_status()['next_run']}")
    print()
    print("  Keep this window open for scheduled backups to work.")
    print("  Press Ctrl+C to stop.")
    print()
    print("=" * 60)
    print()
    
    try:
        # Keep the main thread alive
        while True:
            time.sleep(60)
            # Print status every hour
            if datetime.now().minute == 0:
                status = scheduler.get_status()
                print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Status: Running | Next backup: {status['next_run']}")
    
    except KeyboardInterrupt:
        print()
        print("Stopping backup scheduler...")
        scheduler.stop()
        print("Backup scheduler stopped. Goodbye!")
        sys.exit(0)


if __name__ == "__main__":
    main()
