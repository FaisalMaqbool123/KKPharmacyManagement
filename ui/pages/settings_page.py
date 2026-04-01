"""
Settings Page Module
Application settings and configuration.
Password can only be changed from this page.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QLineEdit, QSpinBox, QMessageBox,
                              QFormLayout, QFrame, QFileDialog, QScrollArea,
                              QGraphicsDropShadowEffect, QSizePolicy, QDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor
from datetime import datetime
from pathlib import Path

from services.settings_service import SettingsService
from services.oauth_backup_manager import OAuthBackupManager
from services.otp_service import OTPService
from ui.otp_dialog import OTPDialog


class SettingsPage(QWidget):
    """Settings and configuration page."""

    def __init__(self, settings_service: SettingsService):
        """
        Initialize settings page.

        Args:
            settings_service: SettingsService instance
        """
        super().__init__()
        self.settings_service = settings_service
        self._backup_in_progress = False  # Flag to prevent double-clicks during backup
        self._restore_in_progress = False  # Flag to prevent double-clicks during restore
        self._pending_timer = None  # Keep reference to timer to prevent garbage collection
        self.init_ui()

    def add_shadow(self, widget, blur=15, offset=3, color=QColor(0, 0, 0, 25)):
        """Add drop shadow effect to widget."""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(blur)
        shadow.setXOffset(offset)
        shadow.setYOffset(offset)
        shadow.setColor(color)
        widget.setGraphicsEffect(shadow)

    def init_ui(self) -> None:
        """Initialize user interface."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Scroll area
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background-color: #F5F5F5; border: none; }")

        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background-color: #F5F5F5;")
        layout = QVBoxLayout(scroll_widget)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Header
        header = QHBoxLayout()
        header.setSpacing(15)
        
        icon_label = QLabel("⚙️")
        icon_label.setFont(QFont("DejaVu Sans", 28))
        icon_label.setStyleSheet("background: transparent; border: none;")
        header.addWidget(icon_label)
        
        title_section = QVBoxLayout()
        title_label = QLabel("Settings")
        title_label.setFont(QFont("DejaVu Sans", 26, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #1a1a2e; background: transparent; border: none;")
        title_section.addWidget(title_label)
        
        subtitle = QLabel("Manage your pharmacy settings and preferences")
        subtitle.setFont(QFont("DejaVu Sans", 11))
        subtitle.setStyleSheet("color: #666666; background: transparent; border: none;")
        title_section.addWidget(subtitle)
        
        header.addLayout(title_section)
        header.addStretch()
        layout.addLayout(header)

        # Settings cards in a grid-like layout
        cards_layout = QVBoxLayout()
        cards_layout.setSpacing(20)

        # Row 1: Pharmacy Info and Security side by side
        row1 = QHBoxLayout()
        row1.setSpacing(20)
        row1.addWidget(self.create_pharmacy_info_card())
        row1.addWidget(self.create_security_card())
        cards_layout.addLayout(row1)

        # Row 2: Database Management (full width)
        cards_layout.addWidget(self.create_database_card())

        layout.addLayout(cards_layout)
        layout.addStretch()

        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)

        self.load_settings()

    def create_pharmacy_info_card(self) -> QFrame:
        """Create pharmacy information settings card."""
        card = QFrame()
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: none;
                border-radius: 16px;
            }
        """)
        self.add_shadow(card)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Header
        header = QHBoxLayout()
        icon = QLabel("🏪")
        icon.setFont(QFont("DejaVu Sans", 24))
        icon.setStyleSheet("background: transparent; border: none;")
        header.addWidget(icon)
        
        title = QLabel("Pharmacy Information")
        title.setFont(QFont("DejaVu Sans", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #00A99D; background: transparent; border: none;")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        # Form
        form_widget = QWidget()
        form_widget.setStyleSheet("background: transparent;")
        form_layout = QVBoxLayout(form_widget)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(15)

        # Pharmacy Name
        form_layout.addWidget(self.create_form_field(
            "Pharmacy Name", "pharmacy_name", "Enter pharmacy name", "🏥"
        ))

        # Phone
        form_layout.addWidget(self.create_form_field(
            "Phone Number", "phone", "Enter phone number", "📞"
        ))

        # Address
        form_layout.addWidget(self.create_form_field(
            "Address", "address", "Enter address", "📍"
        ))

        # Low Stock Threshold
        threshold_container = QWidget()
        threshold_container.setStyleSheet("background: transparent;")
        threshold_layout = QVBoxLayout(threshold_container)
        threshold_layout.setContentsMargins(0, 0, 0, 0)
        threshold_layout.setSpacing(5)
        
        threshold_label = QLabel("📦 Low Stock Threshold")
        threshold_label.setFont(QFont("DejaVu Sans", 10, QFont.Weight.Bold))
        threshold_label.setStyleSheet("color: #555555; background: transparent; border: none;")
        threshold_layout.addWidget(threshold_label)
        
        threshold_desc = QLabel("Items with stock below this number will be marked as low stock")
        threshold_desc.setFont(QFont("DejaVu Sans", 9))
        threshold_desc.setStyleSheet("color: #888888; background: transparent; border: none;")
        threshold_layout.addWidget(threshold_desc)
        
        self.threshold_input = QLineEdit()
        self.threshold_input.setPlaceholderText("Enter threshold (e.g., 10)")
        self.threshold_input.setFont(QFont("DejaVu Sans", 12))
        self.threshold_input.setMinimumHeight(45)
        self.threshold_input.setStyleSheet("""
            QLineEdit {
                background-color: #F8F9FA;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 8px 15px;
                color: #333333;
            }
            QLineEdit:focus {
                border-color: #00A99D;
                background-color: #FFFFFF;
            }
            QLineEdit::placeholder {
                color: #AAAAAA;
            }
        """)
        threshold_layout.addWidget(self.threshold_input)
        form_layout.addWidget(threshold_container)

        layout.addWidget(form_widget)

        # Save Button
        save_btn = QPushButton("💾  Save Settings")
        save_btn.setFont(QFont("DejaVu Sans", 12, QFont.Weight.Bold))
        save_btn.setMinimumHeight(50)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #00A99D;
                color: white;
                border: none;
                border-radius: 12px;
                padding: 12px 30px;
            }
            QPushButton:hover {
                background-color: #008F85;
            }
            QPushButton:pressed {
                background-color: #007A72;
            }
        """)
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)

        return card

    def create_security_card(self) -> QFrame:
        """Create security settings card with Admin and User password sections."""
        card = QFrame()
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: none;
                border-radius: 16px;
            }
        """)
        self.add_shadow(card)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        # Header
        header = QHBoxLayout()
        icon = QLabel("🔐")
        icon.setFont(QFont("DejaVu Sans", 24))
        icon.setStyleSheet("background: transparent; border: none;")
        header.addWidget(icon)
        
        title = QLabel("Security Settings")
        title.setFont(QFont("DejaVu Sans", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #E67E22; background: transparent; border: none;")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        # ===== ADMIN PASSWORD SECTION =====
        admin_section = QFrame()
        admin_section.setStyleSheet("""
            QFrame {
                background-color: #FFF5E6;
                border: 1px solid #F7941D;
                border-radius: 10px;
            }
        """)
        admin_layout = QVBoxLayout(admin_section)
        admin_layout.setContentsMargins(15, 15, 15, 15)
        admin_layout.setSpacing(10)

        admin_title = QLabel("👑 Admin Password")
        admin_title.setFont(QFont("DejaVu Sans", 12, QFont.Weight.Bold))
        admin_title.setStyleSheet("color: #E67E22; background: transparent; border: none;")
        admin_layout.addWidget(admin_title)

        # Admin Current Password
        admin_layout.addWidget(self.create_password_field(
            "Current Admin Password", "admin_current_password", "Enter current admin password", "🔑"
        ))

        # Admin New Password
        admin_layout.addWidget(self.create_password_field(
            "New Admin Password", "admin_new_password", "Enter new admin password (min 4 chars)", "🔒"
        ))

        # Admin Confirm Password
        admin_layout.addWidget(self.create_password_field(
            "Confirm Admin Password", "admin_confirm_password", "Confirm new admin password", "✅"
        ))

        # Change Admin Password Button
        change_admin_btn = QPushButton("🔄  Change Admin Password")
        change_admin_btn.setFont(QFont("DejaVu Sans", 11, QFont.Weight.Bold))
        change_admin_btn.setMinimumHeight(45)
        change_admin_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        change_admin_btn.setStyleSheet("""
            QPushButton {
                background-color: #E67E22;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #D35400;
            }
            QPushButton:pressed {
                background-color: #BA4A00;
            }
        """)
        change_admin_btn.clicked.connect(self.change_admin_password)
        admin_layout.addWidget(change_admin_btn)

        layout.addWidget(admin_section)

        # ===== USER PASSWORD SECTION =====
        user_section = QFrame()
        user_section.setStyleSheet("""
            QFrame {
                background-color: #E8F8F5;
                border: 1px solid #16A085;
                border-radius: 10px;
            }
        """)
        user_layout = QVBoxLayout(user_section)
        user_layout.setContentsMargins(15, 15, 15, 15)
        user_layout.setSpacing(10)

        user_title = QLabel("👤 User Password")
        user_title.setFont(QFont("DejaVu Sans", 12, QFont.Weight.Bold))
        user_title.setStyleSheet("color: #16A085; background: transparent; border: none;")
        user_layout.addWidget(user_title)

        # User Current Password
        user_layout.addWidget(self.create_password_field(
            "Current User Password", "user_current_password", "Enter current user password", "🔑"
        ))

        # User New Password
        user_layout.addWidget(self.create_password_field(
            "New User Password", "user_new_password", "Enter new user password (min 4 chars)", "🔒"
        ))

        # User Confirm Password
        user_layout.addWidget(self.create_password_field(
            "Confirm User Password", "user_confirm_password", "Confirm new user password", "✅"
        ))

        # Change User Password Button
        change_user_btn = QPushButton("🔄  Change User Password")
        change_user_btn.setFont(QFont("DejaVu Sans", 11, QFont.Weight.Bold))
        change_user_btn.setMinimumHeight(45)
        change_user_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        change_user_btn.setStyleSheet("""
            QPushButton {
                background-color: #16A085;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #138D75;
            }
            QPushButton:pressed {
                background-color: #117A65;
            }
        """)
        change_user_btn.clicked.connect(self.change_user_password)
        user_layout.addWidget(change_user_btn)

        layout.addWidget(user_section)

        return card

    def create_database_card(self) -> QFrame:
        """Create database management card."""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: none;
                border-radius: 16px;
            }
        """)
        self.add_shadow(card)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Header
        header = QHBoxLayout()
        icon = QLabel("💾")
        icon.setFont(QFont("DejaVu Sans", 24))
        icon.setStyleSheet("background: transparent; border: none;")
        header.addWidget(icon)
        
        title_section = QVBoxLayout()
        title = QLabel("Database Management")
        title.setFont(QFont("DejaVu Sans", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #3498DB; background: transparent; border: none;")
        title_section.addWidget(title)
        
        subtitle = QLabel("Backup and restore your pharmacy database to keep your data safe")
        subtitle.setFont(QFont("DejaVu Sans", 10))
        subtitle.setStyleSheet("color: #888888; background: transparent; border: none;")
        title_section.addWidget(subtitle)
        
        header.addLayout(title_section)
        header.addStretch()
        layout.addLayout(header)

        # Buttons row
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(20)

        # Backup Button Card
        self.backup_card = self.create_action_card(
            "📤", "Create Backup", "Save a copy of your database",
            "#27AE60", "#EAFAF1", self.create_backup
        )
        buttons_layout.addWidget(self.backup_card)

        # Restore Button Card
        restore_card = self.create_action_card(
            "📥", "Restore Backup", "Restore from a backup file",
            "#E74C3C", "#FDEDEC", self.restore_backup
        )
        buttons_layout.addWidget(restore_card)

        buttons_layout.addStretch()
        layout.addLayout(buttons_layout)

        # Warning note
        warning = QFrame()
        warning.setStyleSheet("""
            QFrame {
                background-color: #FFF3CD;
                border: 1px solid #FFEEBA;
                border-radius: 10px;
            }
        """)
        warning_layout = QHBoxLayout(warning)
        warning_layout.setContentsMargins(15, 12, 15, 12)
        
        warning_icon = QLabel("⚠️")
        warning_icon.setFont(QFont("DejaVu Sans", 14))
        warning_icon.setStyleSheet("background: transparent; border: none;")
        warning_layout.addWidget(warning_icon)
        
        warning_text = QLabel("Restoring a backup will replace ALL current data. Make sure to backup first!")
        warning_text.setFont(QFont("DejaVu Sans", 10))
        warning_text.setStyleSheet("color: #856404; background: transparent; border: none;")
        warning_text.setWordWrap(True)
        warning_layout.addWidget(warning_text)
        
        layout.addWidget(warning)

        return card

    def create_form_field(self, label_text, field_name, placeholder, icon) -> QWidget:
        """Create a styled form field."""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        label = QLabel(f"{icon} {label_text}")
        label.setFont(QFont("DejaVu Sans", 10, QFont.Weight.Bold))
        label.setStyleSheet("color: #555555; background: transparent; border: none;")
        layout.addWidget(label)

        input_field = QLineEdit()
        input_field.setPlaceholderText(placeholder)
        input_field.setFont(QFont("DejaVu Sans", 12))
        input_field.setMinimumHeight(45)
        input_field.setStyleSheet("""
            QLineEdit {
                background-color: #F8F9FA;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 8px 15px;
                color: #333333;
            }
            QLineEdit:focus {
                border-color: #00A99D;
                background-color: #FFFFFF;
            }
            QLineEdit::placeholder {
                color: #AAAAAA;
            }
        """)
        layout.addWidget(input_field)

        # Store reference
        setattr(self, f"{field_name}_input", input_field)

        return container

    def create_password_field(self, label_text, field_name, placeholder, icon) -> QWidget:
        """Create a styled password field."""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)

        label = QLabel(f"{icon} {label_text}")
        label.setFont(QFont("DejaVu Sans", 10, QFont.Weight.Bold))
        label.setStyleSheet("color: #555555; background: transparent; border: none;")
        layout.addWidget(label)

        input_field = QLineEdit()
        input_field.setPlaceholderText(placeholder)
        input_field.setEchoMode(QLineEdit.EchoMode.Password)
        input_field.setFont(QFont("DejaVu Sans", 12))
        input_field.setMinimumHeight(45)
        input_field.setStyleSheet("""
            QLineEdit {
                background-color: #F8F9FA;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 8px 15px;
                color: #333333;
            }
            QLineEdit:focus {
                border-color: #E67E22;
                background-color: #FFFFFF;
            }
            QLineEdit::placeholder {
                color: #AAAAAA;
            }
        """)
        layout.addWidget(input_field)

        # Store reference
        setattr(self, f"{field_name}_input", input_field)

        return container

    def create_action_card(self, icon, title, subtitle, color, bg_color, callback) -> QFrame:
        """Create an action button card."""
        card = QFrame()
        card.setFixedSize(220, 120)
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border: 2px solid {color};
                border-radius: 16px;
            }}
            QFrame:hover {{
                background-color: {color}15;
            }}
        """)
        
        # Use mouseReleaseEvent instead of mousePressEvent to prevent double triggers
        def on_click(event):
            # Only trigger on left mouse button release
            if event.button() == Qt.MouseButton.LeftButton:
                # Accept the event to prevent it from propagating
                event.accept()
                callback()
        card.mouseReleaseEvent = on_click

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 15, 20, 15)
        layout.setSpacing(8)

        # Icon and title row
        header = QHBoxLayout()
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("DejaVu Sans", 24))
        icon_label.setStyleSheet("background: transparent; border: none;")
        header.addWidget(icon_label)
        header.addStretch()
        layout.addLayout(header)

        title_label = QLabel(title)
        title_label.setFont(QFont("DejaVu Sans", 13, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        layout.addWidget(title_label)

        subtitle_label = QLabel(subtitle)
        subtitle_label.setFont(QFont("DejaVu Sans", 9))
        subtitle_label.setStyleSheet("color: #888888; background: transparent; border: none;")
        subtitle_label.setWordWrap(True)
        layout.addWidget(subtitle_label)

        return card

    def load_settings(self) -> None:
        """Load current settings from database."""
        settings = self.settings_service.get_settings()
        if settings:
            self.pharmacy_name_input.setText(settings.get('pharmacy_name', ''))
            self.phone_input.setText(settings.get('phone', ''))
            self.address_input.setText(settings.get('address', ''))
            self.threshold_input.setText(str(settings.get('low_stock_threshold', 10)))

    def save_settings(self) -> None:
        """Save settings to database."""
        if not self.pharmacy_name_input.text().strip():
            QMessageBox.warning(self, "Validation Error", "Please enter pharmacy name")
            return

        if not self.phone_input.text().strip():
            QMessageBox.warning(self, "Validation Error", "Please enter phone number")
            return

        if not self.address_input.text().strip():
            QMessageBox.warning(self, "Validation Error", "Please enter address")
            return

        # Validate threshold
        threshold_text = self.threshold_input.text().strip()
        if not threshold_text:
            QMessageBox.warning(self, "Validation Error", "Please enter low stock threshold")
            return

        try:
            threshold_value = int(threshold_text)
            if threshold_value < 1:
                QMessageBox.warning(self, "Validation Error", "Low stock threshold must be at least 1")
                return
            if threshold_value > 1000:
                QMessageBox.warning(self, "Validation Error", "Low stock threshold cannot exceed 1000")
                return
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "Low stock threshold must be a valid number")
            return

        settings_data = {
            'pharmacy_name': self.pharmacy_name_input.text().strip(),
            'phone': self.phone_input.text().strip(),
            'address': self.address_input.text().strip(),
            'low_stock_threshold': threshold_value
        }

        if self.settings_service.update_settings(settings_data):
            QMessageBox.information(self, "Success", "✅ Settings saved successfully!")
        else:
            QMessageBox.critical(self, "Error", "Failed to save settings")

    def change_admin_password(self) -> None:
        """Change the admin password - saves to database."""
        current_password = self.admin_current_password_input.text()
        new_password = self.admin_new_password_input.text()
        confirm_password = self.admin_confirm_password_input.text()

        # Validate current password
        if not current_password:
            QMessageBox.warning(self, "Validation Error", "Please enter current admin password")
            return

        if not self.settings_service.verify_role_password("Admin", current_password):
            QMessageBox.warning(self, "Error", "Current admin password is incorrect")
            self.admin_current_password_input.clear()
            self.admin_current_password_input.setFocus()
            return

        # Validate new password
        if not new_password:
            QMessageBox.warning(self, "Validation Error", "Please enter new admin password")
            return

        if len(new_password) < 4:
            QMessageBox.warning(self, "Validation Error", "Password must be at least 4 characters")
            return

        # Validate confirmation
        if new_password != confirm_password:
            QMessageBox.warning(self, "Validation Error", "New passwords do not match")
            self.admin_confirm_password_input.clear()
            self.admin_confirm_password_input.setFocus()
            return

        # Update password in database
        if self.settings_service.update_password(new_password, "Admin"):
            # Clear fields
            self.admin_current_password_input.clear()
            self.admin_new_password_input.clear()
            self.admin_confirm_password_input.clear()

            QMessageBox.information(
                self, "Success", 
                "✅ Admin password changed successfully!\n\n"
                "The new password will be required for admin login."
            )
        else:
            QMessageBox.critical(self, "Error", "Failed to update admin password")

    def change_user_password(self) -> None:
        """Change the user password - saves to database."""
        current_password = self.user_current_password_input.text()
        new_password = self.user_new_password_input.text()
        confirm_password = self.user_confirm_password_input.text()

        # Validate current password
        if not current_password:
            QMessageBox.warning(self, "Validation Error", "Please enter current user password")
            return

        if not self.settings_service.verify_role_password("User", current_password):
            QMessageBox.warning(self, "Error", "Current user password is incorrect")
            self.user_current_password_input.clear()
            self.user_current_password_input.setFocus()
            return

        # Validate new password
        if not new_password:
            QMessageBox.warning(self, "Validation Error", "Please enter new user password")
            return

        if len(new_password) < 4:
            QMessageBox.warning(self, "Validation Error", "Password must be at least 4 characters")
            return

        # Validate confirmation
        if new_password != confirm_password:
            QMessageBox.warning(self, "Validation Error", "New passwords do not match")
            self.user_confirm_password_input.clear()
            self.user_confirm_password_input.setFocus()
            return

        # Update password in database
        if self.settings_service.update_password(new_password, "User"):
            # Clear fields
            self.user_current_password_input.clear()
            self.user_new_password_input.clear()
            self.user_confirm_password_input.clear()

            QMessageBox.information(
                self, "Success", 
                "✅ User password changed successfully!\n\n"
                "The new password will be required for user login."
            )
        else:
            QMessageBox.critical(self, "Error", "Failed to update user password")

    def create_backup(self) -> None:
        """Create database backup and automatically upload to Google Drive using OAuth."""
        from PyQt6.QtWidgets import QApplication
        
        # Prevent double-clicks
        if self._backup_in_progress:
            return

        # Set flag to prevent double-clicks BEFORE showing OTP dialog
        self._backup_in_progress = True
        
        # Disable the backup card to prevent clicks
        self.backup_card.setEnabled(False)

        try:
            # Step 0: OTP Verification - Show dialog and verify
            otp_service = OTPService()
            otp_dialog = OTPDialog(parent=self, operation="Backup", otp_service=otp_service)

            dialog_result = otp_dialog.exec()
            
            # Check if dialog was accepted (user clicked Verify & Proceed)
            if dialog_result != QDialog.DialogCode.Accepted:
                # User cancelled
                return

            # Check if OTP was actually verified
            if not otp_dialog.is_verified():
                # Verification failed
                QMessageBox.warning(self, "Verification Failed", "Backup cancelled due to failed verification.")
                return

            # OTP verified successfully - clean up dialog
            otp_dialog.deleteLater()
            
            # Process events to ensure dialog is fully closed
            QApplication.processEvents()

            # Now proceed with backup
            self._perform_backup()
            
        finally:
            # Re-enable the backup card and reset flag
            self.backup_card.setEnabled(True)
            self._backup_in_progress = False
    
    def _perform_backup(self) -> None:
        """Perform the actual backup after OTP verification."""
        from PyQt6.QtWidgets import QApplication
        
        # Google Drive configuration
        DRIVE_FOLDER_ID = "1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S"
        OAUTH_CREDENTIALS_PATH = "oauth_credentials.json"
        TOKEN_PATH = "token.json"

        # Generate timestamped filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        default_name = f"pharmacy_backup_{timestamp}.db"
        backup_dir = Path("backups")
        backup_dir.mkdir(exist_ok=True)

        # Create full path for local backup
        filepath = backup_dir / default_name

        # Show progress message
        progress_msg = QMessageBox(self)
        progress_msg.setWindowTitle("Creating Backup")
        progress_msg.setText("⏳ Creating backup...\n\nPlease wait...")
        progress_msg.setStandardButtons(QMessageBox.StandardButton.NoButton)
        progress_msg.show()
        QApplication.processEvents()

        try:
            # Step 1: Create local backup
            if not self.settings_service.backup_database(str(filepath)):
                progress_msg.close()
                progress_msg.deleteLater()
                QMessageBox.critical(self, "Error", "Failed to create local backup")
                return

            # Step 2: Upload to Google Drive using OAuth
            progress_msg.setText("��� Uploading to Google Drive...\n\nPlease wait...")
            QApplication.processEvents()

            # Initialize OAuthBackupManager
            oauth_manager = OAuthBackupManager(
                credentials_path=OAUTH_CREDENTIALS_PATH,
                token_path=TOKEN_PATH,
                folder_id=DRIVE_FOLDER_ID,
                retention_days=7  # Keep backups for 7 days
            )

            # Upload the backup file
            file_id = oauth_manager.upload_to_drive(str(filepath), DRIVE_FOLDER_ID)

            if not file_id:
                progress_msg.close()
                progress_msg.deleteLater()
                QMessageBox.warning(
                    self, "Partial Success",
                    f"✅ Local backup created successfully!\n\nLocation: {filepath}\n\n"
                    "⚠️ However, upload to Google Drive failed.\n"
                    "Please check:\n"
                    "1. Your oauth_credentials.json file exists\n"
                    "2. You have granted permissions to the app\n\n"
                    "See OAUTH_SETUP_INSTRUCTIONS.md for help."
                )
                return

            # Step 3: Delete old backups (retention policy)
            # Run in background - don't wait for it since backup is already complete
            import threading

            def run_retention_background():
                try:
                    # Pass the newly uploaded file_id to exclude it from deletion
                    oauth_manager.delete_old_backups(DRIVE_FOLDER_ID, timeout=30, exclude_file_id=file_id)
                except Exception as e:
                    print(f"Retention policy error (non-critical): {e}")

            # Start retention in background thread - don't block UI
            retention_thread = threading.Thread(target=run_retention_background, daemon=True)
            retention_thread.start()

            # Close and delete progress message immediately - backup is done!
            progress_msg.close()
            progress_msg.deleteLater()

            # Show success message right away
            QMessageBox.information(
                self, "Success",
                f"✅ Backup completed successfully!\n\n"
                f"Local: {filepath}\n"
                f"Google Drive: Uploaded ✓\n\n"
                f"Old backups cleanup running in background."
            )

        except Exception as e:
            progress_msg.close()
            progress_msg.deleteLater()
            QMessageBox.critical(
                self, "Error",
                f"❌ Backup process failed:\n\n{str(e)}\n\n"
                "Local backup may have been created at:\n"
                f"{filepath}"
            )

    def restore_backup(self) -> None:
        """Restore database from backup."""
        from PyQt6.QtWidgets import QApplication
        
        # Prevent double-clicks
        if self._restore_in_progress:
            return
        
        # Step 0: Show warning first
        reply = QMessageBox.question(
            self, "Confirm Restore",
            "⚠️ Restoring a backup will replace ALL current data.\n\n"
            "Are you sure you want to continue?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        # Set flag to prevent double-clicks
        self._restore_in_progress = True

        try:
            # Step 1: OTP Verification
            otp_service = OTPService()
            otp_dialog = OTPDialog(parent=self, operation="Restore", otp_service=otp_service)

            dialog_result = otp_dialog.exec()
            
            # Check if dialog was accepted (user clicked Verify & Proceed)
            if dialog_result != QDialog.DialogCode.Accepted:
                # User cancelled
                return

            # Check if OTP was actually verified
            if not otp_dialog.is_verified():
                # Verification failed
                QMessageBox.warning(self, "Verification Failed", "Restore cancelled due to failed verification.")
                return

            # OTP verified successfully - clean up dialog
            otp_dialog.deleteLater()
            
            # Process events to ensure dialog is fully closed
            QApplication.processEvents()
            
            # Now directly show the file dialog
            self._show_restore_file_dialog()
        finally:
            # Reset flag
            self._restore_in_progress = False
    
    def _show_restore_file_dialog(self) -> None:
        """Show file dialog for restore after OTP verification."""
        from PyQt6.QtWidgets import QApplication
        
        # Process any pending events
        QApplication.processEvents()
        
        # Open file dialog to select backup file
        filepath, _ = QFileDialog.getOpenFileName(
            self,
            "Select Backup File",
            "backups",
            "Database Files (*.db)"
        )

        if not filepath:
            # User cancelled file selection
            return
            
        # Restore database
        if self.settings_service.restore_database(filepath):
            QMessageBox.information(
                self, "Success",
                "✅ Database restored successfully!\n\n"
                "Please restart the application."
            )
            self.load_settings()
        else:
            QMessageBox.critical(self, "Error", "Failed to restore backup")
