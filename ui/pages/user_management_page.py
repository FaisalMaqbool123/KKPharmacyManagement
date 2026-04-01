"""
User Management Page Module
Provides UI for managing users with role-based access control.
Modern, user-friendly interface design.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QLineEdit, QTableWidget, QTableWidgetItem,
                              QMessageBox, QDialog, QFormLayout, QComboBox,
                              QFrame, QScrollArea, QHeaderView, QAbstractItemView,
                              QGraphicsDropShadowEffect, QSizePolicy, QGridLayout,
                              QSpacerItem)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QColor

from services.user_service import UserService


class UserDialog(QDialog):
    """Dialog for creating/editing users."""

    def __init__(self, parent=None, user_service=None, current_user=None, edit_user=None):
        super().__init__(parent)
        self.user_service = user_service
        self.current_user = current_user
        self.edit_user = edit_user
        self.setWindowTitle("Edit User" if edit_user else "Create New User")
        self.setFixedWidth(500)
        self.setModal(True)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #F5F5F5;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        # Header
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #00A99D, stop:1 #00C9B7);
                border-radius: 12px;
            }
        """)
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(20, 15, 20, 15)
        
        title_icon = "✏️" if self.edit_user else "➕"
        title_text = "Edit User" if self.edit_user else "Create New User"
        title = QLabel(f"{title_icon}  {title_text}")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        header_layout.addWidget(title)
        
        subtitle = QLabel("Fill in the user details below")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255,255,255,0.8); background: transparent;")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header_frame)

        # Form Card
        form_card = QFrame()
        form_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
            }
        """)
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(25, 25, 25, 25)
        form_layout.setSpacing(18)

        # Username
        form_layout.addWidget(self._create_field_group(
            "👤 Username",
            "username_input",
            "Enter username (e.g., john.doe)",
            self.edit_user['username'] if self.edit_user else "",
            not self.edit_user  # Editable only for new users
        ))

        # Full Name
        form_layout.addWidget(self._create_field_group(
            "📝 Full Name",
            "fullname_input",
            "Enter full name (e.g., John Doe)",
            self.edit_user['full_name'] if self.edit_user else "",
            True
        ))

        # Email
        form_layout.addWidget(self._create_field_group(
            "📧 Email",
            "email_input",
            "Enter email address (optional)",
            self.edit_user.get('email', '') if self.edit_user else "",
            True
        ))

        # Phone
        form_layout.addWidget(self._create_field_group(
            "📱 Phone",
            "phone_input",
            "Enter phone number (optional)",
            self.edit_user.get('phone', '') if self.edit_user else "",
            True
        ))

        # Role Selection
        role_group = QWidget()
        role_layout = QVBoxLayout(role_group)
        role_layout.setContentsMargins(0, 0, 0, 0)
        role_layout.setSpacing(8)
        
        role_label = QLabel("🔑 Role")
        role_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        role_label.setStyleSheet("color: #333333;")
        role_layout.addWidget(role_label)
        
        self.role_combo = QComboBox()
        self.role_combo.setMinimumHeight(45)
        self.role_combo.setFont(QFont("Segoe UI", 12))
        self.role_combo.setStyleSheet("""
            QComboBox {
                background-color: #F8F9FA;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 10px 15px;
                color: #333333;
            }
            QComboBox:hover {
                border-color: #00A99D;
            }
            QComboBox:focus {
                border-color: #00A99D;
                background-color: white;
            }
            QComboBox::drop-down {
                border: none;
                width: 40px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 6px solid #666666;
                margin-right: 15px;
            }
            QComboBox QAbstractItemView {
                background-color: white;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                selection-background-color: #00A99D;
                selection-color: white;
            }
        """)
        
        # Populate roles based on current user's role
        if self.current_user['role'] == 'SUPERUSER':
            self.role_combo.addItem("👤 USER - Staff Member", "USER")
            self.role_combo.addItem("🔑 ADMIN - Pharmacy Admin", "ADMIN")
            self.role_combo.addItem("👑 SUPERUSER - Full Access", "SUPERUSER")
        else:
            self.role_combo.addItem("👤 USER - Staff Member", "USER")
        
        if self.edit_user:
            for i in range(self.role_combo.count()):
                if self.role_combo.itemData(i) == self.edit_user['role']:
                    self.role_combo.setCurrentIndex(i)
                    break
            # Only superuser can change roles
            if self.current_user['role'] != 'SUPERUSER':
                self.role_combo.setEnabled(False)
        
        role_layout.addWidget(self.role_combo)
        form_layout.addWidget(role_group)

        # Password fields (only for new users)
        if not self.edit_user:
            form_layout.addWidget(self._create_password_field(
                "🔒 Password",
                "password_input",
                "Enter password (min 4 characters)"
            ))
            
            form_layout.addWidget(self._create_password_field(
                "🔒 Confirm Password",
                "confirm_password_input",
                "Re-enter password to confirm"
            ))

        layout.addWidget(form_card)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        cancel_btn = QPushButton("✖  Cancel")
        cancel_btn.setMinimumHeight(50)
        cancel_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setAutoDefault(False)  # Prevent Enter from triggering cancel
        cancel_btn.setDefault(False)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #E0E0E0;
                color: #333333;
                border: none;
                border-radius: 10px;
                padding: 12px 30px;
            }
            QPushButton:hover {
                background-color: #BDBDBD;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("💾  Save User" if self.edit_user else "➕  Create User")
        save_btn.setMinimumHeight(50)
        save_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.setAutoDefault(True)  # Make this the default button for Enter key
        save_btn.setDefault(True)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #00A99D;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 30px;
            }
            QPushButton:hover {
                background-color: #008F85;
            }
        """)
        save_btn.clicked.connect(self.save_user)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _create_field_group(self, label_text, field_name, placeholder, value="", editable=True):
        """Create a labeled input field group."""
        group = QWidget()
        layout = QVBoxLayout(group)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        label = QLabel(label_text)
        label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        label.setStyleSheet("color: #333333;")
        layout.addWidget(label)
        
        input_field = QLineEdit()
        input_field.setPlaceholderText(placeholder)
        input_field.setText(value)
        input_field.setEnabled(editable)
        input_field.setMinimumHeight(45)
        input_field.setFont(QFont("Segoe UI", 12))
        input_field.setStyleSheet("""
            QLineEdit {
                background-color: #F8F9FA;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 10px 15px;
                color: #333333;
            }
            QLineEdit:hover {
                border-color: #00A99D;
            }
            QLineEdit:focus {
                border-color: #00A99D;
                background-color: white;
            }
            QLineEdit:disabled {
                background-color: #E8E8E8;
                color: #888888;
            }
            QLineEdit::placeholder {
                color: #AAAAAA;
            }
        """)
        layout.addWidget(input_field)
        
        setattr(self, field_name, input_field)
        return group

    def _create_password_field(self, label_text, field_name, placeholder):
        """Create a password input field."""
        group = QWidget()
        layout = QVBoxLayout(group)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        
        label = QLabel(label_text)
        label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        label.setStyleSheet("color: #333333;")
        layout.addWidget(label)
        
        input_field = QLineEdit()
        input_field.setPlaceholderText(placeholder)
        input_field.setEchoMode(QLineEdit.EchoMode.Password)
        input_field.setMinimumHeight(45)
        input_field.setFont(QFont("Segoe UI", 12))
        input_field.setStyleSheet("""
            QLineEdit {
                background-color: #F8F9FA;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 10px 15px;
                color: #333333;
            }
            QLineEdit:hover {
                border-color: #E67E22;
            }
            QLineEdit:focus {
                border-color: #E67E22;
                background-color: white;
            }
        """)
        layout.addWidget(input_field)
        
        setattr(self, field_name, input_field)
        return group

    def save_user(self):
        username = self.username_input.text().strip()
        full_name = self.fullname_input.text().strip()
        email = self.email_input.text().strip()
        phone = self.phone_input.text().strip()
        role = self.role_combo.currentData()

        if not username:
            QMessageBox.warning(self, "Validation Error", "Username is required")
            return

        if not full_name:
            QMessageBox.warning(self, "Validation Error", "Full name is required")
            return

        if self.edit_user:
            user_data = {
                'full_name': full_name,
                'email': email,
                'phone': phone,
                'role': role
            }
            success, message = self.user_service.update_user(
                self.current_user['id'],
                self.current_user['role'],
                self.edit_user['id'],
                user_data
            )
        else:
            password = self.password_input.text()
            confirm_password = self.confirm_password_input.text()

            if not password:
                QMessageBox.warning(self, "Validation Error", "Password is required")
                return

            if len(password) < 4:
                QMessageBox.warning(self, "Validation Error", "Password must be at least 4 characters")
                return

            if password != confirm_password:
                QMessageBox.warning(self, "Validation Error", "Passwords do not match")
                return

            user_data = {
                'username': username,
                'password': password,
                'full_name': full_name,
                'email': email,
                'phone': phone,
                'role': role
            }
            success, message, _ = self.user_service.create_user(
                self.current_user['id'],
                self.current_user['role'],
                user_data
            )

        if success:
            QMessageBox.information(self, "Success", f"✅ {message}")
            self.accept()
        else:
            QMessageBox.warning(self, "Error", f"❌ {message}")


