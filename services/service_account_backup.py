"""
Service Account Backup Manager Module
Handles Google Drive backup with Service Account authentication.
Service Account tokens NEVER expire - this is the most reliable solution.
"""

import os
import sys
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError


class ServiceAccountBackupManager:
    """
    Manages Google Drive cloud backups using Service Account authentication.
    
    Service Account advantages:
    - Tokens NEVER expire
    - No user interaction required
    - Perfect for automated backups
    - Works on any computer without re-authentication
    
    Setup required:
    1. Create a Service Account in Google Cloud Console
    2. Download the JSON key file
    3. Share the Google Drive folder with the service account email
    """

    # Define the required scopes for Google Drive
    SCOPES = ['https://www.googleapis.com/auth/drive.file']

    def __init__(
        self,
        service_account_path: str = "service_account.json",
        folder_id: Optional[str] = None,
        retention_days: int = 10
    ):
        """
        Initialize Service Account Backup Manager.

        Args:
            service_account_path: Path to service account JSON key file
            folder_id: Google Drive folder ID where backups will be stored
            retention_days: Number of days to retain backups (default: 10)
        """
        self.service_account_path = service_account_path
        self.folder_id = folder_id
        self.retention_days = retention_days
        self.service = None
        self._auth_error = None

    def _get_base_path(self):
        """Get the base path for credentials files."""
        if getattr(sys, 'frozen', False):
            exe_dir = os.path.dirname(sys.executable)
            meipass = getattr(sys, '_MEIPASS', exe_dir)
            return exe_dir, meipass
        else:
            return os.getcwd(), os.getcwd()

    def _find_service_account_file(self) -> Optional[str]:
        """Find the service account file in various locations."""
        exe_dir, meipass = self._get_base_path()
        
        search_paths = [
            self.service_account_path,
            os.path.join(exe_dir, self.service_account_path),
            os.path.join(meipass, self.service_account_path),
            os.path.join(os.getcwd(), self.service_account_path),
        ]
        
        for path in search_paths:
            if os.path.exists(path):
                return path
        
        return None

    def _authenticate(self) -> bool:
        """
        Authenticate with Google Drive using Service Account.
        Service Account tokens never expire!

        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            self._auth_error = None
            
            sa_path = self._find_service_account_file()
            if not sa_path:
                self._auth_error = f"Service account file not found: {self.service_account_path}"
                print(f"❌ {self._auth_error}")
                return False

            print(f"Using service account: {sa_path}")
            
            credentials = service_account.Credentials.from_service_account_file(
                sa_path,
                scopes=self.SCOPES
            )
            
            self.service = build('drive', 'v3', credentials=credentials)
            print("✅ Service account authentication successful!")
            return True

        except Exception as e:
            self._auth_error = str(e)
            print(f"❌ Service account authentication failed: {e}")
            return False

    def get_auth_error(self) -> Optional[str]:
        """Get the last authentication error message."""
        return self._auth_error

    def is_authenticated(self) -> bool:
        """Check if currently authenticated."""
        return self.service is not None

    def create_timestamped_backup(self, db_path: str) -> Optional[str]:
        """Create a timestamped backup of the database."""
        try:
            if not os.path.exists(db_path):
                print(f"Error: Database file not found at {db_path}")
                return None

            backup_dir = Path("backups")
            backup_dir.mkdir(exist_ok=True)

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"pharmacy_backup_{timestamp}.db"
            backup_path = backup_dir / backup_filename

            source_conn = sqlite3.connect(db_path)
            backup_conn = sqlite3.connect(str(backup_path))
            source_conn.backup(backup_conn)
            backup_conn.close()
            source_conn.close()

            print(f"Backup created successfully: {backup_path}")
            return str(backup_path)

        except Exception as e:
            print(f"Failed to create backup: {e}")
            return None

    def upload_to_drive(self, file_path: str, folder_id: Optional[str] = None) -> Optional[str]:
        """Upload a file to Google Drive."""
        try:
            target_folder_id = folder_id or self.folder_id

            if not target_folder_id:
                print("Error: No folder ID provided")
                return None

            if self.service is None:
                if not self._authenticate():
                    return None

            file_name = os.path.basename(file_path)
            file_metadata = {
                'name': file_name,
                'parents': [target_folder_id]
            }

            media = MediaFileUpload(
                file_path,
                mimetype='application/x-sqlite3',
                resumable=True
            )

            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, createdTime'
            ).execute()

            print(f"File uploaded successfully: {file.get('name')} (ID: {file.get('id')})")
            return file.get('id')

        except HttpError as error:
            print(f"Upload error: {error}")
            return None
        except Exception as e:
            print(f"Upload failed: {e}")
            return None

    def delete_old_backups(self, folder_id: Optional[str] = None, timeout: int = 30) -> int:
        """Delete backups older than retention_days from Google Drive."""
        import time
        start_time = time.time()

        try:
            target_folder_id = folder_id or self.folder_id

            if not target_folder_id:
                return 0

            if self.service is None:
                if not self._authenticate():
                    return 0

            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            cutoff_date_str = cutoff_date.isoformat() + 'Z'

            query = (
                f"'{target_folder_id}' in parents and "
                f"name contains 'pharmacy_backup_' and "
                f"createdTime < '{cutoff_date_str}' and "
                f"trashed = false"
            )

            results = self.service.files().list(
                q=query,
                fields='files(id, name, createdTime)',
                pageSize=50
            ).execute()

            files = results.get('files', [])
            deleted_count = 0

            for file in files:
                if time.time() - start_time > timeout:
                    break

                try:
                    self.service.files().delete(fileId=file['id']).execute()
                    print(f"Deleted old backup: {file['name']}")
                    deleted_count += 1
                except HttpError as error:
                    print(f"Failed to delete {file['name']}: {error}")

            return deleted_count

        except Exception as e:
            print(f"Failed to delete old backups: {e}")
            return 0

    def delete_old_local_backups(self) -> int:
        """Delete local backup files older than retention_days."""
        backup_dir = Path("backups")
        if not backup_dir.exists():
            return 0

        cutoff_time = datetime.now() - timedelta(days=self.retention_days)
        deleted_count = 0

        for backup_file in backup_dir.glob("pharmacy_backup_*.db"):
            try:
                filename = backup_file.stem
                timestamp_str = filename.replace("pharmacy_backup_", "")
                backup_time = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")
                
                if backup_time < cutoff_time:
                    backup_file.unlink()
                    print(f"Deleted old local backup: {backup_file.name}")
                    deleted_count += 1
            except (ValueError, OSError):
                continue

        return deleted_count

    def backup_to_cloud(self, db_path: str, folder_id: Optional[str] = None) -> bool:
        """Complete backup workflow: create backup, upload to Drive, delete old backups."""
        try:
            print("Creating local backup...")
            backup_path = self.create_timestamped_backup(db_path)
            if not backup_path:
                return False

            print("Uploading to Google Drive...")
            file_id = self.upload_to_drive(backup_path, folder_id)
            if not file_id:
                print("⚠️ Backup created locally but upload to Drive failed")
                return False

            print(f"Applying retention policy ({self.retention_days} days)...")
            cloud_deleted = self.delete_old_backups(folder_id)
            local_deleted = self.delete_old_local_backups()

            print("✅ Cloud backup completed successfully!")
            print(f"   Deleted {cloud_deleted} old cloud backup(s), {local_deleted} old local backup(s)")
            return True

        except Exception as e:
            print(f"Cloud backup failed: {e}")
            return False

    def list_backups(self, folder_id: Optional[str] = None) -> List[Dict[str, str]]:
        """List all backups in the Google Drive folder."""
        try:
            target_folder_id = folder_id or self.folder_id

            if not target_folder_id:
                return []

            if self.service is None:
                if not self._authenticate():
                    return []

            query = (
                f"'{target_folder_id}' in parents and "
                f"name contains 'pharmacy_backup_' and "
                f"trashed = false"
            )

            results = self.service.files().list(
                q=query,
                fields='files(id, name, createdTime, size)',
                orderBy='createdTime desc',
                pageSize=100
            ).execute()

            return results.get('files', [])

        except Exception as e:
            print(f"Failed to list backups: {e}")
            return []


def check_service_account_available() -> bool:
    """Check if service account file is available."""
    search_paths = [
        "service_account.json",
        os.path.join(os.getcwd(), "service_account.json"),
    ]
    
    if getattr(sys, 'frozen', False):
        exe_dir = os.path.dirname(sys.executable)
        search_paths.append(os.path.join(exe_dir, "service_account.json"))
    
    for path in search_paths:
        if os.path.exists(path):
            return True
    
    return False
