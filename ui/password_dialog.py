"""
Password Authentication Dialog
Provides password protection for sensitive pages.
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                              QLineEdit, QPushButton, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont


class PasswordDialog(QDialog):
    """Password authentication dialog."""

    def __init__(self, parent=None, page_name: str = "this page", settings_service=None):
        """
        Initialize password dialog.

        Args:
            parent: Parent widget
            page_name: Name of the page being protected
            settings_service: SettingsService instance for password verification
        """
        super().__init__(parent)
        self.page_name = page_name
        self.settings_service = settings_service
        self.authenticated = False
        self.init_ui()

    def init_ui(self) -> None:
        """Initialize user interface."""
        self.setWindowTitle("Authentication Required")
        self.setFixedSize(450, 280)
        self.setModal(True)

        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(40, 30, 40, 30)

        # Title
        title_label = QLabel("Password Required")
        title_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #89b4fa;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Subtitle
        subtitle = QLabel(f"Enter password to access {self.page_name}")
        subtitle.setFont(QFont("Segoe UI", 11))
        subtitle.setStyleSheet("color: #a6adc8;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        layout.addSpacing(10)

        # Password input
        password_label = QLabel("Password:")
        password_label.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        password_label.setStyleSheet("color: #cdd6f4;")
        layout.addWidget(password_label)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setMinimumHeight(45)
        self.password_input.setFont(QFont("Segoe UI", 12))
        self.password_input.setStyleSheet("""
            QLineEdit {
                background-color: #181825;
                border: 2px solid #313244;
                border-radius: 8px;
                padding: 10px;
                color: #cdd6f4;
            }
            QLineEdit:focus {
                border-color: #89b4fa;
            }
        """)
        self.password_input.returnPressed.connect(self.verify_password)
        layout.addWidget(self.password_input)

        layout.addSpacing(15)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        self.login_button = QPushButton("Unlock")
        self.login_button.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        self.login_button.setMinimumHeight(42)
        self.login_button.setStyleSheet("""
            QPushButton {
                background-color: #a6e3a1;
                color: #1e1e2e;
                border: none;
                border-radius: 8px;
                padding: 10px 30px;
            }
            QPushButton:hover {
                background-color: #94d98d;
            }
        """)
        self.login_button.clicked.connect(self.verify_password)
        button_layout.addWidget(self.login_button)

        cancel_button = QPushButton("Cancel")
        cancel_button.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        cancel_button.setMinimumHeight(42)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #89b4fa;
                border: 2px solid #89b4fa;
                border-radius: 8px;
                padding: 10px 30px;
            }
            QPushButton:hover {
                background-color: #89b4fa;
                color: #1e1e2e;
            }
        """)
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)

        layout.addLayout(button_layout)

        self.setLayout(layout)
        self.password_input.setFocus()

    def verify_password(self) -> None:
        """Verify entered password."""
        entered_password = self.password_input.text()

        # Use settings service if available, otherwise use default
        if self.settings_service:
            is_valid = self.settings_service.verify_password(entered_password)
        else:
            # Fallback to default password
            is_valid = entered_password == "admin123"

        if is_valid:
            self.authenticated = True
            self.accept()
        else:
            QMessageBox.warning(
                self,
                "Access Denied",
                "Incorrect password. Please try again."
            )
            self.password_input.clear()
            self.password_input.setFocus()

    def is_authenticated(self) -> bool:
        """
        Check if authentication was successful.

        Returns:
            True if authenticated, False otherwise
        """
        return self.authenticated