class ResetPasswordDialog(QDialog):
    """Dialog for resetting user password."""

    def __init__(self, parent=None, user_service=None, current_user=None, target_user=None):
        super().__init__(parent)
        self.user_service = user_service
        self.current_user = current_user
        self.target_user = target_user
        self.setWindowTitle(f"Reset Password")
        self.setFixedWidth(450)
        self.setModal(True)
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("QDialog { background-color: #F5F5F5; }")
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        # Header
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #E67E22, stop:1 #F39C12);
                border-radius: 12px;
            }
        """)
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(20, 15, 20, 15)
        
        title = QLabel("🔐  Reset Password")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        header_layout.addWidget(title)
        
        subtitle = QLabel(f"Resetting password for: {self.target_user['full_name']}")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255,255,255,0.9); background: transparent;")
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header_frame)

        # Form Card
        form_card = QFrame()
        form_card.setStyleSheet("QFrame { background-color: white; border-radius: 12px; }")
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(25, 25, 25, 25)
        form_layout.setSpacing(18)

        # User info
        info_frame = QFrame()
        info_frame.setStyleSheet("""
            QFrame {
                background-color: #FFF3E0;
                border: 1px solid #FFE0B2;
                border-radius: 8px;
            }
        """)
        info_layout = QHBoxLayout(info_frame)
        info_layout.setContentsMargins(15, 12, 15, 12)
        
        info_icon = QLabel("👤")
        info_icon.setFont(QFont("Segoe UI", 20))
        info_icon.setStyleSheet("background: transparent;")
        info_layout.addWidget(info_icon)
        
        info_text = QLabel(f"<b>{self.target_user['username']}</b><br><span style='color:#666;'>{self.target_user['role']}</span>")
        info_text.setFont(QFont("Segoe UI", 11))
        info_text.setStyleSheet("background: transparent;")
        info_layout.addWidget(info_text)
        info_layout.addStretch()
        
        form_layout.addWidget(info_frame)

        # New Password
        pwd_group = QWidget()
        pwd_layout = QVBoxLayout(pwd_group)
        pwd_layout.setContentsMargins(0, 0, 0, 0)
        pwd_layout.setSpacing(8)
        
        pwd_label = QLabel("🔒 New Password")
        pwd_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        pwd_label.setStyleSheet("color: #333333;")
        pwd_layout.addWidget(pwd_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter new password (min 4 characters)")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(45)
        self.password_input.setFont(QFont("Segoe UI", 12))
        self.password_input.setStyleSheet("""
            QLineEdit {
                background-color: #F8F9FA;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 10px 15px;
            }
            QLineEdit:focus {
                border-color: #E67E22;
                background-color: white;
            }
        """)
        pwd_layout.addWidget(self.password_input)
        form_layout.addWidget(pwd_group)

        # Confirm Password
        confirm_group = QWidget()
        confirm_layout = QVBoxLayout(confirm_group)
        confirm_layout.setContentsMargins(0, 0, 0, 0)
        confirm_layout.setSpacing(8)
        
        confirm_label = QLabel("🔒 Confirm Password")
        confirm_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        confirm_label.setStyleSheet("color: #333333;")
        confirm_layout.addWidget(confirm_label)
        
        self.confirm_input = QLineEdit()
        self.confirm_input.setPlaceholderText("Re-enter password to confirm")
        self.confirm_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_input.setMinimumHeight(45)
        self.confirm_input.setFont(QFont("Segoe UI", 12))
        self.confirm_input.setStyleSheet("""
            QLineEdit {
                background-color: #F8F9FA;
                border: 2px solid #E0E0E0;
                border-radius: 10px;
                padding: 10px 15px;
            }
            QLineEdit:focus {
                border-color: #E67E22;
                background-color: white;
            }
        """)
        confirm_layout.addWidget(self.confirm_input)
        form_layout.addWidget(confirm_group)

        layout.addWidget(form_card)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        cancel_btn = QPushButton("✖  Cancel")
        cancel_btn.setMinimumHeight(50)
        cancel_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setAutoDefault(False)  # Prevent Enter from triggering cancel
        cancel_btn.setDefault(False)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #E0E0E0;
                color: #333333;
                border: none;
                border-radius: 10px;
                padding: 12px 30px;
            }
            QPushButton:hover {
                background-color: #BDBDBD;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        reset_btn = QPushButton("🔄  Reset Password")
        reset_btn.setMinimumHeight(50)
        reset_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        reset_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        reset_btn.setAutoDefault(True)  # Make this the default button for Enter key
        reset_btn.setDefault(True)
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #E67E22;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 30px;
            }
            QPushButton:hover {
                background-color: #D35400;
            }
        """)
        reset_btn.clicked.connect(self.reset_password)
        btn_layout.addWidget(reset_btn)

        layout.addLayout(btn_layout)

    def reset_password(self):
        password = self.password_input.text()
        confirm = self.confirm_input.text()

        if not password:
            QMessageBox.warning(self, "Validation Error", "Password is required")
            return

        if len(password) < 4:
            QMessageBox.warning(self, "Validation Error", "Password must be at least 4 characters")
            return

        if password != confirm:
            QMessageBox.warning(self, "Validation Error", "Passwords do not match")
            return

        success, message = self.user_service.reset_password(
            self.current_user['id'],
            self.current_user['role'],
            self.target_user['id'],
            password
        )

        if success:
            QMessageBox.information(self, "Success", f"✅ {message}")
            self.accept()
        else:
            QMessageBox.warning(self, "Error", f"❌ {message}")


