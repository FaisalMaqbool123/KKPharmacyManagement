"""
Background Backup Scheduler for Desktop Application
Uses Python's schedule library - no external dependencies needed!

Features:
- Daily scheduled backups at midnight
- Smart startup backup: If app starts and last backup was >24 hours ago, backup immediately
- Syncs pending local backups to Google Drive if previous uploads failed
- Automatic cleanup of backups older than 10 days (both local and cloud)
- Works even if computer was off at midnight
- NO authentication prompt on startup - only when backup is actually needed
- Token is saved after first authentication and reused automatically
"""

import schedule
import time
import threading
import json
import os
from datetime import datetime, timedelta
from pathlib import Path


class BackupScheduler:
    """Manages automated daily backups in the background."""

    # File to track last backup time (persists across app restarts)
    LAST_BACKUP_FILE = "last_backup_time.json"

    def __init__(self, db_path: str, folder_id: str, retention_days: int = 10, 
                 app_dir: str = None, data_dir: str = None):
        """
        Initialize the backup scheduler.

        Args:
            db_path: Path to the database file
            folder_id: Google Drive folder ID
            retention_days: Number of days to retain backups (default: 10)
            app_dir: Application directory (where credentials are stored)
            data_dir: Data directory (where backups and data files are stored)
        """
        self.db_path = db_path
        self.folder_id = folder_id
        self.retention_days = retention_days
        self.app_dir = app_dir or os.getcwd()
        self.data_dir = data_dir or os.getcwd()
        self.running = False
        self.scheduler_thread = None
        # Initialize these BEFORE calling _load_last_backup_time
        # so they can be set by the load function
        self.last_backup_status = None
        self.last_cloud_sync_time = None
        self._backup_manager = None
        self._auth_attempted = False
        # Now load from file - this will set last_backup_time, last_backup_status, and last_cloud_sync_time
        self.last_backup_time = self._load_last_backup_time()

    def _load_last_backup_time(self) -> datetime:
        """Load last backup time from persistent storage."""
        try:
            backup_file = os.path.join(self.data_dir, self.LAST_BACKUP_FILE)
            if os.path.exists(backup_file):
                with open(backup_file, 'r') as f:
                    data = json.load(f)
                    # Also load cloud sync time
                    if 'last_cloud_sync_time' in data and data['last_cloud_sync_time']:
                        self.last_cloud_sync_time = datetime.fromisoformat(data['last_cloud_sync_time'])
                        print(f"   Loaded last_cloud_sync_time: {self.last_cloud_sync_time}")
                    if 'last_backup_status' in data:
                        self.last_backup_status = data['last_backup_status']
                        print(f"   Loaded last_backup_status: {self.last_backup_status}")
                    if 'last_backup_time' in data and data['last_backup_time']:
                        backup_time = datetime.fromisoformat(data['last_backup_time'])
                        print(f"   Loaded last_backup_time: {backup_time}")
                        return backup_time
            # Also check current directory
            if os.path.exists(self.LAST_BACKUP_FILE):
                with open(self.LAST_BACKUP_FILE, 'r') as f:
                    data = json.load(f)
                    # Also load cloud sync time
                    if 'last_cloud_sync_time' in data and data['last_cloud_sync_time']:
                        self.last_cloud_sync_time = datetime.fromisoformat(data['last_cloud_sync_time'])
                        print(f"   Loaded last_cloud_sync_time: {self.last_cloud_sync_time}")
                    if 'last_backup_status' in data:
                        self.last_backup_status = data['last_backup_status']
                        print(f"   Loaded last_backup_status: {self.last_backup_status}")
                    if 'last_backup_time' in data and data['last_backup_time']:
                        backup_time = datetime.fromisoformat(data['last_backup_time'])
                        print(f"   Loaded last_backup_time: {backup_time}")
                        return backup_time
        except Exception as e:
            print(f"Could not load last backup time: {e}")
        return None

    def _save_last_backup_time(self):
        """Save last backup time to persistent storage."""
        try:
            backup_file = os.path.join(self.data_dir, self.LAST_BACKUP_FILE)
            with open(backup_file, 'w') as f:
                json.dump({
                    'last_backup_time': self.last_backup_time.isoformat() if self.last_backup_time else None,
                    'last_backup_status': self.last_backup_status,
                    'last_cloud_sync_time': self.last_cloud_sync_time.isoformat() if self.last_cloud_sync_time else None
                }, f)
        except Exception as e:
            print(f"Could not save last backup time: {e}")

    def needs_backup(self, hours: int = 24) -> bool:
        """Check if a backup is needed (last backup was more than N hours ago)."""
        if self.last_backup_time is None:
            return True
        time_since_backup = datetime.now() - self.last_backup_time
        return time_since_backup > timedelta(hours=hours)

    def _get_backup_manager(self, allow_browser: bool = False):
        """
        Create and return a configured backup manager instance.
        
        Args:
            allow_browser: Whether to allow browser-based authentication (default: False)
        
        Returns:
            Backup manager instance or None if not available
        """
        try:
            # Try service account first (no authentication needed)
            from services.service_account_backup import ServiceAccountBackupManager, check_service_account_available
            if check_service_account_available():
                print("📌 Using Service Account authentication (no browser needed)")
                return ServiceAccountBackupManager(
                    service_account_path="service_account.json",
                    folder_id=self.folder_id,
                    retention_days=self.retention_days
                )
        except ImportError:
            pass
        
        # Fall back to OAuth (may need browser authentication)
        try:
            from services.oauth_backup_manager import OAuthBackupManager
            manager = OAuthBackupManager(
                credentials_path="oauth_credentials.json",
                token_path="token.json",
                folder_id=self.folder_id,
                retention_days=self.retention_days
            )
            # Set whether browser auth is allowed
            manager._allow_browser = allow_browser
            return manager
        except ImportError:
            print("Warning: OAuth backup manager not available")
            return None

    def _create_local_backup(self) -> str:
        """Create a local backup without cloud upload."""
        try:
            import sqlite3
            
            if not os.path.exists(self.db_path):
                print(f"Database not found: {self.db_path}")
                return None
            
            # Create backups directory
            backup_dir = Path(self.data_dir) / "backups"
            backup_dir.mkdir(exist_ok=True)
            
            # Generate timestamped filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"pharmacy_backup_{timestamp}.db"
            backup_path = backup_dir / backup_filename
            
            # Create backup using sqlite3.backup()
            source_conn = sqlite3.connect(self.db_path)
            backup_conn = sqlite3.connect(str(backup_path))
            source_conn.backup(backup_conn)
            backup_conn.close()
            source_conn.close()
            
            print(f"Local backup created: {backup_path}")
            return str(backup_path)
            
        except Exception as e:
            print(f"Failed to create local backup: {e}")
            return None

    def perform_backup(self, allow_browser: bool = False) -> bool:
        """
        Execute the backup task.
        
        Args:
            allow_browser: Whether to allow browser authentication if needed
        """
        try:
            print(f"\n{'='*60}")
            print(f"🕐 Backup started at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*60}\n")

            # Always create local backup first
            backup_path = self._create_local_backup()
            if not backup_path:
                print("❌ Failed to create local backup")
                self.last_backup_status = "Failed: Could not create local backup"
                return False

            # Update local backup time
            self.last_backup_time = datetime.now()
            self._save_last_backup_time()

            # Try to upload to Google Drive (silently, no browser prompt)
            manager = self._get_backup_manager(allow_browser=allow_browser)
            if manager:
                try:
                    # Try to authenticate without browser
                    if hasattr(manager, '_authenticate'):
                        if manager._authenticate(allow_browser=allow_browser):
                            # Upload to Drive
                            file_id = manager.upload_to_drive(backup_path, self.folder_id)
                            if file_id:
                                # Delete old backups
                                manager.delete_old_backups(self.folder_id, timeout=30, exclude_file_id=file_id)
                                manager.delete_old_local_backups()
                                self.last_cloud_sync_time = datetime.now()
                                self.last_backup_status = "Success: Uploaded to Google Drive"
                                print("✅ Backup uploaded to Google Drive")
                            else:
                                self.last_backup_status = "Partial: Local backup created, cloud upload failed"
                                print("⚠️ Local backup created, cloud upload failed")
                        else:
                            self.last_backup_status = "Partial: Local backup created, not authenticated"
                            print("⚠️ Local backup created, Google Drive not authenticated")
                    else:
                        # Service account - no authentication needed
                        file_id = manager.upload_to_drive(backup_path, self.folder_id)
                        if file_id:
                            manager.delete_old_backups(self.folder_id)
                            self.last_cloud_sync_time = datetime.now()
                            self.last_backup_status = "Success: Uploaded to Google Drive"
                except Exception as e:
                    print(f"Cloud upload failed: {e}")
                    self.last_backup_status = f"Partial: Local backup created, cloud error: {e}"
            else:
                self.last_backup_status = "Local backup only (no cloud manager)"

            self._save_last_backup_time()
            print(f"\n✅ Backup completed!")
            return True

        except Exception as e:
            print(f"❌ Backup failed: {e}")
            self.last_backup_status = f"Failed: {str(e)}"
            return False

    def _run_scheduler(self):
        """Run the scheduler in a loop (runs in background thread)."""
        print("🚀 Backup scheduler started - backups will run daily at midnight")
        while self.running:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

    def start(self, backup_time: str = "00:00"):
        """Start the background scheduler."""
        if self.running:
            print("⚠️ Scheduler is already running")
            return

        # Schedule the backup (no browser auth for scheduled backups)
        schedule.every().day.at(backup_time).do(lambda: self.perform_backup(allow_browser=False))

        # Start scheduler in background thread
        self.running = True
        self.scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        self.scheduler_thread.start()

        print(f"✅ Backup scheduler started - Daily backups at {backup_time}")
        print(f"   Retention policy: {self.retention_days} days")

    def stop(self):
        """Stop the background scheduler."""
        if not self.running:
            return
        self.running = False
        schedule.clear()
        if self.scheduler_thread:
            self.scheduler_thread.join(timeout=5)
        print("🛑 Backup scheduler stopped")

    def get_status(self) -> dict:
        """Get scheduler status."""
        return {
            'running': self.running,
            'last_backup_time': self.last_backup_time.strftime('%Y-%m-%d %H:%M:%S') if self.last_backup_time else 'Never',
            'last_backup_status': self.last_backup_status or 'No backups yet',
            'last_cloud_sync_time': self.last_cloud_sync_time.strftime('%Y-%m-%d %H:%M:%S') if self.last_cloud_sync_time else 'Never',
            'next_run': schedule.next_run().strftime('%Y-%m-%d %H:%M:%S') if schedule.next_run() else 'Not scheduled',
            'retention_days': self.retention_days
        }

    def check_and_backup_on_startup(self, hours: int = 24):
        """
        Check if backup is needed on app startup.
        DOES NOT prompt for authentication - only creates local backup if needed.
        Cloud sync happens silently in background if already authenticated.
        """
        print(f"\n{'='*60}")
        print(f"📅 Checking backup status on startup...")
        print(f"{'='*60}")
        
        if self.last_backup_time:
            time_ago = datetime.now() - self.last_backup_time
            hours_ago = time_ago.total_seconds() / 3600
            print(f"   Last backup: {hours_ago:.1f} hours ago")
        else:
            print(f"   Last backup: Never")

        # Run backup check in background (no browser auth)
        sync_thread = threading.Thread(
            target=self._startup_backup, 
            args=(hours,), 
            daemon=True
        )
        sync_thread.start()

    def _startup_backup(self, hours: int = 24):
        """Perform startup backup check (runs in background thread)."""
        try:
            # Small delay to let the app fully start
            time.sleep(3)
            
            # Only backup if needed
            if self.needs_backup(hours):
                print(f"\n📝 Backup needed (last backup > {hours} hours ago)")
                # Create local backup, try cloud upload silently (no browser)
                self.perform_backup(allow_browser=False)
            else:
                print("✅ Backup is up to date")
                
        except Exception as e:
            print(f"Startup backup check failed: {e}")

    def run_backup_now(self, allow_browser: bool = True) -> bool:
        """
        Manually trigger a backup immediately.
        This is the ONLY method that should allow browser authentication.
        
        Args:
            allow_browser: Whether to allow browser auth (default: True for manual backups)
        """
        print("🔄 Running manual backup...")
        return self.perform_backup(allow_browser=allow_browser)

    def is_google_authenticated(self) -> bool:
        """
        Check if Google Drive authentication token exists and is valid.
        This does NOT trigger browser authentication - just checks existing token.
        
        Returns:
            bool: True if valid token exists, False otherwise
        """
        try:
            from services.oauth_backup_manager import OAuthBackupManager
            manager = OAuthBackupManager(
                credentials_path="oauth_credentials.json",
                token_path="token.json",
                folder_id=self.folder_id,
                retention_days=self.retention_days
            )
            # Check if token exists and can be loaded/refreshed without browser
            return manager.check_token_valid()
        except Exception as e:
            print(f"Error checking Google authentication: {e}")
            return False

    def needs_cloud_backup(self, hours: int = 24) -> bool:
        """
        Check if cloud backup is needed (last cloud sync was more than N hours ago).
        
        Args:
            hours: Number of hours threshold
            
        Returns:
            bool: True if cloud backup is needed
        """
        if self.last_cloud_sync_time is None:
            return True
        time_since_sync = datetime.now() - self.last_cloud_sync_time
        return time_since_sync > timedelta(hours=hours)

    def has_token_file(self) -> bool:
        """
        Check if OAuth token file exists (quick local check, no network call).
        
        Returns:
            bool: True if token file exists
        """
        token_paths = [
            os.path.join(self.data_dir, "token.json"),
            os.path.join(self.app_dir, "token.json"),
            "token.json"
        ]
        for path in token_paths:
            if os.path.exists(path):
                return True
        return False

    def get_hours_since_cloud_sync(self) -> float:
        """
        Get the number of hours since the last cloud sync.
        
        Returns:
            float: Hours since last sync, or -1 if never synced
        """
        if self.last_cloud_sync_time is None:
            return -1
        time_since_sync = datetime.now() - self.last_cloud_sync_time
        return time_since_sync.total_seconds() / 3600
