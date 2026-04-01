"""
OAuth-based Cloud Backup Manager Module
Handles Google Drive backup with OAuth 2.0 authentication (works with regular folders).
"""

import os
import sys
import json
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, List, Dict

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError


class OAuthBackupManager:
    """Manages Google Drive cloud backups using OAuth 2.0 (for regular folders)."""

    # Define the required scopes for Google Drive
    SCOPES = ['https://www.googleapis.com/auth/drive.file']

    def __init__(
        self,
        credentials_path: str = "oauth_credentials.json",
        token_path: str = "token.json",
        folder_id: Optional[str] = None,
        retention_days: int = 10
    ):
        """
        Initialize OAuth Backup Manager.

        Args:
            credentials_path: Path to OAuth credentials JSON file
            token_path: Path to store OAuth token
            folder_id: Google Drive folder ID where backups will be stored
            retention_days: Number of days to retain backups (default: 10)
        """
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.folder_id = folder_id
        self.retention_days = retention_days
        self.service = None
        self._auth_error = None

    def _get_base_path(self):
        """Get the base path for credentials files."""
        if getattr(sys, 'frozen', False):
            # Running as compiled exe - check both exe directory and _MEIPASS
            exe_dir = os.path.dirname(sys.executable)
            meipass = getattr(sys, '_MEIPASS', exe_dir)
            return exe_dir, meipass
        else:
            # Running as script
            return os.getcwd(), os.getcwd()

    def _find_credentials_file(self) -> Optional[str]:
        """Find the OAuth credentials file in various locations."""
        exe_dir, meipass = self._get_base_path()
        
        search_paths = [
            self.credentials_path,  # As provided
            os.path.join(exe_dir, self.credentials_path),  # In exe directory
            os.path.join(meipass, self.credentials_path),  # In _MEIPASS
            os.path.join(os.getcwd(), self.credentials_path),  # In current directory
        ]
        
        for path in search_paths:
            if os.path.exists(path):
                return path
        
        return None

    def _find_token_file(self) -> str:
        """Get the token file path (prefer writable location)."""
        exe_dir, _ = self._get_base_path()
        
        # Prefer current working directory (usually data directory)
        cwd_token = os.path.join(os.getcwd(), self.token_path)
        exe_token = os.path.join(exe_dir, self.token_path)
        
        # If token exists in exe directory, use that
        if os.path.exists(exe_token):
            return exe_token
        
        # If token exists in cwd, use that
        if os.path.exists(cwd_token):
            return cwd_token
        
        # Default to cwd for new tokens
        return cwd_token

    def _authenticate(self, allow_browser: bool = True) -> bool:
        """
        Authenticate with Google Drive using OAuth 2.0.

        Args:
            allow_browser: Whether to allow browser-based authentication for new tokens

        Returns:
            bool: True if authentication successful, False otherwise
        """
        try:
            creds = None
            self._auth_error = None
            token_path = self._find_token_file()

            # Load existing token if it exists
            if os.path.exists(token_path):
                try:
                    # Try loading as JSON first (newer format)
                    with open(token_path, 'r') as token:
                        token_data = json.load(token)
                        creds = Credentials.from_authorized_user_info(token_data, self.SCOPES)
                    print(f"Loaded existing token from: {token_path}")
                except (json.JSONDecodeError, ValueError):
                    # Try loading as pickle (older format)
                    try:
                        import pickle
                        with open(token_path, 'rb') as token:
                            creds = pickle.load(token)
                        print(f"Loaded existing token (pickle format) from: {token_path}")
                    except Exception as e:
                        print(f"Could not load token file: {e}")
                        creds = None

            # If we have valid credentials, use them
            if creds and creds.valid:
                print("Using existing valid token")
                self.service = build('drive', 'v3', credentials=creds)
                return True

            # If credentials exist but are expired, try to refresh
            if creds and creds.expired and creds.refresh_token:
                try:
                    print("Refreshing expired OAuth token...")
                    creds.refresh(Request())
                    print("Token refreshed successfully!")
                    # Save the refreshed token
                    self._save_token(creds, token_path)
                    self.service = build('drive', 'v3', credentials=creds)
                    return True
                except Exception as refresh_error:
                    print(f"Token refresh failed: {refresh_error}")
                    self._auth_error = str(refresh_error)
                    # Token is invalid and can't be refreshed
                    if not allow_browser:
                        print("   Browser authentication not allowed - skipping cloud backup")
                        return False

            # No valid credentials - need browser authentication
            if not allow_browser:
                print("No valid token found - browser authentication not allowed")
                print("   Cloud backup will be skipped. Run manual backup to authenticate.")
                return False
            
            # First-time authentication - will open browser
            print("First-time authentication required - opening browser...")
            creds = self._browser_authenticate()
            if not creds:
                return False

            # Save token in JSON format (more portable than pickle)
            self._save_token(creds, token_path)
            self.service = build('drive', 'v3', credentials=creds)
            return True

        except Exception as e:
            print(f"Authentication failed: {e}")
            self._auth_error = str(e)
            return False

    def _browser_authenticate(self) -> Optional[Credentials]:
        """Perform browser-based OAuth authentication."""
        credentials_path = self._find_credentials_file()
        
        if not credentials_path:
            print(f"Error: OAuth credentials file not found")
            print(f"  Searched for: {self.credentials_path}")
            self._auth_error = "OAuth credentials file not found"
            return None

        try:
            print("Opening browser for Google authentication...")
            flow = InstalledAppFlow.from_client_secrets_file(
                credentials_path, self.SCOPES
            )
            creds = flow.run_local_server(port=0)
            print("Authentication successful!")
            return creds
        except Exception as e:
            print(f"Browser authentication failed: {e}")
            self._auth_error = str(e)
            return None

    def _save_token(self, creds: Credentials, token_path: str):
        """Save credentials to token file in JSON format."""
        try:
            token_data = {
                'token': creds.token,
                'refresh_token': creds.refresh_token,
                'token_uri': creds.token_uri,
                'client_id': creds.client_id,
                'client_secret': creds.client_secret,
                'scopes': creds.scopes
            }
            with open(token_path, 'w') as token:
                json.dump(token_data, token)
            print(f"Token saved to: {token_path}")
        except Exception as e:
            print(f"Warning: Could not save token: {e}")

    def get_auth_error(self) -> Optional[str]:
        """Get the last authentication error message."""
        return self._auth_error

    def is_authenticated(self) -> bool:
        """Check if currently authenticated."""
        return self.service is not None

    def check_token_valid(self) -> bool:
        """
        Check if a valid OAuth token exists without triggering browser authentication.
        This method only checks if the token file exists and can be refreshed.
        
        Returns:
            bool: True if valid token exists, False otherwise
        """
        try:
            token_path = self._find_token_file()
            
            if not os.path.exists(token_path):
                print("No token file found")
                return False
            
            # Try to load the token
            creds = None
            try:
                with open(token_path, 'r') as token:
                    token_data = json.load(token)
                    creds = Credentials.from_authorized_user_info(token_data, self.SCOPES)
            except (json.JSONDecodeError, ValueError) as e:
                print(f"Could not parse token file: {e}")
                return False
            
            if creds is None:
                return False
            
            # Check if token is valid
            if creds.valid:
                print("Token is valid")
                return True
            
            # Try to refresh if expired
            if creds.expired and creds.refresh_token:
                try:
                    print("Token expired, attempting refresh...")
                    creds.refresh(Request())
                    # Save the refreshed token
                    self._save_token(creds, token_path)
                    print("Token refreshed successfully")
                    return True
                except Exception as e:
                    print(f"Token refresh failed: {e}")
                    return False
            
            return False
            
        except Exception as e:
            print(f"Error checking token validity: {e}")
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

    def get_last_cloud_backup_time(self, folder_id: Optional[str] = None) -> Optional[datetime]:
        """
        Get the timestamp of the most recent backup on Google Drive.

        Args:
            folder_id: Google Drive folder ID (uses instance folder_id if not provided)

        Returns:
            datetime: Timestamp of last backup, or None if no backups found
        """
        try:
            target_folder_id = folder_id or self.folder_id

            if not target_folder_id:
                return None

            # Authenticate if not already authenticated
            if self.service is None:
                if not self._authenticate():
                    return None

            # Query for the most recent backup file
            query = (
                f"'{target_folder_id}' in parents and "
                f"name contains 'pharmacy_backup_' and "
                f"trashed = false"
            )

            results = self.service.files().list(
                q=query,
                fields='files(id, name, createdTime)',
                orderBy='createdTime desc',
                pageSize=1
            ).execute()

            files = results.get('files', [])
            
            if files:
                # Parse the createdTime from Google Drive
                created_time_str = files[0].get('createdTime')
                if created_time_str:
                    # Google Drive returns ISO format with Z suffix
                    created_time = datetime.fromisoformat(created_time_str.replace('Z', '+00:00'))
                    # Convert to local time (remove timezone info for comparison)
                    return created_time.replace(tzinfo=None)
            
            return None

        except Exception as e:
            print(f"Failed to get last cloud backup time: {e}")
            return None

    def needs_cloud_backup(self, folder_id: Optional[str] = None, hours: int = 24) -> bool:
        """
        Check if a cloud backup is needed (no backup in last N hours).

        Args:
            folder_id: Google Drive folder ID
            hours: Number of hours threshold (default: 24)

        Returns:
            bool: True if backup is needed
        """
        last_backup = self.get_last_cloud_backup_time(folder_id)
        
        if last_backup is None:
            print("No cloud backups found - backup needed")
            return True
        
        time_since_backup = datetime.now() - last_backup
        hours_since = time_since_backup.total_seconds() / 3600
        
        print(f"Last cloud backup was {hours_since:.1f} hours ago")
        
        return time_since_backup > timedelta(hours=hours)

    def get_pending_local_backups(self, hours: int = 24) -> List[str]:
        """
        Get list of local backup files that may need to be uploaded.

        Args:
            hours: Only consider backups from the last N hours

        Returns:
            List of backup file paths
        """
        backup_dir = Path("backups")
        if not backup_dir.exists():
            return []

        pending = []
        cutoff_time = datetime.now() - timedelta(hours=hours)

        for backup_file in backup_dir.glob("pharmacy_backup_*.db"):
            try:
                # Parse timestamp from filename
                # Format: pharmacy_backup_YYYYMMDD_HHMMSS.db
                filename = backup_file.stem
                timestamp_str = filename.replace("pharmacy_backup_", "")
                backup_time = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")
                
                if backup_time > cutoff_time:
                    pending.append(str(backup_file))
            except ValueError:
                continue

        # Sort by timestamp (newest first)
        pending.sort(reverse=True)
        return pending

    def upload_pending_backups(self, folder_id: Optional[str] = None) -> int:
        """
        Upload any pending local backups that haven't been uploaded to Drive.

        Args:
            folder_id: Google Drive folder ID

        Returns:
            int: Number of backups uploaded
        """
        target_folder_id = folder_id or self.folder_id
        
        if not target_folder_id:
            print("Error: No folder ID provided")
            return 0

        # Get pending local backups
        pending = self.get_pending_local_backups(hours=48)  # Check last 48 hours
        
        if not pending:
            print("No pending local backups to upload")
            return 0

        print(f"Found {len(pending)} local backup(s) to check")

        # Get list of backups already on Drive
        existing_backups = self.list_backups(target_folder_id)
        existing_names = {b['name'] for b in existing_backups}

        uploaded = 0
        for backup_path in pending:
            backup_name = os.path.basename(backup_path)
            
            if backup_name in existing_names:
                print(f"  Skipping {backup_name} - already on Drive")
                continue

            print(f"  Uploading {backup_name}...")
            file_id = self.upload_to_drive(backup_path, target_folder_id)
            
            if file_id:
                uploaded += 1
                print(f"  ✅ Uploaded {backup_name}")
            else:
                print(f"  ❌ Failed to upload {backup_name}")

        return uploaded

    def upload_to_drive(self, file_path: str, folder_id: Optional[str] = None) -> Optional[str]:
        """
        Upload a file to Google Drive using OAuth.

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

            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, createdTime'
            ).execute()

            print(f"File uploaded successfully: {file.get('name')} (ID: {file.get('id')})")
            return file.get('id')

        except HttpError as error:
            print(f"An error occurred during upload: {error}")
            return None
        except Exception as e:
            print(f"Upload failed: {e}")
            return None

    def delete_old_backups(self, folder_id: Optional[str] = None, timeout: int = 30, exclude_file_id: Optional[str] = None) -> int:
        """
        Delete backups older than retention_days from Google Drive.

        Args:
            folder_id: Google Drive folder ID (uses instance folder_id if not provided)
            timeout: Maximum seconds to spend on this operation (default: 30)
            exclude_file_id: File ID to exclude from deletion (e.g., newly uploaded file)

        Returns:
            int: Number of files deleted
        """
        import time
        start_time = time.time()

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
            cutoff_date_str = cutoff_date.isoformat() + 'Z'  # RFC 3339 format

            # Query for old backup files
            query = (
                f"'{target_folder_id}' in parents and "
                f"name contains 'pharmacy_backup_' and "
                f"createdTime < '{cutoff_date_str}' and "
                f"trashed = false"
            )

            print(f"Querying for old backups (older than {self.retention_days} days)...")
            results = self.service.files().list(
                q=query,
                fields='files(id, name, createdTime)',
                pageSize=50  # Reduced page size for faster response
            ).execute()

            files = results.get('files', [])

            # Exclude the newly uploaded file from deletion
            if exclude_file_id:
                files = [f for f in files if f['id'] != exclude_file_id]

            deleted_count = 0

            print(f"Found {len(files)} old backup(s) to delete")

            # Delete old files with timeout check
            for file in files:
                # Check timeout
                if time.time() - start_time > timeout:
                    print(f"Timeout reached after {deleted_count} deletions")
                    break

                try:
                    self.service.files().delete(fileId=file['id']).execute()
                    print(f"Deleted old backup: {file['name']}")
                    deleted_count += 1
                except HttpError as error:
                    print(f"Failed to delete {file['name']}: {error}")

            elapsed = time.time() - start_time
            print(f"Retention policy completed in {elapsed:.1f}s - deleted {deleted_count} file(s)")

            return deleted_count

        except HttpError as error:
            print(f"An error occurred while listing files: {error}")
            return 0
        except Exception as e:
            print(f"Failed to delete old backups: {e}")
            return 0

    def delete_old_local_backups(self, retention_days: Optional[int] = None) -> int:
        """
        Delete local backup files older than retention_days.

        Args:
            retention_days: Number of days to retain (uses instance retention_days if not provided)

        Returns:
            int: Number of files deleted
        """
        days = retention_days or self.retention_days
        backup_dir = Path("backups")
        
        if not backup_dir.exists():
            return 0

        cutoff_time = datetime.now() - timedelta(days=days)
        deleted_count = 0

        for backup_file in backup_dir.glob("pharmacy_backup_*.db"):
            try:
                # Parse timestamp from filename
                filename = backup_file.stem
                timestamp_str = filename.replace("pharmacy_backup_", "")
                backup_time = datetime.strptime(timestamp_str, "%Y%m%d_%H%M%S")
                
                if backup_time < cutoff_time:
                    backup_file.unlink()
                    print(f"Deleted old local backup: {backup_file.name}")
                    deleted_count += 1
            except (ValueError, OSError) as e:
                print(f"Could not process {backup_file}: {e}")

        return deleted_count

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
                print("⚠️ Backup created locally but upload to Drive failed")
                if self._auth_error:
                    print(f"   Auth error: {self._auth_error}")
                return False

            # Step 3: Delete old cloud backups (retention policy - 10 days)
            print(f"Applying cloud retention policy ({self.retention_days} days)...")
            cloud_deleted = self.delete_old_backups(folder_id, exclude_file_id=file_id)

            # Step 4: Delete old local backups (retention policy - 10 days)
            print(f"Applying local retention policy ({self.retention_days} days)...")
            local_deleted = self.delete_old_local_backups()

            # Step 5: Optionally delete current local backup
            if delete_local:
                try:
                    os.remove(backup_path)
                    print(f"Local backup file deleted: {backup_path}")
                except Exception as e:
                    print(f"Failed to delete local backup: {e}")

            print("✅ Cloud backup completed successfully!")
            print(f"   Deleted {cloud_deleted} old cloud backup(s), {local_deleted} old local backup(s)")
            return True

        except Exception as e:
            print(f"Cloud backup failed: {e}")
            return False

    def sync_pending_backups(self, db_path: str, folder_id: Optional[str] = None) -> bool:
        """
        Check if cloud backup is needed and sync any pending local backups.
        This is called on app startup to handle cases where:
        - Computer was off at midnight
        - Network was unavailable
        - Token was expired

        Args:
            db_path: Path to the database file
            folder_id: Google Drive folder ID

        Returns:
            bool: True if sync successful or not needed, False if failed
        """
        target_folder_id = folder_id or self.folder_id

        print("\n" + "="*60)
        print("🔄 Checking cloud backup status...")
        print("="*60)

        # First, try to authenticate
        if not self._authenticate():
            print("❌ Could not authenticate with Google Drive")
            if self._auth_error:
                print(f"   Error: {self._auth_error}")
            print("   Local backups will continue, cloud sync will retry later")
            return False

        # Check if we need a cloud backup
        if self.needs_cloud_backup(target_folder_id, hours=24):
            print("📤 Cloud backup needed - checking for pending local backups...")
            
            # First, try to upload any pending local backups
            uploaded = self.upload_pending_backups(target_folder_id)
            
            if uploaded > 0:
                print(f"✅ Uploaded {uploaded} pending backup(s) to Google Drive")
            else:
                # No pending backups, create a new one
                print("📝 No pending backups found, creating new backup...")
                return self.backup_to_cloud(db_path, target_folder_id)
        else:
            print("✅ Cloud backup is up to date")

        # Apply retention policy
        print(f"🗑️ Applying retention policy ({self.retention_days} days)...")
        self.delete_old_backups(target_folder_id)
        self.delete_old_local_backups()

        return True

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
                pageSize=100
            ).execute()

            files = results.get('files', [])
            return files

        except HttpError as error:
            print(f"An error occurred: {error}")
            return []
        except Exception as e:
            print(f"Failed to list backups: {e}")
            return []
