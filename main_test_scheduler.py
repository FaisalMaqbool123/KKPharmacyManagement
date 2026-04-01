"""
Test version of main.py with scheduler set to run in 1 minute
Run this instead of main.py to test the scheduler
"""

import sys
import os
from datetime import datetime, timedelta

# Disable Qt platform themes that may cause rendering issues
os.environ["QT_QPA_PLATFORMTHEME"] = ""

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont
from database.db_manager import DatabaseManager
from ui.login_window import LoginWindow
from ui.main_window import MainWindow
from ui.styles import DARK_THEME
from services.settings_service import SettingsService
from services.backup_scheduler import BackupScheduler


def main():
    """Main application entry point with test scheduler."""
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

    # Initialize database - use DB_PATH from environment or default to pharmacy.db
    db_path = os.getenv("DB_PATH", "pharmacy.db")
    db_manager = DatabaseManager(db_path)
    settings_service = SettingsService(db_manager)

    # Calculate time 1 minute from now
    test_time = (datetime.now() + timedelta(minutes=1)).strftime('%H:%M')

    print("\n" + "="*70)
    print("🧪 TESTING MODE: Scheduler will run at", test_time, "(in 1 minute)")
    print("="*70 + "\n")

    # Initialize and start backup scheduler (TEST MODE - 1 minute from now)
    backup_scheduler = BackupScheduler(
        db_path=db_path,
        folder_id="1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S",
        retention_days=7
    )
    backup_scheduler.start(backup_time=test_time)  # TEST: 1 minute from now

    # Show login window first
    login_window = LoginWindow(settings_service)
    if login_window.exec() == login_window.DialogCode.Accepted:
        if login_window.is_authenticated():
            # Get user role from login
            user_role = login_window.get_user_role()

            # Create and show main window with role
            window = MainWindow(db_manager, user_role)

            # Admin: start on Dashboard (index 0)
            # User: start on Billing / POS (index 2)
            if user_role == "Admin":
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