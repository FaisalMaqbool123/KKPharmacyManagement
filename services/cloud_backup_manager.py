"""
Cloud Backup Manager Module
Handles Google Drive backup with service account authentication.
"""

import os
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError


class CloudBackupManager:
    """Manages Google Drive cloud backups with retention policy."""

    # Define the required scopes for Google Drive
    SCOPES = ['https://www.googleapis.com/auth/drive.file']

    def __init__(
        self,
        credentials_path: str = "credentials.json",
        folder_id: Optional[str] = None,
        retention_days: int = 7
    ):
        """
        Initialize Cloud Backup Manager.

        Args:
            credentials_path: Path to service account credentials JSON file
            folder_id: Google Drive folder ID where backups will be stored
            retention_days: Number of days to retain backups (default: 7)
        """
        self.credentials_path = credentials_path
        self.folder_id = folder_id
        self.retention_days = retention_days
        self.service = None

    def _authenticate(self) -> bool:
        """
        Authenticate with Google Drive using service account.

        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            if not os.path.exists(self.credentials_path):
                print(f"Error: Credentials file not found at {self.credentials_path}")
                return False

            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path,
                scopes=self.SCOPES
            )

            self.service = build('drive', 'v3', credentials=credentials)
            return True

        except Exception as e:
            print(f"Authentication failed: {e}")
            return False

    def create_timestamped_backup(self, db_path: str) -> Optional[str]:
        """
        Create a timestamped backup of the database using sqlite3.backup().

        Args:
            db_path: Path to the SQLite database file

        Returns:
            str: Path to the backup file, or None if failed
        """
        try:
            if not os.path.exists(db_path):
                print(f"Error: Database file not found at {db_path}")
                return None

            # Create backups directory if it doesn't exist
            backup_dir = Path("backups")
            backup_dir.mkdir(exist_ok=True)

            # Generate timestamped filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_filename = f"pharmacy_backup_{timestamp}.db"
            backup_path = backup_dir / backup_filename

            # Create backup using sqlite3.backup()
            source_conn = sqlite3.connect(db_path)
            backup_conn = sqlite3.connect(str(backup_path))

            # Perform the backup
            source_conn.backup(backup_conn)

            # Close connections
            backup_conn.close()
            source_conn.close()

            print(f"Backup created successfully: {backup_path}")
            return str(backup_path)

        except Exception as e:
            print(f"Failed to create backup: {e}")
            return None

    def upload_to_drive(self, file_path: str, folder_id: Optional[str] = None) -> Optional[str]:
        """
        Upload a file to Google Drive (supports Shared Drives).

        Args:
            file_path: Path to the file to upload
            folder_id: Google Drive folder ID (uses instance folder_id if not provided)

        Returns:
            str: File ID of uploaded file, or None if failed
        """
        try:
            # Use provided folder_id or fall back to instance folder_id
            target_folder_id = folder_id or self.folder_id

            if not target_folder_id:
                print("Error: No folder ID provided")
                return None

            # Authenticate if not already authenticated
            if self.service is None:
                if not self._authenticate():
                    return None

            # Prepare file metadata
            file_name = os.path.basename(file_path)
            file_metadata = {
                'name': file_name,
                'parents': [target_folder_id]
            }

            # Upload file
            media = MediaFileUpload(
                file_path,
                mimetype='application/x-sqlite3',
                resumable=True
            )

            # Use supportsAllDrives=True to support Shared Drives
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, createdTime',
                supportsAllDrives=True
            ).execute()

            print(f"File uploaded successfully: {file.get('name')} (ID: {file.get('id')})")
            return file.get('id')

        except HttpError as error:
            print(f"An error occurred during upload: {error}")
            return None
        except Exception as e:
            print(f"Upload failed: {e}")
            return None

    def delete_old_backups(self, folder_id: Optional[str] = None) -> int:
        """
        Delete backups older than retention_days from Google Drive.

        Args:
            folder_id: Google Drive folder ID (uses instance folder_id if not provided)

        Returns:
            int: Number of files deleted
        """
        try:
            # Use provided folder_id or fall back to instance folder_id
            target_folder_id = folder_id or self.folder_id

            if not target_folder_id:
                print("Error: No folder ID provided")
                return 0

            # Authenticate if not already authenticated
            if self.service is None:
                if not self._authenticate():
                    return 0

            # Calculate cutoff date
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            cutoff_date_str = cutoff_date.isoformat()

            # Query for old backup files
            query = (
                f"'{target_folder_id}' in parents and "
                f"name contains 'pharmacy_backup_' and "
                f"createdTime < '{cutoff_date_str}' and "
                f"trashed = false"
            )

            results = self.service.files().list(
                q=query,
                fields='files(id, name, createdTime)',
                pageSize=100,
                supportsAllDrives=True,
                includeItemsFromAllDrives=True
            ).execute()

            files = results.get('files', [])
            deleted_count = 0

            # Delete old files
            for file in files:
                try:
                    self.service.files().delete(
                        fileId=file['id'],
                        supportsAllDrives=True
                    ).execute()
                    print(f"Deleted old backup: {file['name']} (created: {file['createdTime']})")
                    deleted_count += 1
                except HttpError as error:
                    print(f"Failed to delete {file['name']}: {error}")

            if deleted_count > 0:
                print(f"Deleted {deleted_count} old backup(s)")
            else:
                print("No old backups to delete")

            return deleted_count

        except HttpError as error:
            print(f"An error occurred while listing files: {error}")
            return 0
        except Exception as e:
            print(f"Failed to delete old backups: {e}")
            return 0

    def backup_to_cloud(
        self,
        db_path: str,
        folder_id: Optional[str] = None,
        delete_local: bool = False
    ) -> bool:
        """
        Complete backup workflow: create backup, upload to Drive, delete old backups.

        Args:
            db_path: Path to the SQLite database file
            folder_id: Google Drive folder ID (uses instance folder_id if not provided)
            delete_local: Whether to delete local backup file after upload (default: False)

        Returns:
            bool: True if backup successful, False otherwise
        """
        try:
            # Step 1: Create local timestamped backup
            print("Creating local backup...")
            backup_path = self.create_timestamped_backup(db_path)
            if not backup_path:
                return False

            # Step 2: Upload to Google Drive
            print("Uploading to Google Drive...")
            file_id = self.upload_to_drive(backup_path, folder_id)
            if not file_id:
                print("Upload failed, but local backup is available at:", backup_path)
                return False

            # Step 3: Delete old backups (retention policy)
            print(f"Applying retention policy ({self.retention_days} days)...")
            self.delete_old_backups(folder_id)

            # Step 4: Optionally delete local backup
            if delete_local:
                try:
                    os.remove(backup_path)
                    print(f"Local backup file deleted: {backup_path}")
                except Exception as e:
                    print(f"Failed to delete local backup: {e}")

            print("✅ Cloud backup completed successfully!")
            return True

        except Exception as e:
            print(f"Cloud backup failed: {e}")
            return False

    def list_backups(self, folder_id: Optional[str] = None) -> List[Dict[str, str]]:
        """
        List all backups in the Google Drive folder.

        Args:
            folder_id: Google Drive folder ID (uses instance folder_id if not provided)

        Returns:
            List of dictionaries containing backup file information
        """
        try:
            # Use provided folder_id or fall back to instance folder_id
            target_folder_id = folder_id or self.folder_id

            if not target_folder_id:
                print("Error: No folder ID provided")
                return []

            # Authenticate if not already authenticated
            if self.service is None:
                if not self._authenticate():
                    return []

            # Query for backup files
            query = (
                f"'{target_folder_id}' in parents and "
                f"name contains 'pharmacy_backup_' and "
                f"trashed = false"
            )

            results = self.service.files().list(
                q=query,
                fields='files(id, name, createdTime, size)',
                orderBy='createdTime desc',
                pageSize=100,
                supportsAllDrives=True,
                includeItemsFromAllDrives=True
            ).execute()

            files = results.get('files', [])
            return files

        except HttpError as error:
            print(f"An error occurred: {error}")
            return []
        except Exception as e:
            print(f"Failed to list backups: {e}")
            return []