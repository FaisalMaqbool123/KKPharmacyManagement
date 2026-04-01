"""
User Service Module
Handles user management operations with role-based access control.

Roles:
- SUPERUSER: Full system control, can manage all users
- ADMIN: Pharmacy owner, can manage staff (USER role only)
- USER: Staff member, limited access
"""

import hashlib
from typing import Dict, Any, Optional, List
from datetime import datetime
from database.db_manager import DatabaseManager


class UserService:
    """Service for managing users with role-based access control."""

    # Role hierarchy
    ROLES = ['SUPERUSER', 'ADMIN', 'USER']
    
    # Permissions by role
    PERMISSIONS = {
        'SUPERUSER': {
            'manage_superusers': True,
            'manage_admins': True,
            'manage_users': True,
            'view_all_data': True,
            'manage_inventory': True,
            'manage_settings': True,
            'view_audit_logs': True,
            'create_sales': True,
            'process_returns': True,
            'view_reports': True,
            'download_reports': True,
            'reset_any_password': True,
            'enable_disable_accounts': True,
        },
        'ADMIN': {
            'manage_superusers': False,
            'manage_admins': False,
            'manage_users': True,
            'view_all_data': True,
            'manage_inventory': True,
            'manage_settings': True,
            'view_audit_logs': False,
            'create_sales': True,
            'process_returns': True,
            'view_reports': True,
            'download_reports': True,
            'reset_any_password': False,
            'enable_disable_accounts': True,  # Only for users they created
        },
        'USER': {
            'manage_superusers': False,
            'manage_admins': False,
            'manage_users': False,
            'view_all_data': False,
            'manage_inventory': False,
            'manage_settings': False,
            'view_audit_logs': False,
            'create_sales': True,
            'process_returns': True,
            'view_reports': False,
            'download_reports': False,
            'reset_any_password': False,
            'enable_disable_accounts': False,
        }
    }

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize user service.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager

    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256."""
        return hashlib.sha256(password.encode()).hexdigest()

    def authenticate(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """
        Authenticate user with username and password.

        Args:
            username: Username
            password: Plain text password

        Returns:
            User dict if authenticated, None otherwise
        """
        password_hash = self._hash_password(password)
        query = '''
            SELECT id, username, full_name, email, phone, role, is_active, last_login
            FROM users
            WHERE username = ? AND password = ? AND is_active = 1
        '''
        results = self.db.execute_query(query, (username, password_hash))
        
        if results:
            user = results[0]
            # Update last login
            self._update_last_login(user['id'])
            # Log the login
            self.log_action(user['id'], user['username'], 'LOGIN', f"User logged in")
            return user
        return None

    def _update_last_login(self, user_id: int) -> None:
        """Update user's last login timestamp."""
        query = 'UPDATE users SET last_login = ? WHERE id = ?'
        self.db.execute_update(query, (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), user_id))

    def get_user_by_id(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Get user by ID."""
        query = '''
            SELECT id, username, full_name, email, phone, role, is_active, 
                   created_at, updated_at, last_login, created_by
            FROM users WHERE id = ?
        '''
        results = self.db.execute_query(query, (user_id,))
        return results[0] if results else None

    def get_user_by_username(self, username: str) -> Optional[Dict[str, Any]]:
        """Get user by username."""
        query = '''
            SELECT id, username, full_name, email, phone, role, is_active, 
                   created_at, updated_at, last_login, created_by
            FROM users WHERE username = ?
        '''
        results = self.db.execute_query(query, (username,))
        return results[0] if results else None

    def get_all_users(self, current_user_role: str, current_user_id: int = None) -> List[Dict[str, Any]]:
        """
        Get all users based on current user's role.

        Args:
            current_user_role: Role of the requesting user
            current_user_id: ID of the requesting user

        Returns:
            List of users the current user can see
        """
        if current_user_role == 'SUPERUSER':
            # Superuser can see all users
            query = '''
                SELECT u.id, u.username, u.full_name, u.email, u.phone, u.role, 
                       u.is_active, u.created_at, u.last_login, u.created_by,
                       c.username as created_by_username
                FROM users u
                LEFT JOIN users c ON u.created_by = c.id
                ORDER BY u.role, u.username
            '''
            return self.db.execute_query(query)
        elif current_user_role == 'ADMIN':
            # Admin can see themselves + all USER role accounts
            query = '''
                SELECT u.id, u.username, u.full_name, u.email, u.phone, u.role, 
                       u.is_active, u.created_at, u.last_login, u.created_by,
                       c.username as created_by_username
                FROM users u
                LEFT JOIN users c ON u.created_by = c.id
                WHERE u.role = 'USER' OR u.id = ?
                ORDER BY u.role DESC, u.username
            '''
            return self.db.execute_query(query, (current_user_id,))
        else:
            # Regular users can only see themselves
            query = '''
                SELECT id, username, full_name, email, phone, role, 
                       is_active, created_at, last_login, created_by
                FROM users WHERE id = ?
            '''
            return self.db.execute_query(query, (current_user_id,))

    def create_user(self, creator_id: int, creator_role: str, user_data: Dict[str, Any]) -> tuple:
        """
        Create a new user.

        Args:
            creator_id: ID of the user creating this account
            creator_role: Role of the creator
            user_data: Dictionary with username, password, full_name, email, phone, role

        Returns:
            Tuple of (success: bool, message: str, user_id: int or None)
        """
        # Validate permissions
        target_role = user_data.get('role', 'USER')
        
        if creator_role == 'USER':
            return (False, "Users cannot create other accounts", None)
        
        if creator_role == 'ADMIN' and target_role != 'USER':
            return (False, "Admins can only create USER accounts", None)
        
        if target_role == 'SUPERUSER' and creator_role != 'SUPERUSER':
            return (False, "Only Superusers can create Superuser accounts", None)

        # Check if username already exists
        existing = self.get_user_by_username(user_data['username'])
        if existing:
            return (False, "Username already exists", None)

        # Validate password
        if len(user_data.get('password', '')) < 4:
            return (False, "Password must be at least 4 characters", None)

        try:
            password_hash = self._hash_password(user_data['password'])
            query = '''
                INSERT INTO users (username, password, full_name, email, phone, role, is_active, created_by, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?)
            '''
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            params = (
                user_data['username'],
                password_hash,
                user_data['full_name'],
                user_data.get('email', ''),
                user_data.get('phone', ''),
                target_role,
                creator_id,
                now,
                now
            )
            user_id = self.db.execute_update(query, params)
            
            # Log the action
            creator = self.get_user_by_id(creator_id)
            self.log_action(
                creator_id, 
                creator['username'] if creator else 'Unknown',
                'CREATE_USER',
                f"Created user '{user_data['username']}' with role '{target_role}'"
            )
            
            return (True, f"User '{user_data['username']}' created successfully", user_id)
        except Exception as e:
            return (False, f"Failed to create user: {str(e)}", None)

    def update_user(self, updater_id: int, updater_role: str, user_id: int, user_data: Dict[str, Any]) -> tuple:
        """
        Update an existing user.

        Args:
            updater_id: ID of the user making the update
            updater_role: Role of the updater
            user_id: ID of the user to update
            user_data: Dictionary with fields to update

        Returns:
            Tuple of (success: bool, message: str)
        """
        target_user = self.get_user_by_id(user_id)
        if not target_user:
            return (False, "User not found")

        # Permission checks
        if updater_role == 'USER':
            # Users can only update their own profile (limited fields)
            if updater_id != user_id:
                return (False, "Users can only update their own profile")
            # Users can only update email and phone
            allowed_fields = ['email', 'phone']
            user_data = {k: v for k, v in user_data.items() if k in allowed_fields}
        
        elif updater_role == 'ADMIN':
            # Admins can update all USER role accounts
            if target_user['role'] != 'USER':
                return (False, "Admins can only update USER accounts")
        
        # SUPERUSER can update anyone

        try:
            # Build update query dynamically
            update_fields = []
            params = []
            
            if 'full_name' in user_data and user_data['full_name']:
                update_fields.append('full_name = ?')
                params.append(user_data['full_name'])
            
            if 'email' in user_data:
                update_fields.append('email = ?')
                params.append(user_data['email'])
            
            if 'phone' in user_data:
                update_fields.append('phone = ?')
                params.append(user_data['phone'])
            
            # Only superuser can change roles
            if 'role' in user_data and updater_role == 'SUPERUSER':
                if user_data['role'] in self.ROLES:
                    update_fields.append('role = ?')
                    params.append(user_data['role'])
            
            if not update_fields:
                return (False, "No valid fields to update")
            
            update_fields.append('updated_at = ?')
            params.append(datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
            params.append(user_id)
            
            query = f"UPDATE users SET {', '.join(update_fields)} WHERE id = ?"
            self.db.execute_update(query, tuple(params))
            
            # Log the action
            updater = self.get_user_by_id(updater_id)
            self.log_action(
                updater_id,
                updater['username'] if updater else 'Unknown',
                'UPDATE_USER',
                f"Updated user '{target_user['username']}'"
            )
            
            return (True, "User updated successfully")
        except Exception as e:
            return (False, f"Failed to update user: {str(e)}")

    def delete_user(self, deleter_id: int, deleter_role: str, user_id: int) -> tuple:
        """
        Delete a user (soft delete by deactivating).

        Args:
            deleter_id: ID of the user performing deletion
            deleter_role: Role of the deleter
            user_id: ID of the user to delete

        Returns:
            Tuple of (success: bool, message: str)
        """
        if deleter_id == user_id:
            return (False, "You cannot delete your own account")

        target_user = self.get_user_by_id(user_id)
        if not target_user:
            return (False, "User not found")

        # Permission checks
        if deleter_role == 'USER':
            return (False, "Users cannot delete accounts")
        
        if deleter_role == 'ADMIN':
            if target_user['role'] != 'USER':
                return (False, "Admins can only delete USER accounts")
            if target_user['created_by'] != deleter_id:
                return (False, "You can only delete users you created")
        
        # Prevent deleting the last superuser
        if target_user['role'] == 'SUPERUSER':
            count_query = "SELECT COUNT(*) as count FROM users WHERE role = 'SUPERUSER' AND is_active = 1"
            result = self.db.execute_query(count_query)
            if result[0]['count'] <= 1:
                return (False, "Cannot delete the last Superuser account")

        try:
            # Soft delete - just deactivate
            query = 'UPDATE users SET is_active = 0, updated_at = ? WHERE id = ?'
            self.db.execute_update(query, (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), user_id))
            
            # Log the action
            deleter = self.get_user_by_id(deleter_id)
            self.log_action(
                deleter_id,
                deleter['username'] if deleter else 'Unknown',
                'DELETE_USER',
                f"Deleted (deactivated) user '{target_user['username']}'"
            )
            
            return (True, f"User '{target_user['username']}' has been deactivated")
        except Exception as e:
            return (False, f"Failed to delete user: {str(e)}")

    def reset_password(self, resetter_id: int, resetter_role: str, user_id: int, new_password: str) -> tuple:
        """
        Reset a user's password.

        Args:
            resetter_id: ID of the user resetting the password
            resetter_role: Role of the resetter
            user_id: ID of the user whose password is being reset
            new_password: New password

        Returns:
            Tuple of (success: bool, message: str)
        """
        target_user = self.get_user_by_id(user_id)
        if not target_user:
            return (False, "User not found")

        # Permission checks
        if resetter_role == 'USER':
            # Users can only change their own password
            if resetter_id != user_id:
                return (False, "Users can only change their own password")
        
        elif resetter_role == 'ADMIN':
            # Admins can reset passwords for all USER role accounts
            if resetter_id != user_id:  # Not changing own password
                if target_user['role'] != 'USER':
                    return (False, "Admins can only reset passwords for USER accounts")
        
        # SUPERUSER can reset anyone's password

        if len(new_password) < 4:
            return (False, "Password must be at least 4 characters")

        try:
            password_hash = self._hash_password(new_password)
            query = 'UPDATE users SET password = ?, updated_at = ? WHERE id = ?'
            self.db.execute_update(query, (password_hash, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), user_id))
            
            # Log the action
            resetter = self.get_user_by_id(resetter_id)
            action = 'CHANGE_OWN_PASSWORD' if resetter_id == user_id else 'RESET_PASSWORD'
            self.log_action(
                resetter_id,
                resetter['username'] if resetter else 'Unknown',
                action,
                f"Password {'changed' if resetter_id == user_id else 'reset'} for user '{target_user['username']}'"
            )
            
            return (True, "Password updated successfully")
        except Exception as e:
            return (False, f"Failed to reset password: {str(e)}")

    def toggle_user_status(self, toggler_id: int, toggler_role: str, user_id: int) -> tuple:
        """
        Enable or disable a user account.

        Args:
            toggler_id: ID of the user toggling the status
            toggler_role: Role of the toggler
            user_id: ID of the user to toggle

        Returns:
            Tuple of (success: bool, message: str)
        """
        if toggler_id == user_id:
            return (False, "You cannot disable your own account")

        target_user = self.get_user_by_id(user_id)
        if not target_user:
            return (False, "User not found")

        # Permission checks
        if toggler_role == 'USER':
            return (False, "Users cannot enable/disable accounts")
        
        if toggler_role == 'ADMIN':
            # Admins can enable/disable all USER role accounts
            if target_user['role'] != 'USER':
                return (False, "Admins can only enable/disable USER accounts")

        # Prevent disabling the last active superuser
        if target_user['role'] == 'SUPERUSER' and target_user['is_active']:
            count_query = "SELECT COUNT(*) as count FROM users WHERE role = 'SUPERUSER' AND is_active = 1"
            result = self.db.execute_query(count_query)
            if result[0]['count'] <= 1:
                return (False, "Cannot disable the last active Superuser account")

        try:
            new_status = 0 if target_user['is_active'] else 1
            query = 'UPDATE users SET is_active = ?, updated_at = ? WHERE id = ?'
            self.db.execute_update(query, (new_status, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), user_id))
            
            status_text = 'enabled' if new_status else 'disabled'
            
            # Log the action
            toggler = self.get_user_by_id(toggler_id)
            self.log_action(
                toggler_id,
                toggler['username'] if toggler else 'Unknown',
                'TOGGLE_USER_STATUS',
                f"User '{target_user['username']}' {status_text}"
            )
            
            return (True, f"User '{target_user['username']}' has been {status_text}")
        except Exception as e:
            return (False, f"Failed to toggle user status: {str(e)}")

    def has_permission(self, role: str, permission: str) -> bool:
        """
        Check if a role has a specific permission.

        Args:
            role: User role
            permission: Permission to check

        Returns:
            True if role has permission, False otherwise
        """
        if role not in self.PERMISSIONS:
            return False
        return self.PERMISSIONS[role].get(permission, False)

    def log_action(self, user_id: int, username: str, action: str, details: str = None) -> None:
        """
        Log a user action to the audit log.

        Args:
            user_id: ID of the user performing the action
            username: Username of the user
            action: Action type (e.g., 'LOGIN', 'CREATE_USER', etc.)
            details: Additional details about the action
        """
        try:
            query = '''
                INSERT INTO audit_logs (user_id, username, action, details, created_at)
                VALUES (?, ?, ?, ?, ?)
            '''
            self.db.execute_update(query, (
                user_id,
                username,
                action,
                details,
                datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            ))
        except Exception as e:
            print(f"Failed to log action: {e}")

    def get_audit_logs(self, limit: int = 100, user_id: int = None) -> List[Dict[str, Any]]:
        """
        Get audit logs.

        Args:
            limit: Maximum number of logs to return
            user_id: Filter by user ID (optional)

        Returns:
            List of audit log entries
        """
        if user_id:
            query = '''
                SELECT id, user_id, username, action, details, created_at
                FROM audit_logs
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT ?
            '''
            return self.db.execute_query(query, (user_id, limit))
        else:
            query = '''
                SELECT id, user_id, username, action, details, created_at
                FROM audit_logs
                ORDER BY created_at DESC
                LIMIT ?
            '''
            return self.db.execute_query(query, (limit,))

    def get_user_stats(self, current_user_role: str = 'SUPERUSER', current_user_id: int = None) -> Dict[str, Any]:
        """
        Get user statistics based on current user's role.
        
        Args:
            current_user_role: Role of the requesting user
            current_user_id: ID of the requesting user
            
        Returns:
            Dictionary with user statistics
        """
        stats = {
            'total_users': 0,
            'active_users': 0,
            'inactive_users': 0,
            'superusers': 0,
            'admins': 0,
            'staff': 0
        }
        
        try:
            if current_user_role == 'SUPERUSER':
                # Superuser can see all users
                # Total users
                result = self.db.execute_query("SELECT COUNT(*) as count FROM users")
                stats['total_users'] = result[0]['count']
                
                # Active users
                result = self.db.execute_query("SELECT COUNT(*) as count FROM users WHERE is_active = 1")
                stats['active_users'] = result[0]['count']
                
                # Inactive users
                stats['inactive_users'] = stats['total_users'] - stats['active_users']
                
                # By role
                result = self.db.execute_query("SELECT COUNT(*) as count FROM users WHERE role = 'SUPERUSER'")
                stats['superusers'] = result[0]['count']
                
                result = self.db.execute_query("SELECT COUNT(*) as count FROM users WHERE role = 'ADMIN'")
                stats['admins'] = result[0]['count']
                
                result = self.db.execute_query("SELECT COUNT(*) as count FROM users WHERE role = 'USER'")
                stats['staff'] = result[0]['count']
            
            elif current_user_role == 'ADMIN':
                # Admin can see themselves + all USER role accounts
                # Total users (USER role + self)
                result = self.db.execute_query(
                    "SELECT COUNT(*) as count FROM users WHERE role = 'USER' OR id = ?",
                    (current_user_id,)
                )
                stats['total_users'] = result[0]['count']
                
                # Active users (USER role + self if active)
                result = self.db.execute_query(
                    "SELECT COUNT(*) as count FROM users WHERE is_active = 1 AND (role = 'USER' OR id = ?)",
                    (current_user_id,)
                )
                stats['active_users'] = result[0]['count']
                
                # Inactive users
                stats['inactive_users'] = stats['total_users'] - stats['active_users']
                
                # By role - Admin can only see USER role accounts + themselves
                stats['superusers'] = 0  # Admin can't see superusers
                
                # Count self as admin
                result = self.db.execute_query(
                    "SELECT COUNT(*) as count FROM users WHERE role = 'ADMIN' AND id = ?",
                    (current_user_id,)
                )
                stats['admins'] = result[0]['count']
                
                result = self.db.execute_query("SELECT COUNT(*) as count FROM users WHERE role = 'USER'")
                stats['staff'] = result[0]['count']
            
            else:
                # Regular users can only see themselves
                stats['total_users'] = 1
                stats['active_users'] = 1
                stats['inactive_users'] = 0
                stats['superusers'] = 0
                stats['admins'] = 0
                stats['staff'] = 1
            
        except Exception as e:
            print(f"Error getting user stats: {e}")
        
        return stats
