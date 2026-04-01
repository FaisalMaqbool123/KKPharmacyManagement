"""
KK Pharmacy Management System
Main application entry point.
"""

import sys
import os
import shutil
import configparser

# Disable Qt platform themes that may cause rendering issues
os.environ["QT_QPA_PLATFORMTHEME"] = ""

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from database.db_manager import DatabaseManager
from ui.login_window import LoginWindow
from ui.main_window import MainWindow
from ui.styles import DARK_THEME
from services.settings_service import SettingsService
from services.user_service import UserService
from services.backup_scheduler import BackupScheduler


def get_app_directory():
    """
    Get the application directory.
    
    When running as a PyInstaller executable, this returns the directory
    containing the executable. When running as a script, this returns
    the directory containing the script.
    
    Returns:
        str: Absolute path to the application directory
    """
    if getattr(sys, 'frozen', False):
        # Running as compiled executable (PyInstaller)
        # sys.executable is the path to the .exe file
        app_dir = os.path.dirname(sys.executable)
    else:
        # Running as script
        app_dir = os.path.dirname(os.path.abspath(__file__))
    
    return app_dir


def get_data_directory():
    """
    Get the data directory for storing database and other writable files.
    
    Priority:
    1. Check for config.ini file (created by installer)
    2. On Windows, use %LOCALAPPDATA%/KKPharmacy
    3. On other platforms, use app directory
    
    Returns:
        str: Absolute path to the data directory
    """
    app_dir = get_app_directory()
    
    # Check for config.ini file (created by installer)
    config_path = os.path.join(app_dir, 'config.ini')
    if os.path.exists(config_path):
        try:
            config = configparser.ConfigParser()
            config.read(config_path)
            if 'Paths' in config and 'DataDir' in config['Paths']:
                data_dir = config['Paths']['DataDir']
                if os.path.exists(data_dir) or os.makedirs(data_dir, exist_ok=True) is None:
                    return data_dir
        except Exception as e:
            print(f"Error reading config.ini: {e}")
    
    if sys.platform == 'win32':
        # On Windows, use LocalAppData for user-writable storage
        local_app_data = os.environ.get('LOCALAPPDATA')
        if local_app_data:
            data_dir = os.path.join(local_app_data, 'KKPharmacy')
        else:
            # Fallback to user's home directory
            data_dir = os.path.join(os.path.expanduser('~'), 'KKPharmacy')
    else:
        # On Linux/Mac, use app directory or home directory
        data_dir = app_dir
    
    # Create the directory if it doesn't exist
    os.makedirs(data_dir, exist_ok=True)
    
    return data_dir


def initialize_database(app_dir, data_dir, db_filename='pharmacy.db'):
    """
    Initialize the database, copying from app directory if needed.
    
    This ensures the database exists in the writable data directory.
    If no database exists, it copies the template from the app directory.
    
    Args:
        app_dir: Application directory (where exe is located)
        data_dir: Data directory (writable location)
        db_filename: Name of the database file
        
    Returns:
        str: Full path to the database file
    """
    db_path = os.path.join(data_dir, db_filename)
    
    # If database doesn't exist in data directory, try to copy from app directory
    if not os.path.exists(db_path):
        # Check multiple possible source locations
        possible_sources = [
            os.path.join(app_dir, 'data', db_filename),
            os.path.join(app_dir, db_filename),
        ]
        
        for source_path in possible_sources:
            if os.path.exists(source_path):
                try:
                    print(f"Copying database from {source_path} to {db_path}")
                    shutil.copy2(source_path, db_path)
                    # Ensure the copied file is writable
                    os.chmod(db_path, 0o666)
                    break
                except Exception as e:
                    print(f"Error copying database: {e}")
    
    # Ensure database file is writable
    if os.path.exists(db_path):
        try:
            # Try to make it writable
            os.chmod(db_path, 0o666)
        except Exception as e:
            print(f"Warning: Could not set database permissions: {e}")
    
    return db_path


def main():
    """Main application entry point."""
    # Get the application directory (where the .exe or main.py is located)
    app_dir = get_app_directory()
    
    # Get the data directory (where database and writable files are stored)
    data_dir = get_data_directory()
    
    # Log directories for debugging
    print(f"Application directory: {app_dir}")
    print(f"Data directory: {data_dir}")
    print(f"Current working directory before chdir: {os.getcwd()}")
    
    # Change working directory to data directory
    # This ensures all relative paths for data files work correctly
    os.chdir(data_dir)
    
    print(f"Current working directory after chdir: {os.getcwd()}")
    
    # Create necessary subdirectories in data directory
    for subdir in ['backups', 'invoices', 'reports']:
        os.makedirs(os.path.join(data_dir, subdir), exist_ok=True)
    
    # Create application
    app = QApplication(sys.argv)
    app.setApplicationName("KK Pharmacy Management System")
    app.setApplicationVersion("1.0.0")

    # Set default font to fix rendering issues
    font = QFont("DejaVu Sans", 10)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    app.setFont(font)

    # Apply dark theme
    app.setStyleSheet(DARK_THEME)

    # Initialize database - ensures it exists in writable location
    # This handles copying from app directory if needed
    db_path = initialize_database(app_dir, data_dir, 'pharmacy.db')
    
    print(f"Database path: {db_path}")
    
    db_manager = DatabaseManager(db_path)
    settings_service = SettingsService(db_manager)
    user_service = UserService(db_manager)

    # Initialize and start backup scheduler (runs in background)
    # Backups run daily at 12:00 AM (midnight) Asia/Kolkata time
    # Retention: 10 days (automatically deletes backups older than 10 days)
    backup_scheduler = BackupScheduler(
        db_path=db_path,
        folder_id="1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S",
        retention_days=10,
        app_dir=app_dir,
        data_dir=data_dir
    )
    backup_scheduler.start(backup_time="00:00")  # Daily at 12:00 AM (midnight)
    
    # Smart startup backup: If last backup was more than 24 hours ago, backup now
    # This ensures backups happen even if computer was off at midnight
    backup_scheduler.check_and_backup_on_startup(hours=24)

    # Show login window first (with new user service)
    login_window = LoginWindow(user_service=user_service, settings_service=settings_service)
    if login_window.exec() == login_window.DialogCode.Accepted:
        if login_window.is_authenticated():
            # Get user info from login
            current_user = login_window.get_current_user()
            user_role = login_window.get_user_role()

            # Create and show main window with role and user info
            window = MainWindow(db_manager, user_role, current_user, user_service, backup_scheduler)

            # SUPERUSER/ADMIN: start on Dashboard (index 0)
            # USER: start on Billing / POS (index 2)
            if user_role in ["SUPERUSER", "ADMIN"]:
                window.show_page(0)
            else:
                window.show_page(2)

            window.show()

            # Run application
            sys.exit(app.exec())
        else:
            # Authentication failed, close application
            db_manager.close()
            sys.exit(0)
    else:
        # User cancelled login, close application
        db_manager.close()
        sys.exit(0)


if __name__ == "__main__":
    main()