"""
License Activation Window
Shows license activation dialog on first launch.
"""

from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                              QLineEdit, QPushButton, QMessageBox, QFrame)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from security.license_manager import LicenseManager


class LicenseActivationWindow(QDialog):
    """License activation dialog."""

    def __init__(self, license_manager: LicenseManager):
        """
        Initialize license activation window.

        Args:
            license_manager: LicenseManager instance
        """
        super().__init__()
        self.license_manager = license_manager
        self.init_ui()

    def init_ui(self) -> None:
        """Initialize user interface."""
        self.setWindowTitle("License Activation - KK Pharmacy")
        self.setFixedSize(500, 400)
        self.setModal(True)

        # Main layout
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        # Title
        title_label = QLabel("License Activation Required")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # Subtitle
        subtitle = QLabel("Please enter your license key to activate the software")
        subtitle.setObjectName("subtitleLabel")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(subtitle)

        # Spacer
        layout.addSpacing(20)

        # Machine ID section
        machine_frame = QFrame()
        machine_frame.setObjectName("card")
        machine_frame.setProperty("class", "card")
        machine_layout = QVBoxLayout(machine_frame)

        machine_label = QLabel("Your Machine ID:")
        machine_label.setStyleSheet("font-weight: 600;")
        machine_layout.addWidget(machine_label)

        machine_id_label = QLabel(self.license_manager.get_machine_id())
        machine_id_label.setStyleSheet("font-size: 16px; color: #89b4fa; font-family: monospace; font-weight: 700;")
        machine_id_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        machine_layout.addWidget(machine_id_label)

        info_label = QLabel("Share this ID with your software provider to get a license key")
        info_label.setStyleSheet("font-size: 11px; color: #a6adc8;")
        info_label.setWordWrap(True)
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        machine_layout.addWidget(info_label)

        layout.addWidget(machine_frame)

        # License key input
        license_label = QLabel("License Key:")
        license_label.setStyleSheet("font-weight: 600; margin-top: 10px;")
        layout.addWidget(license_label)

        self.license_input = QLineEdit()
        self.license_input.setPlaceholderText("KKP-2026-XXXX-1YR or KKP-2026-XXXX-LIFETIME")
        self.license_input.setFont(QFont("Monospace", 11))
        layout.addWidget(self.license_input)

        # Format hint
        format_hint = QLabel("Format: KKP-YEAR-CODE-DURATION")
        format_hint.setStyleSheet("font-size: 11px; color: #a6adc8;")
        layout.addWidget(format_hint)

        # Spacer
        layout.addStretch()

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        self.activate_button = QPushButton("Activate License")
        self.activate_button.setObjectName("successButton")
        self.activate_button.clicked.connect(self.activate_license)
        button_layout.addWidget(self.activate_button)

        exit_button = QPushButton("Exit")
        exit_button.setObjectName("dangerButton")
        exit_button.clicked.connect(self.reject)
        button_layout.addWidget(exit_button)

        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Focus on input
        self.license_input.setFocus()

    def activate_license(self) -> None:
        """Handle license activation."""
        license_key = self.license_input.text().strip().upper()

        if not license_key:
            QMessageBox.warning(self, "Error", "Please enter a license key")
            return

        # Attempt activation
        success, message = self.license_manager.activate_license(license_key)

        if success:
            QMessageBox.information(self, "Success", message)
            self.accept()
        else:
            QMessageBox.critical(self, "Activation Failed", message)
            self.license_input.clear()
            self.license_input.setFocus()

    def keyPressEvent(self, event) -> None:
        """Handle key press events."""
        if event.key() == Qt.Key.Key_Return or event.key() == Qt.Key.Key_Enter:
            self.activate_license()
        elif event.key() == Qt.Key.Key_Escape:
            self.reject()
        else:
            super().keyPressEvent(event)