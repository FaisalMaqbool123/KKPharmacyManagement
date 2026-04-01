#!/usr/bin/env python3
"""
Test script for backup scheduler
Run this to test the automated backup immediately without waiting.
"""

from services.backup_scheduler import BackupScheduler
import time

def test_immediate_backup():
    """Test backup immediately."""
    print("\n" + "="*60)
    print("Testing Backup Scheduler")
    print("="*60 + "\n")

    # Initialize scheduler
    scheduler = BackupScheduler(
        db_path="pharmacy.db",
        folder_id="1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S",
        retention_days=7
    )

    print("📋 Running backup immediately...\n")

    # Run backup now (no need to wait for schedule)
    success = scheduler.run_backup_now()

    if success:
        print("\n✅ Backup test completed successfully!")
    else:
        print("\n❌ Backup test failed!")

    # Show status
    print("\n📊 Scheduler Status:")
    status = scheduler.get_status()
    for key, value in status.items():
        print(f"  {key}: {value}")

    print("\n" + "="*60)


def test_scheduled_backup(wait_minutes=1):
    """Test backup with actual scheduler (waits for scheduled time)."""
    from datetime import datetime, timedelta

    print("\n" + "="*60)
    print("Testing Scheduled Backup")
    print("="*60 + "\n")

    # Calculate time 1 minute from now
    scheduled_time = (datetime.now() + timedelta(minutes=wait_minutes)).strftime('%H:%M')

    print(f"⏰ Scheduling backup for: {scheduled_time} (in {wait_minutes} minute(s))")
    print("⏳ Waiting for scheduled time...\n")

    # Initialize and start scheduler
    scheduler = BackupScheduler(
        db_path="pharmacy.db",
        folder_id="1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S",
        retention_days=7
    )

    scheduler.start(backup_time=scheduled_time)

    # Wait for backup to complete (wait_minutes + 10 seconds buffer)
    print(f"💤 Sleeping for {wait_minutes * 60 + 10} seconds...")
    time.sleep(wait_minutes * 60 + 10)

    # Show status
    print("\n📊 Scheduler Status:")
    status = scheduler.get_status()
    for key, value in status.items():
        print(f"  {key}: {value}")

    scheduler.stop()
    print("\n✅ Test completed!")
    print("="*60)


if __name__ == "__main__":
    import sys

    print("\nBackup Scheduler Test Options:")
    print("1. Test immediate backup (runs now)")
    print("2. Test scheduled backup (waits 1 minute)")

    choice = input("\nChoose option (1 or 2): ").strip()

    if choice == "1":
        test_immediate_backup()
    elif choice == "2":
        test_scheduled_backup(wait_minutes=1)
    else:
        print("Invalid choice!")
        sys.exit(1)