"""
Settings Service Module
Handles application settings operations.
"""

from typing import Dict, Any, Optional
from datetime import datetime
from database.db_manager import DatabaseManager


class SettingsService:
    """Service for managing application settings."""

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize settings service.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager

    def get_settings(self) -> Optional[Dict[str, Any]]:
        """
        Get current settings.

        Returns:
            Settings dictionary or None
        """
        query = 'SELECT * FROM settings LIMIT 1'
        results = self.db.execute_query(query)
        return results[0] if results else None

    def get_admin_password(self) -> str:
        """
        Get the admin password from database.

        Returns:
            Admin password string
        """
        settings = self.get_settings()
        if settings and 'admin_password' in settings:
            return settings['admin_password']
        return 'admin123'  # Default password

    def get_user_password(self) -> str:
        """
        Get the user password from database.

        Returns:
            User password string
        """
        settings = self.get_settings()
        if settings and 'user_password' in settings:
            return settings['user_password']
        return 'user123'  # Default password

    def update_password(self, new_password: str, role: str = "Admin") -> bool:
        """
        Update password in database for specified role.

        Args:
            new_password: New password string
            role: Role to update password for ("Admin" or "User")

        Returns:
            True if successful, False otherwise
        """
        try:
            # First ensure settings row exists
            existing = self.get_settings()
            if not existing:
                # Create default settings row first
                print(f"Settings row not found, creating default settings...")
                try:
                    init_query = '''
                        INSERT INTO settings (id, pharmacy_name, phone, address, low_stock_threshold, 
                                             admin_password, user_password, updated_at)
                        VALUES (1, 'KK Pharmacy', '0300-1234567', 'Main Street, City', 10, 
                               'admin123', 'user123', ?)
                    '''
                    self.db.execute_update(init_query, (datetime.now().strftime('%Y-%m-%d %H:%M:%S'),))
                except Exception as insert_error:
                    print(f"Insert failed (may already exist): {insert_error}")
                
                # Re-fetch to confirm creation
                existing = self.get_settings()
                if not existing:
                    print("ERROR: Failed to create settings row!")
                    return False
            
            # Now update the password
            if role == "Admin":
                query = '''
                    UPDATE settings
                    SET admin_password = ?, updated_at = ?
                    WHERE id = 1
                '''
            else:  # User
                query = '''
                    UPDATE settings
                    SET user_password = ?, updated_at = ?
                    WHERE id = 1
                '''
            params = (new_password, datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            
            try:
                rows_affected = self.db.execute_update(query, params)
                print(f"Password update for {role}: {rows_affected} row(s) affected")
            except Exception as update_error:
                print(f"Update query failed: {update_error}")
                rows_affected = 0
            
            # Always verify the update by reading back
            updated_settings = self.get_settings()
            if updated_settings:
                if role == "Admin" and updated_settings.get('admin_password') == new_password:
                    print(f"Password verified successfully for {role}")
                    return True
                elif role == "User" and updated_settings.get('user_password') == new_password:
                    print(f"Password verified successfully for {role}")
                    return True
            
            # If we got here, verification failed
            print(f"WARNING: Password verification failed for {role}")
            return rows_affected > 0  # Return based on rows affected as fallback
            
        except Exception as e:
            import traceback
            print(f"Error updating password for {role}: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            return False

    def verify_password(self, password: str) -> bool:
        """
        Verify if the provided password matches the admin password.
        (Legacy method for backward compatibility)

        Args:
            password: Password to verify

        Returns:
            True if password matches, False otherwise
        """
        return password == self.get_admin_password()

    def verify_role_password(self, role: str, password: str) -> bool:
        """
        Verify if the provided password matches the password for the specified role.

        Args:
            role: Role to verify ("Admin" or "User")
            password: Password to verify

        Returns:
            True if password matches, False otherwise
        """
        if role == "Admin":
            return password == self.get_admin_password()
        else:  # User
            return password == self.get_user_password()

    def update_settings(self, settings_data: Dict[str, Any]) -> bool:
        """
        Update settings.

        Args:
            settings_data: Dictionary with pharmacy_name, phone, address, low_stock_threshold

        Returns:
            True if successful, False otherwise
        """
        try:
            # First check if settings row exists
            existing = self.get_settings()
            
            if existing:
                # Update existing settings
                query = '''
                    UPDATE settings
                    SET pharmacy_name = ?, phone = ?, address = ?, low_stock_threshold = ?,
                        updated_at = ?
                    WHERE id = 1
                '''
                params = (
                    settings_data['pharmacy_name'],
                    settings_data['phone'],
                    settings_data['address'],
                    settings_data['low_stock_threshold'],
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                )
            else:
                # Insert new settings row
                print("Settings row not found, creating new settings...")
                query = '''
                    INSERT INTO settings (id, pharmacy_name, phone, address, low_stock_threshold, 
                                         admin_password, user_password, updated_at)
                    VALUES (1, ?, ?, ?, ?, 'admin123', 'user123', ?)
                '''
                params = (
                    settings_data['pharmacy_name'],
                    settings_data['phone'],
                    settings_data['address'],
                    settings_data['low_stock_threshold'],
                    datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                )
            
            try:
                rows_affected = self.db.execute_update(query, params)
                print(f"Settings update: {rows_affected} row(s) affected")
            except Exception as update_error:
                print(f"Update query failed: {update_error}")
                rows_affected = 0
            
            # Always verify the update by reading back
            updated_settings = self.get_settings()
            if updated_settings:
                if (updated_settings.get('pharmacy_name') == settings_data['pharmacy_name'] and
                    updated_settings.get('phone') == settings_data['phone'] and
                    updated_settings.get('address') == settings_data['address']):
                    print("Settings verified successfully")
                    return True
            
            # If we got here, verification failed
            print("WARNING: Settings verification failed")
            return rows_affected > 0  # Return based on rows affected as fallback
            
        except Exception as e:
            import traceback
            print(f"Error updating settings: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            return False

    def backup_database(self, backup_path: str) -> bool:
        """
        Create database backup.

        Args:
            backup_path: Path for backup file

        Returns:
            True if successful, False otherwise
        """
        return self.db.backup_database(backup_path)

    def restore_database(self, backup_path: str) -> bool:
        """
        Restore database from backup.

        Args:
            backup_path: Path to backup file

        Returns:
            True if successful, False otherwise
        """
        return self.db.restore_database(backup_path)
