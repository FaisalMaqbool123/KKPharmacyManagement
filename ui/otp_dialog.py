"""
OTP Verification Dialog
Popup dialog for entering and verifying TOTP codes from Google Authenticator.
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QLineEdit, QMessageBox, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from services.otp_service import OTPService


class OTPDialog(QDialog):
    """TOTP verification dialog for Google Authenticator."""

    def __init__(self, parent=None, operation: str = "Backup", otp_service: OTPService = None):
        """
        Initialize OTP dialog.

        Args:
            parent: Parent widget
            operation: Operation name (e.g., "Backup", "Restore")
            otp_service: OTPService instance
        """
        super().__init__(parent)
        self.operation = operation
        self.otp_service = otp_service or OTPService()
        self.verified = False
        self.init_ui()

    def init_ui(self):
        """Initialize user interface."""
        self.setWindowTitle(f"Security Verification - {self.operation}")
        self.setModal(True)
        self.setFixedWidth(450)

        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        # Header
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #FFF3E0;
                border: 2px solid #FF9800;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        header_layout = QVBoxLayout(header_frame)

        icon_label = QLabel("🔐")
        icon_label.setFont(QFont("DejaVu Sans", 32))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(icon_label)

        title = QLabel(f"Security Verification Required")
        title.setFont(QFont("DejaVu Sans", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: #E65100; background: transparent; border: none;")
        header_layout.addWidget(title)

        subtitle = QLabel(f"Verify your identity to proceed with {self.operation}")
        subtitle.setFont(QFont("DejaVu Sans", 10))
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #666666; background: transparent; border: none;")
        subtitle.setWordWrap(True)
        header_layout.addWidget(subtitle)

        layout.addWidget(header_frame)

        # Google Authenticator Info
        auth_info = QLabel("📱 Google Authenticator")
        auth_info.setFont(QFont("DejaVu Sans", 12, QFont.Weight.Bold))
        auth_info.setStyleSheet("color: #FF9800;")
        auth_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(auth_info)

        # OTP Input
        otp_label = QLabel("Enter 6-Digit Security Code:")
        otp_label.setFont(QFont("DejaVu Sans", 11, QFont.Weight.Bold))
        otp_label.setStyleSheet("color: #333333;")
        layout.addWidget(otp_label)

        self.otp_input = QLineEdit()
        self.otp_input.setPlaceholderText("000000")
        self.otp_input.setMaxLength(6)
        self.otp_input.setFont(QFont("DejaVu Sans", 18, QFont.Weight.Bold))
        self.otp_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.otp_input.setStyleSheet("""
            QLineEdit {
                padding: 15px;
                border: 3px solid #FF9800;
                border-radius: 10px;
                background-color: #FFF8E1;
                letter-spacing: 8px;
            }
            QLineEdit:focus {
                border-color: #F57C00;
                background-color: #FFFFFF;
            }
        """)
        layout.addWidget(self.otp_input)

        # Instructions
        self.instructions = QLabel("Enter the 6-digit code from your Google Authenticator app")
        self.instructions.setFont(QFont("DejaVu Sans", 9))
        self.instructions.setStyleSheet("color: #888888;")
        self.instructions.setWordWrap(True)
        self.instructions.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.instructions)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)

        cancel_btn = QPushButton("❌ Cancel")
        cancel_btn.setFont(QFont("DejaVu Sans", 11, QFont.Weight.Bold))
        cancel_btn.setMinimumHeight(45)
        cancel_btn.setAutoDefault(False)  # Prevent Enter key from triggering this button
        cancel_btn.setDefault(False)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #E0E0E0;
                color: #333333;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #BDBDBD;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        verify_btn = QPushButton("✅ Verify & Proceed")
        verify_btn.setFont(QFont("DejaVu Sans", 11, QFont.Weight.Bold))
        verify_btn.setMinimumHeight(45)
        verify_btn.setAutoDefault(True)  # Make this the default button for Enter key
        verify_btn.setDefault(True)
        verify_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #45A049;
            }
            QPushButton:pressed {
                background-color: #388E3C;
            }
        """)
        verify_btn.clicked.connect(self.verify_otp)
        button_layout.addWidget(verify_btn)

        layout.addLayout(button_layout)
        
        # Connect Enter key in OTP input to verify
        self.otp_input.returnPressed.connect(self.verify_otp)

    def verify_otp(self):
        """Verify entered TOTP code from Google Authenticator."""
        user_code = self.otp_input.text().strip()

        # Validate input
        if not user_code:
            QMessageBox.warning(self, "Error", "Please enter the 6-digit code")
            self.otp_input.setFocus()
            return

        if len(user_code) != 6 or not user_code.isdigit():
            QMessageBox.warning(self, "Error", "Code must be exactly 6 digits")
            self.otp_input.clear()
            self.otp_input.setFocus()
            return

        # Verify TOTP code using pyotp
        try:
            is_valid = self.otp_service.verify_totp(user_code)
        except Exception as e:
            QMessageBox.critical(
                self, "Verification Error",
                f"❌ Error verifying code:\n\n{str(e)}"
            )
            return

        if is_valid:
            self.verified = True
            # Close dialog immediately - calling code will handle next steps
            self.accept()
        else:
            QMessageBox.critical(
                self, "Wrong Code",
                "❌ The code you entered is incorrect.\n\n"
                "Please check your Google Authenticator app and try again.\n"
                "Make sure you're using the CURRENT code shown in the app."
            )
            self.otp_input.clear()
            self.otp_input.setFocus()

    def is_verified(self) -> bool:
        """Check if OTP was successfully verified."""
        return self.verified