"""
Login Window Module
Provides username/password login screen with role-based access.
"""

import os
import sys
from pathlib import Path
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                              QLineEdit, QPushButton, QMessageBox,
                              QFrame, QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QPixmap, QColor, QIcon


class LoginWindow(QDialog):
    """Username/Password login dialog with modern UI."""

    def __init__(self, user_service=None, settings_service=None, parent=None):
        """
        Initialize login window.

        Args:
            user_service: UserService instance for authentication (new system)
            settings_service: SettingsService instance for legacy authentication
            parent: Parent widget
        """
        super().__init__(parent)
        self.user_service = user_service
        self.settings_service = settings_service
        self.authenticated = False
        self.current_user = None  # Will store the full user dict
        self.user_role = None  # Will be "SUPERUSER", "ADMIN", or "USER"
        self.init_ui()

    def get_base_paths(self):
        """Get base paths for assets (works for both development and PyInstaller)."""
        if getattr(sys, 'frozen', False):
            # Running as compiled exe
            base_path = Path(sys._MEIPASS) if hasattr(sys, '_MEIPASS') else Path(os.path.dirname(sys.executable))
            exe_dir = Path(os.path.dirname(sys.executable))
        else:
            # Running as script
            base_path = Path('.')
            exe_dir = Path('.')
        return base_path, exe_dir

    def get_logo_path(self):
        """Get the logo path, checking multiple locations."""
        base_path, exe_dir = self.get_base_paths()
        
        logo_paths = [
            exe_dir / 'assets' / 'images' / 'logo.png',
            exe_dir / 'assets' / 'images' / 'logo.jpg',
            exe_dir / 'assets' / 'images' / 'logo.jpeg',
            base_path / 'assets' / 'images' / 'logo.png',
            base_path / 'assets' / 'images' / 'logo.jpg',
            base_path / 'assets' / 'images' / 'logo.jpeg',
            Path('assets/images/logo.png'),
            Path('assets/images/logo.jpg'),
            Path('assets/images/logo.jpeg'),
        ]
        
        for logo_path in logo_paths:
            if logo_path.exists():
                return str(logo_path)
        return None

    def get_icon_path(self, icon_name):
        """Get the icon path, checking multiple locations."""
        base_path, exe_dir = self.get_base_paths()
        
        icon_paths = [
            exe_dir / 'assets' / 'icons' / icon_name,
            base_path / 'assets' / 'icons' / icon_name,
            Path('assets/icons') / icon_name,
        ]
        
        for icon_path in icon_paths:
            if icon_path.exists():
                return str(icon_path)
        return None

    def init_ui(self) -> None:
        """Initialize user interface."""
        self.setWindowTitle("KK Pharmacy - Login")
        self.setFixedSize(480, 660)
        self.setModal(True)
        
        # Main background
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a1a2e, stop:1 #16213e);
            }
        """)

        layout = QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)

        # Top section with logo
        top_section = QFrame()
        top_section.setStyleSheet("background: transparent;")
        top_layout = QVBoxLayout(top_section)
        top_layout.setContentsMargins(40, 35, 40, 22)
        top_layout.setSpacing(10)

        # Logo
        logo_path = self.get_logo_path()
        if logo_path:
            logo_label = QLabel()
            pixmap = QPixmap(logo_path)
            scaled_pixmap = pixmap.scaled(130, 130, Qt.AspectRatioMode.KeepAspectRatio,
                                          Qt.TransformationMode.SmoothTransformation)
            logo_label.setPixmap(scaled_pixmap)
            logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            logo_label.setStyleSheet("background: transparent;")
            top_layout.addWidget(logo_label)
        else:
            # Fallback text logo
            logo_text = QLabel("💊")
            logo_text.setFont(QFont("Segoe UI", 48))
            logo_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
            logo_text.setStyleSheet("background: transparent;")
            top_layout.addWidget(logo_text)

        # Welcome text
        welcome_label = QLabel("Welcome Back!")
        welcome_label.setFont(QFont("Segoe UI", 26, QFont.Weight.Bold))
        welcome_label.setStyleSheet("color: #ffffff; background: transparent;")
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_layout.addWidget(welcome_label)

        # Subtitle
        subtitle = QLabel("Sign in to KK Pharmacy Management System")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet("color: #a0a0a0; background: transparent;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setWordWrap(True)
        top_layout.addWidget(subtitle)

        layout.addWidget(top_section)

        # Login card
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #ffffff;
                border-top-left-radius: 30px;
                border-top-right-radius: 30px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(38, 38, 38, 42)
        card_layout.setSpacing(18)

        # Username input
        username_container = QVBoxLayout()
        username_container.setSpacing(8)
        
        username_label = QLabel("👤  Username")
        username_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        username_label.setStyleSheet("color: #333333; background: transparent;")
        username_container.addWidget(username_label)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setMinimumHeight(54)
        self.username_input.setFont(QFont("Segoe UI", 12))
        self.username_input.setStyleSheet("""
            QLineEdit {
                background-color: #f5f5f5;
                border: 2px solid #e0e0e0;
                border-radius: 12px;
                padding: 12px 15px;
                color: #333333;
            }
            QLineEdit:hover {
                border-color: #00A99D;
            }
            QLineEdit:focus {
                border-color: #00A99D;
                background-color: #ffffff;
            }
            QLineEdit::placeholder {
                color: #999999;
            }
        """)
        username_container.addWidget(self.username_input)
        card_layout.addLayout(username_container)

        # Password input
        password_container = QVBoxLayout()
        password_container.setSpacing(8)
        
        password_label = QLabel("🔒  Password")
        password_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        password_label.setStyleSheet("color: #333333; background: transparent;")
        password_container.addWidget(password_label)

        # Password input with show/hide button
        password_input_container = QFrame()
        password_input_container.setStyleSheet("""
            QFrame {
                background-color: #f5f5f5;
                border: 2px solid #e0e0e0;
                border-radius: 12px;
            }
            QFrame:hover {
                border-color: #00A99D;
            }
        """)
        password_input_layout = QHBoxLayout(password_input_container)
        # Add right padding so the eye button is clearly visible inside the field
        password_input_layout.setContentsMargins(0, 0, 10, 0)
        password_input_layout.setSpacing(0)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setMinimumHeight(54)
        self.password_input.setFont(QFont("Segoe UI", 12))
        self.password_input.setStyleSheet("""
            QLineEdit {
                background-color: transparent;
                border: none;
                padding: 12px 15px;
                padding-right: 50px; /* reserve space for the eye button */
                color: #333333;
            }
            QLineEdit::placeholder {
                color: #999999;
            }
        """)
        self.password_input.returnPressed.connect(self.verify_login)
        password_input_layout.addWidget(self.password_input)

        # Show/Hide password button with SVG icon
        self.show_password_btn = QPushButton()
        self.show_password_btn.setFixedSize(44, 44)
        self.show_password_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.show_password_btn.setToolTip("Show password")
        self.show_password_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                border: none;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
            QPushButton:pressed {
                background-color: #d0d0d0;
            }
        """)
        
        # Load eye_off icon (password hidden state - shows crossed eye)
        self.eye_off_icon_path = self.get_icon_path('eye_off.svg')
        self.eye_on_icon_path = self.get_icon_path('eye_on.svg')
        
        if self.eye_off_icon_path:
            self.show_password_btn.setIcon(QIcon(self.eye_off_icon_path))
            self.show_password_btn.setIconSize(QSize(28, 28))
        else:
            # Fallback to emoji if icon not found
            self.show_password_btn.setText("👁")
            self.show_password_btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    border: none;
                    border-radius: 10px;
                    font-size: 22px;
                    color: #00A99D;
                }
                QPushButton:hover {
                    background-color: #e0e0e0;
                }
                QPushButton:pressed {
                    background-color: #d0d0d0;
                }
            """)
        
        self.show_password_btn.clicked.connect(self.toggle_password_visibility)
        self.password_visible = False
        password_input_layout.addWidget(self.show_password_btn)

        password_container.addWidget(password_input_container)
        card_layout.addLayout(password_container)

        card_layout.addSpacing(10)

        # Login button
        self.login_button = QPushButton("🔓  Sign In")
        self.login_button.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        self.login_button.setMinimumHeight(60)
        self.login_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00A99D, stop:1 #00C9B7);
                color: white;
                border: none;
                border-radius: 12px;
                padding: 15px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #008F85, stop:1 #00A99D);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #007A72, stop:1 #008F85);
            }
        """)
        self.login_button.clicked.connect(self.verify_login)
        
        # Add shadow to button
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(5)
        shadow.setColor(QColor(0, 169, 157, 100))
        self.login_button.setGraphicsEffect(shadow)
        
        card_layout.addWidget(self.login_button)

        card_layout.addStretch()

        # Footer
        footer = QLabel("© 2026 KK Pharmacy Management System")
        footer.setFont(QFont("Segoe UI", 9))
        footer.setStyleSheet("color: #bbbbbb; background: transparent;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(footer)

        layout.addWidget(card, 1)

        self.setLayout(layout)
        self.username_input.setFocus()

    def verify_login(self) -> None:
        """Verify login credentials."""
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username:
            QMessageBox.warning(
                self,
                "Invalid Input",
                "Please enter a username."
            )
            self.username_input.setFocus()
            return

        if not password:
            QMessageBox.warning(
                self,
                "Invalid Input",
                "Please enter a password."
            )
            self.password_input.setFocus()
            return

        # Try new user service authentication first
        if self.user_service:
            user = self.user_service.authenticate(username, password)
            if user:
                self.authenticated = True
                self.current_user = user
                self.user_role = user['role']
                self.accept()
                return
        
        # Fallback to legacy settings-based authentication
        if self.settings_service:
            # Check admin password
            if self.settings_service.verify_role_password("Admin", password):
                self.authenticated = True
                self.current_user = {
                    'id': 0,
                    'username': 'admin',
                    'full_name': 'Administrator',
                    'role': 'ADMIN'
                }
                self.user_role = 'ADMIN'
                self.accept()
                return
            # Check user password
            if self.settings_service.verify_role_password("User", password):
                self.authenticated = True
                self.current_user = {
                    'id': 0,
                    'username': 'user',
                    'full_name': 'Staff User',
                    'role': 'USER'
                }
                self.user_role = 'USER'
                self.accept()
                return

        # Authentication failed
        QMessageBox.warning(
            self,
            "Access Denied",
            "Invalid username or password.\nPlease try again."
        )
        self.password_input.clear()
        self.password_input.setFocus()

    def toggle_password_visibility(self) -> None:
        """Toggle password visibility."""
        if self.password_visible:
            # Hide password - show crossed eye icon
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            if self.eye_off_icon_path:
                self.show_password_btn.setIcon(QIcon(self.eye_off_icon_path))
            else:
                self.show_password_btn.setText("👁")
            self.show_password_btn.setToolTip("Show password")
            self.password_visible = False
        else:
            # Show password - show open eye icon
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            if self.eye_on_icon_path:
                self.show_password_btn.setIcon(QIcon(self.eye_on_icon_path))
            else:
                self.show_password_btn.setText("🙈")
            self.show_password_btn.setToolTip("Hide password")
            self.password_visible = True

    def is_authenticated(self) -> bool:
        """
        Check if authentication was successful.

        Returns:
            True if authenticated, False otherwise
        """
        return self.authenticated

    def get_user_role(self) -> str:
        """
        Get the authenticated user's role.

        Returns:
            "SUPERUSER", "ADMIN", or "USER" or None
        """
        return self.user_role

    def get_current_user(self) -> dict:
        """
        Get the authenticated user's full information.

        Returns:
            User dictionary or None
        """
        return self.current_user