class UserManagementPage(QWidget):
    """User management page with role-based access control."""

    def __init__(self, user_service: UserService, current_user: dict):
        super().__init__()
        self.user_service = user_service
        self.current_user = current_user
        self.init_ui()

    def add_shadow(self, widget, blur=15, offset=3, color=QColor(0, 0, 0, 25)):
        """Add drop shadow effect to widget."""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(blur)
        shadow.setXOffset(offset)
        shadow.setYOffset(offset)
        shadow.setColor(color)
        widget.setGraphicsEffect(shadow)

    def init_ui(self):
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
        layout.setContentsMargins(25, 20, 25, 25)
        layout.setSpacing(15)

        # HEADER with title and Add User button (at the very top)
        header_card = QFrame()
        header_card.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1a1a2e, stop:1 #16213e);
                border-radius: 14px;
            }
        """)
        self.add_shadow(header_card)
        
        header_layout = QHBoxLayout(header_card)
        header_layout.setContentsMargins(25, 18, 25, 18)
        header_layout.setSpacing(15)

        # Left side - Title
        title_section = QVBoxLayout()
        title_section.setSpacing(3)
        
        title_row = QHBoxLayout()
        icon_label = QLabel("👥")
        icon_label.setFont(QFont("Segoe UI", 22))
        icon_label.setStyleSheet("background: transparent;")
        title_row.addWidget(icon_label)
        
        title_label = QLabel("User Management")
        title_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: white; background: transparent;")
        title_row.addWidget(title_label)
        title_row.addStretch()
        title_section.addLayout(title_row)

        subtitle = QLabel(f"Manage users and permissions • Logged in as: {self.current_user['username']} ({self.current_user['role']})")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.7); background: transparent;")
        title_section.addWidget(subtitle)

        header_layout.addLayout(title_section)
        header_layout.addStretch()

        # Add User button on the right side of header
        if self.user_service.has_permission(self.current_user['role'], 'manage_users'):
            add_btn = QPushButton("➕  Add New User")
            add_btn.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
            add_btn.setMinimumSize(170, 45)
            add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            add_btn.setStyleSheet("""
                QPushButton {
                    background-color: #00A99D;
                    color: white;
                    border: none;
                    border-radius: 10px;
                    padding: 12px 20px;
                }
                QPushButton:hover {
                    background-color: #00C9B7;
                }
            """)
            add_btn.clicked.connect(self.add_user)
            header_layout.addWidget(add_btn)

        layout.addWidget(header_card)

        # Stats cards below the header
        self.stats_widget = None
        if self.current_user['role'] in ['SUPERUSER', 'ADMIN']:
            self.stats_widget = self.create_stats_section()
            layout.addWidget(self.stats_widget)

        # Users table
        layout.addWidget(self.create_users_table())

        # Audit logs (only for superuser)
        if self.user_service.has_permission(self.current_user['role'], 'view_audit_logs'):
            layout.addWidget(self.create_audit_section())

        layout.addStretch()

        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)

        # Load data
        self.load_users()

    def create_stats_section(self):
        """Create statistics cards section with circular progress ring design."""
        stats = self.user_service.get_user_stats(
            self.current_user['role'],
            self.current_user['id']
        )
        
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: transparent;
                border: none;
            }
        """)

        layout = QHBoxLayout(card)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # Stats data - NO Superusers, with two-line labels (line1, line2)
        stats_data = [
            ("👥", "Total", "Users", stats['total_users'], "#3498DB", "#EBF5FB"),
            ("✅", "Active", "Users", stats['active_users'], "#27AE60", "#E8F8F5"),
            ("🚫", "Inactive", "Users", stats['inactive_users'], "#E74C3C", "#FDEDEC"),
            ("🔑", "Admin", "Users", stats['admins'], "#E67E22", "#FEF5E7"),
            ("👤", "Staff", "Users", stats['staff'], "#00A99D", "#E8F8F5"),
        ]

        for icon, line1, line2, value, color, bg_color in stats_data:
            stat_card = QFrame()
            stat_card.setStyleSheet(f"""
                QFrame {{
                    background-color: white;
                    border: none;
                    border-radius: 14px;
                }}
                QFrame:hover {{
                    background-color: #FAFAFA;
                }}
            """)
            stat_card.setFixedHeight(75)
            stat_card.setFixedWidth(185)  # Wider to fit "Inactive"
            self.add_shadow(stat_card, blur=10, offset=2)
            
            stat_layout = QHBoxLayout(stat_card)
            stat_layout.setContentsMargins(12, 10, 10, 10)
            stat_layout.setSpacing(8)

            # Left side: Icon in colored rounded box
            icon_container = QFrame()
            icon_container.setFixedSize(40, 40)
            icon_container.setStyleSheet(f"""
                QFrame {{
                    background-color: {bg_color};
                    border-radius: 10px;
                    border: none;
                }}
            """)
            icon_layout = QVBoxLayout(icon_container)
            icon_layout.setContentsMargins(0, 0, 0, 0)
            icon_label = QLabel(icon)
            icon_label.setFont(QFont("Segoe UI", 15))
            icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            icon_label.setStyleSheet("background: transparent; border: none;")
            icon_layout.addWidget(icon_label)
            stat_layout.addWidget(icon_container)

            # Middle: Two-line label (stacked vertically)
            text_container = QWidget()
            text_container.setStyleSheet("background: transparent;")
            text_container.setMinimumWidth(55)  # Ensure enough width for "Inactive"
            text_layout = QVBoxLayout(text_container)
            text_layout.setContentsMargins(0, 2, 0, 2)
            text_layout.setSpacing(2)
            
            label1 = QLabel(line1)
            label1.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            label1.setStyleSheet("color: #333333; background: transparent;")
            text_layout.addWidget(label1)
            
            label2 = QLabel(line2)
            label2.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            label2.setStyleSheet("color: #666666; background: transparent;")
            text_layout.addWidget(label2)
            
            stat_layout.addWidget(text_container)

            stat_layout.addStretch()

            # Right side: Circular progress ring with count
            ring_container = QWidget()
            ring_container.setFixedSize(46, 46)
            ring_container.setStyleSheet("background: transparent;")
            
            # Create the circular ring
            ring_frame = QFrame(ring_container)
            ring_frame.setFixedSize(46, 46)
            ring_frame.setStyleSheet(f"""
                QFrame {{
                    background: transparent;
                    border: 3px solid #E8E8E8;
                    border-radius: 23px;
                    border-top-color: {color};
                    border-right-color: {color};
                    border-bottom-color: #E8E8E8;
                    border-left-color: #E8E8E8;
                }}
            """)
            
            # Value label centered in the ring
            value_label = QLabel(str(value), ring_container)
            value_label.setFixedSize(46, 46)
            value_label.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
            value_label.setStyleSheet(f"color: {color}; background: transparent; border: none;")
            value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            stat_layout.addWidget(ring_container)

            layout.addWidget(stat_card)

        layout.addStretch()
        return card

    def create_users_table(self):
        """Create users table section with scrollbar below header."""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 16px;
            }
        """)
        self.add_shadow(card)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Section header
        header = QHBoxLayout()
        
        title_section = QHBoxLayout()
        title_icon = QLabel("📋")
        title_icon.setFont(QFont("Segoe UI", 20))
        title_icon.setStyleSheet("background: transparent;")
        title_section.addWidget(title_icon)
        
        title = QLabel("Users List")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #1a1a2e; background: transparent;")
        title_section.addWidget(title)
        title_section.addStretch()
        
        header.addLayout(title_section)
        header.addStretch()

        # Refresh button
        refresh_btn = QPushButton("🔄  Refresh")
        refresh_btn.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        refresh_btn.setMinimumHeight(40)
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #F0F0F0;
                color: #333333;
                border: none;
                border-radius: 10px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #E0E0E0;
            }
        """)
        refresh_btn.clicked.connect(self.load_users)
        header.addWidget(refresh_btn)

        layout.addLayout(header)

        # Create table container with separate header and scrollable body
        table_container = QFrame()
        table_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 10px;
            }
        """)
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)

        # Create header table (non-scrollable)
        self.users_header = QTableWidget()
        self.users_header.setColumnCount(7)
        self.users_header.setRowCount(0)
        self.users_header.setHorizontalHeaderLabels([
            "User", "Role", "Status", "Email", "Last Login", "Created", "Actions"
        ])
        self.users_header.setFixedHeight(42)  # Just header height
        self.users_header.verticalHeader().setVisible(False)
        self.users_header.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.users_header.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Configure header columns
        header_obj = self.users_header.horizontalHeader()
        header_obj.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header_obj.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header_obj.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header_obj.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header_obj.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        header_obj.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        header_obj.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        
        self.users_header.setColumnWidth(1, 130)
        self.users_header.setColumnWidth(2, 105)
        self.users_header.setColumnWidth(4, 105)
        self.users_header.setColumnWidth(5, 95)
        self.users_header.setColumnWidth(6, 270)
        
        self.users_header.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }
            QHeaderView {
                background-color: transparent;
            }
            QHeaderView::section {
                background-color: #00A99D;
                color: white;
                padding: 14px 8px;
                border: none;
                font-weight: bold;
                font-size: 12px;
            }
            QHeaderView::section:first {
                border-top-left-radius: 10px;
            }
            QHeaderView::section:last {
                border-top-right-radius: 10px;
            }
        """)
        
        table_layout.addWidget(self.users_header)

        # Create body table (scrollable)
        self.users_table = QTableWidget()
        self.users_table.setColumnCount(7)
        self.users_table.horizontalHeader().setVisible(False)  # Hide header on body table
        self.users_table.verticalHeader().setVisible(False)
        
        # Configure body columns to match header
        body_header = self.users_table.horizontalHeader()
        body_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        body_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        body_header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        body_header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        body_header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        body_header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        body_header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        
        self.users_table.setColumnWidth(1, 130)
        self.users_table.setColumnWidth(2, 105)
        self.users_table.setColumnWidth(4, 105)
        self.users_table.setColumnWidth(5, 95)
        self.users_table.setColumnWidth(6, 270)
        
        self.users_table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.users_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.setMinimumHeight(310)
        self.users_table.setShowGrid(False)
        
        self.users_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
                gridline-color: transparent;
                outline: none;
            }
            QTableWidget::item {
                padding: 12px 8px;
                border-bottom: 1px solid #F0F0F0;
                border: none;
                outline: none;
            }
            QTableWidget::item:hover {
                background-color: #F5F5F5;
            }
            QTableWidget::item:alternate {
                background-color: #FAFAFA;
            }
            QTableWidget::item:alternate:hover {
                background-color: #F0F0F0;
            }
            /* Vertical scrollbar styling - starts below header */
            QScrollBar:vertical {
                border: none;
                background-color: #F0F0F0;
                width: 10px;
                margin: 0px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: #CCCCCC;
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #00A99D;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
                background: none;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: #F0F0F0;
            }
        """)
        
        # Sync horizontal scroll between header and body
        self.users_table.horizontalScrollBar().valueChanged.connect(
            self.users_header.horizontalScrollBar().setValue
        )
        
        table_layout.addWidget(self.users_table)
        layout.addWidget(table_container)

        return card

    def create_audit_section(self):
        """Create audit logs section with scrollbar below header."""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 16px;
            }
        """)
        self.add_shadow(card)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Section header
        header = QHBoxLayout()
        
        title_section = QHBoxLayout()
        title_icon = QLabel("📜")
        title_icon.setFont(QFont("Segoe UI", 20))
        title_icon.setStyleSheet("background: transparent;")
        title_section.addWidget(title_icon)
        
        title = QLabel("Recent Activity")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setStyleSheet("color: #1a1a2e; background: transparent;")
        title_section.addWidget(title)
        
        subtitle = QLabel("(Audit Logs)")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet("color: #888888; background: transparent;")
        title_section.addWidget(subtitle)
        title_section.addStretch()
        
        header.addLayout(title_section)
        layout.addLayout(header)

        # Create table container with separate header and scrollable body
        table_container = QFrame()
        table_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 10px;
            }
        """)
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(0)

        # Create header table (non-scrollable)
        self.audit_header = QTableWidget()
        self.audit_header.setColumnCount(4)
        self.audit_header.setRowCount(0)
        self.audit_header.setHorizontalHeaderLabels([
            "Time", "User", "Action", "Details"
        ])
        self.audit_header.setFixedHeight(40)  # Just header height
        self.audit_header.verticalHeader().setVisible(False)
        self.audit_header.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.audit_header.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        # Configure header columns
        header_obj = self.audit_header.horizontalHeader()
        header_obj.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header_obj.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header_obj.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header_obj.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        
        self.audit_header.setColumnWidth(0, 160)
        self.audit_header.setColumnWidth(1, 120)
        self.audit_header.setColumnWidth(2, 150)
        
        self.audit_header.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }
            QHeaderView {
                background-color: transparent;
            }
            QHeaderView::section {
                background-color: #E67E22;
                color: white;
                padding: 12px 8px;
                border: none;
                font-weight: bold;
            }
            QHeaderView::section:first {
                border-top-left-radius: 10px;
            }
            QHeaderView::section:last {
                border-top-right-radius: 10px;
            }
        """)
        
        table_layout.addWidget(self.audit_header)

        # Create body table (scrollable)
        self.audit_table = QTableWidget()
        self.audit_table.setColumnCount(4)
        self.audit_table.horizontalHeader().setVisible(False)  # Hide header on body table
        self.audit_table.verticalHeader().setVisible(False)
        
        # Configure body columns to match header
        body_header = self.audit_table.horizontalHeader()
        body_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        body_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        body_header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        body_header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        
        self.audit_table.setColumnWidth(0, 160)
        self.audit_table.setColumnWidth(1, 120)
        self.audit_table.setColumnWidth(2, 150)
        
        self.audit_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.audit_table.setAlternatingRowColors(True)
        self.audit_table.setMinimumHeight(160)
        self.audit_table.setMaximumHeight(240)
        self.audit_table.setShowGrid(False)
        
        self.audit_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
            }
            QTableWidget::item {
                padding: 10px 8px;
                border-bottom: 1px solid #F0F0F0;
            }
            QTableWidget::item:selected {
                background-color: #FFF3E0;
                color: #1a1a2e;
            }
            QTableWidget::item:alternate {
                background-color: #FAFAFA;
            }
            /* Vertical scrollbar styling - starts below header */
            QScrollBar:vertical {
                border: none;
                background-color: #F0F0F0;
                width: 10px;
                margin: 0px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: #CCCCCC;
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #E67E22;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
                background: none;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: #F0F0F0;
            }
        """)
        
        # Sync horizontal scroll between header and body
        self.audit_table.horizontalScrollBar().valueChanged.connect(
            self.audit_header.horizontalScrollBar().setValue
        )
        
        table_layout.addWidget(self.audit_table)
        layout.addWidget(table_container)

        # Load audit logs
        self.load_audit_logs()

        return card

    def load_users(self):
        """Load users into the table."""
        users = self.user_service.get_all_users(
            self.current_user['role'],
            self.current_user['id']
        )

        self.users_table.setRowCount(len(users))

        for row, user in enumerate(users):
            self.users_table.setRowHeight(row, 60)
            
            # User column (combined username and full name) - no borders
            user_widget = QWidget()
            user_widget.setStyleSheet("background: transparent; border: none;")
            user_layout = QVBoxLayout(user_widget)
            user_layout.setContentsMargins(8, 5, 8, 5)
            user_layout.setSpacing(2)
            
            fullname_label = QLabel(user['full_name'])
            fullname_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
            fullname_label.setStyleSheet("color: #1a1a2e; background: transparent; border: none;")
            user_layout.addWidget(fullname_label)
            
            username_label = QLabel(f"@{user['username']}")
            username_label.setFont(QFont("Segoe UI", 9))
            username_label.setStyleSheet("color: #888888; background: transparent; border: none;")
            user_layout.addWidget(username_label)
            
            self.users_table.setCellWidget(row, 0, user_widget)

            # Role badge - no visible container
            role_widget = QWidget()
            role_widget.setStyleSheet("background: transparent; border: none;")
            role_layout = QHBoxLayout(role_widget)
            role_layout.setContentsMargins(5, 5, 5, 5)
            role_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            role_colors = {
                'SUPERUSER': ('#9B59B6', '#F5EEF8', '👑'),
                'ADMIN': ('#E67E22', '#FEF5E7', '🔑'),
                'USER': ('#00A99D', '#E8F8F5', '👤')
            }
            color, bg_color, icon = role_colors.get(user['role'], ('#666666', '#F0F0F0', '👤'))
            
            role_badge = QLabel(f"{icon} {user['role']}")
            role_badge.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            role_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            role_badge.setStyleSheet(f"""
                background-color: {bg_color};
                color: {color};
                border: 1px solid {color}50;
                border-radius: 12px;
                padding: 5px 10px;
            """)
            role_layout.addWidget(role_badge)
            
            self.users_table.setCellWidget(row, 1, role_widget)

            # Status badge - no visible container
            status_widget = QWidget()
            status_widget.setStyleSheet("background: transparent; border: none;")
            status_layout = QHBoxLayout(status_widget)
            status_layout.setContentsMargins(3, 5, 3, 5)
            status_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            if user['is_active']:
                status_badge = QLabel("✓ Active")
                status_badge.setMinimumWidth(80)
                status_badge.setStyleSheet("""
                    background-color: #D5F5E3;
                    color: #1E8449;
                    border: 2px solid #27AE60;
                    border-radius: 14px;
                    padding: 6px 12px;
                    font-weight: bold;
                """)
            else:
                status_badge = QLabel("✗ Inactive")
                status_badge.setMinimumWidth(80)
                status_badge.setStyleSheet("""
                    background-color: #FADBD8;
                    color: #922B21;
                    border: 2px solid #E74C3C;
                    border-radius: 14px;
                    padding: 6px 12px;
                    font-weight: bold;
                """)
            status_badge.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            status_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
            status_layout.addWidget(status_badge)
            
            self.users_table.setCellWidget(row, 2, status_widget)

            # Email
            email = user.get('email', '') or '-'
            email_item = QTableWidgetItem(email)
            email_item.setFont(QFont("Segoe UI", 10))
            self.users_table.setItem(row, 3, email_item)

            # Last Login
            last_login = user.get('last_login', 'Never')
            if last_login and last_login != 'Never':
                try:
                    from datetime import datetime
                    dt = datetime.strptime(last_login, '%Y-%m-%d %H:%M:%S')
                    last_login = dt.strftime('%d %b %H:%M')
                except:
                    pass
            login_item = QTableWidgetItem(last_login or 'Never')
            login_item.setFont(QFont("Segoe UI", 10))
            login_item.setForeground(QColor("#666666"))
            self.users_table.setItem(row, 4, login_item)

            # Created
            created = user.get('created_at', '')
            if created:
                try:
                    from datetime import datetime
                    dt = datetime.strptime(created, '%Y-%m-%d %H:%M:%S')
                    created = dt.strftime('%d %b %Y')
                except:
                    pass
            created_item = QTableWidgetItem(created)
            created_item.setFont(QFont("Segoe UI", 10))
            created_item.setForeground(QColor("#666666"))
            self.users_table.setItem(row, 5, created_item)

            # Actions
            actions_widget = self.create_action_buttons(user)
            self.users_table.setCellWidget(row, 6, actions_widget)

    def create_action_buttons(self, user):
        """Create action buttons for a user row."""
        widget = QWidget()
        widget.setStyleSheet("background: transparent; border: none;")
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(4, 6, 4, 6)
        layout.setSpacing(5)

        can_manage = self.can_manage_user(user)
        is_self = user['id'] == self.current_user['id']
        
        # Count how many buttons will be shown
        button_count = 0
        if can_manage:
            button_count += 1  # Edit
        if can_manage or is_self:
            button_count += 1  # Password
        if can_manage and not is_self:
            button_count += 1  # Disable/Enable
        
        # Center buttons if only one button (for admin's own row)
        if button_count == 1:
            layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        else:
            layout.setAlignment(Qt.AlignmentFlag.AlignLeft)

        # Edit button - show for manageable users
        if can_manage:
            edit_btn = QPushButton("✏️ Edit")
            edit_btn.setMinimumSize(70, 30)
            edit_btn.setMaximumHeight(30)
            edit_btn.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            edit_btn.setToolTip(f"Edit {user['username']}'s profile")
            edit_btn.setStyleSheet("""
                QPushButton {
                    background-color: #3498DB;
                    color: white;
                    border: none;
                    border-radius: 15px;
                    padding: 5px 12px;
                }
                QPushButton:hover {
                    background-color: #2980B9;
                }
            """)
            edit_btn.clicked.connect(lambda checked, u=user: self.edit_user(u))
            layout.addWidget(edit_btn)

        # Reset Password button - show for manageable users OR for self
        if can_manage or is_self:
            # Make button wider and more descriptive if it's the only button
            if button_count == 1:
                pwd_btn = QPushButton("🔑 Change Password")
                pwd_btn.setMinimumSize(145, 32)
                pwd_btn.setMaximumHeight(32)
            else:
                pwd_btn = QPushButton("🔑 Reset")
                pwd_btn.setMinimumSize(75, 30)
                pwd_btn.setMaximumHeight(30)
            pwd_btn.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
            pwd_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            pwd_btn.setToolTip(f"Reset password for {user['username']}")
            pwd_btn.setStyleSheet("""
                QPushButton {
                    background-color: #E67E22;
                    color: white;
                    border: none;
                    border-radius: 15px;
                    padding: 5px 12px;
                }
                QPushButton:hover {
                    background-color: #D35400;
                }
            """)
            pwd_btn.clicked.connect(lambda checked, u=user: self.reset_password(u))
            layout.addWidget(pwd_btn)

        # Toggle Status button - only for manageable users who are not self
        if can_manage and not is_self:
            if user['is_active']:
                status_btn = QPushButton("🚫 Disable")
                status_btn.setMinimumSize(80, 30)
                status_btn.setMaximumHeight(30)
                status_btn.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                status_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                status_btn.setToolTip(f"Disable {user['username']}'s account")
                status_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #E74C3C;
                        color: white;
                        border: none;
                        border-radius: 15px;
                        padding: 5px 12px;
                    }
                    QPushButton:hover {
                        background-color: #C0392B;
                    }
                """)
                status_btn.clicked.connect(lambda checked, u=user: self.toggle_status(u))
                layout.addWidget(status_btn)
            else:
                status_btn = QPushButton("✅ Enable")
                status_btn.setMinimumSize(80, 30)
                status_btn.setMaximumHeight(30)
                status_btn.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                status_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                status_btn.setToolTip(f"Enable {user['username']}'s account")
                status_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #27AE60;
                        color: white;
                        border: none;
                        border-radius: 15px;
                        padding: 5px 12px;
                    }
                    QPushButton:hover {
                        background-color: #1E8449;
                    }
                """)
                status_btn.clicked.connect(lambda checked, u=user: self.toggle_status(u))
                layout.addWidget(status_btn)

        # Only add stretch if multiple buttons (to push them left)
        if button_count > 1:
            layout.addStretch()
            
        return widget

    def can_manage_user(self, user):
        """Check if current user can manage the target user."""
        if self.current_user['role'] == 'SUPERUSER':
            return True
        if self.current_user['role'] == 'ADMIN':
            # Admin can manage all USER role accounts
            return user['role'] == 'USER'
        return False

    def load_audit_logs(self):
        """Load audit logs into the table."""
        if not hasattr(self, 'audit_table'):
            return

        logs = self.user_service.get_audit_logs(limit=30)
        self.audit_table.setRowCount(len(logs))

        for row, log in enumerate(logs):
            self.audit_table.setRowHeight(row, 45)
            
            # Time
            time_str = log.get('created_at', '')
            if time_str:
                try:
                    from datetime import datetime
                    dt = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')
                    time_str = dt.strftime('%d %b %Y %H:%M')
                except:
                    pass
            time_item = QTableWidgetItem(time_str)
            time_item.setFont(QFont("Segoe UI", 10))
            time_item.setForeground(QColor("#666666"))
            self.audit_table.setItem(row, 0, time_item)

            # User
            user_item = QTableWidgetItem(log.get('username', 'Unknown'))
            user_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            self.audit_table.setItem(row, 1, user_item)

            # Action with color coding
            action = log.get('action', '')
            action_item = QTableWidgetItem(action)
            action_item.setFont(QFont("Segoe UI", 10))
            
            # Color code actions
            if 'LOGIN' in action:
                action_item.setForeground(QColor("#27AE60"))
            elif 'DELETE' in action or 'DISABLE' in action:
                action_item.setForeground(QColor("#E74C3C"))
            elif 'CREATE' in action:
                action_item.setForeground(QColor("#3498DB"))
            elif 'UPDATE' in action or 'RESET' in action:
                action_item.setForeground(QColor("#E67E22"))
            
            self.audit_table.setItem(row, 2, action_item)

            # Details
            details_item = QTableWidgetItem(log.get('details', ''))
            details_item.setFont(QFont("Segoe UI", 10))
            details_item.setForeground(QColor("#666666"))
            self.audit_table.setItem(row, 3, details_item)

    def add_user(self):
        """Open dialog to add new user."""
        dialog = UserDialog(
            parent=self,
            user_service=self.user_service,
            current_user=self.current_user
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_users()
            if hasattr(self, 'audit_table'):
                self.load_audit_logs()
            # Refresh stats
            self.refresh_stats()

    def edit_user(self, user):
        """Open dialog to edit user."""
        dialog = UserDialog(
            parent=self,
            user_service=self.user_service,
            current_user=self.current_user,
            edit_user=user
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_users()
            if hasattr(self, 'audit_table'):
                self.load_audit_logs()

    def reset_password(self, user):
        """Open dialog to reset user password."""
        dialog = ResetPasswordDialog(
            parent=self,
            user_service=self.user_service,
            current_user=self.current_user,
            target_user=user
        )
        if dialog.exec() == QDialog.DialogCode.Accepted:
            if hasattr(self, 'audit_table'):
                self.load_audit_logs()

    def toggle_status(self, user):
        """Toggle user active status."""
        action = "disable" if user['is_active'] else "enable"
        
        msg = QMessageBox(self)
        msg.setWindowTitle(f"Confirm {action.title()}")
        msg.setText(f"Are you sure you want to {action} this user?")
        msg.setInformativeText(f"User: {user['full_name']} (@{user['username']})")
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.No)

        if msg.exec() == QMessageBox.StandardButton.Yes:
            success, message = self.user_service.toggle_user_status(
                self.current_user['id'],
                self.current_user['role'],
                user['id']
            )
            if success:
                QMessageBox.information(self, "Success", f"✅ {message}")
                self.load_users()
                if hasattr(self, 'audit_table'):
                    self.load_audit_logs()
                self.refresh_stats()
            else:
                QMessageBox.warning(self, "Error", f"❌ {message}")

    def refresh_stats(self):
        """Refresh the statistics section by replacing the old widget."""
        if self.stats_widget is not None:
            # Get the parent layout
            parent_layout = self.stats_widget.parentWidget().layout()
            if parent_layout:
                # Find the index of the old stats widget
                idx = parent_layout.indexOf(self.stats_widget)
                if idx >= 0:
                    # Remove old widget
                    parent_layout.removeWidget(self.stats_widget)
                    self.stats_widget.deleteLater()
                    # Create new stats widget with fresh data
                    self.stats_widget = self.create_stats_section()
                    parent_layout.insertWidget(idx, self.stats_widget)
