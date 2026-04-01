"""
Main Window Module
Main application window with sidebar navigation.
Role-based access control for SUPERUSER, ADMIN, and USER roles.
"""

from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                              QPushButton, QStackedWidget, QFrame, QLabel,
                              QApplication, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from database.db_manager import DatabaseManager
from services.inventory_service import InventoryService
from services.billing_service import BillingService
from services.settings_service import SettingsService
from services.returns_service import ReturnsService
from services.user_service import UserService
from ui.pages.dashboard_page import DashboardPage
from ui.pages.inventory_page import InventoryPage
from ui.pages.billing_page import BillingPage
from ui.pages.returns_page import ReturnsPage
from ui.pages.reports_page import ReportsPage
from ui.pages.settings_page import SettingsPage
from ui.pages.user_management_page import UserManagementPage
from ui.password_dialog import PasswordDialog


class MainWindow(QMainWindow):
    """Main application window with role-based access control."""

    def __init__(self, db_manager: DatabaseManager, user_role: str = "USER", 
                 current_user: dict = None, user_service: UserService = None,
                 backup_scheduler=None):
        """
        Initialize main window.

        Args:
            db_manager: DatabaseManager instance
            user_role: User role ("SUPERUSER", "ADMIN", or "USER")
            current_user: Current logged-in user dictionary
            user_service: UserService instance for user management
            backup_scheduler: BackupScheduler instance for backup status
        """
        super().__init__()
        self.db_manager = db_manager
        self.user_role = user_role
        self.current_user = current_user or {'id': 0, 'username': 'guest', 'full_name': 'Guest', 'role': user_role}
        self.user_service = user_service
        self.backup_scheduler = backup_scheduler

        # Initialize services
        self.inventory_service = InventoryService(db_manager)
        self.billing_service = BillingService(db_manager)
        self.settings_service = SettingsService(db_manager)
        self.returns_service = ReturnsService(db_manager)
        
        # Create user service if not provided
        if self.user_service is None:
            self.user_service = UserService(db_manager)

        self.current_page_index = 2  # Start on Billing (POS)

        self.init_ui()

    def init_ui(self) -> None:
        """Initialize user interface."""
        self.setWindowTitle("KK Pharmacy Management System")
        self.setMinimumSize(1400, 800)

        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Main layout
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = self.create_sidebar()
        main_layout.addWidget(self.sidebar)

        # Content area
        content_frame = QFrame()
        content_frame.setObjectName("contentArea")
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        # Stacked widget for pages
        self.pages = QStackedWidget()

        # Create pages
        self.dashboard_page = DashboardPage(
            self.inventory_service,
            self.billing_service,
            self.settings_service,
            self.backup_scheduler
        )
        # Connect dashboard navigation signals
        self.dashboard_page.navigate_to_page.connect(self.show_page)
        self.dashboard_page.navigate_to_reports_tab.connect(self.switch_reports_tab)
        
        self.inventory_page = InventoryPage(self.inventory_service)
        self.billing_page = BillingPage(
            self.inventory_service,
            self.billing_service,
            self.settings_service,
            self.current_user
        )
        self.returns_page = ReturnsPage(self.returns_service, self.inventory_service, self.user_role)
        self.reports_page = ReportsPage(
            self.inventory_service,
            self.billing_service,
            self.settings_service
        )
        self.settings_page = SettingsPage(self.settings_service)
        
        # User Management page (only for SUPERUSER and ADMIN)
        self.user_management_page = UserManagementPage(self.user_service, self.current_user)

        # Add pages
        # Page indices:
        # 0 = Dashboard
        # 1 = Inventory
        # 2 = Billing/POS
        # 3 = Returns
        # 4 = Reports
        # 5 = Settings
        # 6 = User Management
        self.pages.addWidget(self.dashboard_page)      # Index 0
        self.pages.addWidget(self.inventory_page)      # Index 1
        self.pages.addWidget(self.billing_page)        # Index 2
        self.pages.addWidget(self.returns_page)        # Index 3
        self.pages.addWidget(self.reports_page)        # Index 4
        self.pages.addWidget(self.settings_page)       # Index 5
        self.pages.addWidget(self.user_management_page) # Index 6

        content_layout.addWidget(self.pages)
        main_layout.addWidget(content_frame)

        # Start on Billing page (no password required for POS)
        self.show_page(2)

    def create_sidebar(self) -> QFrame:
        """
        Create sidebar navigation with role-based menu items.

        Returns:
            Sidebar frame widget
        """
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(5)

        # Logo/Title
        title_frame = QFrame()
        title_frame.setStyleSheet("background-color: transparent;")
        title_layout = QVBoxLayout(title_frame)
        title_layout.setContentsMargins(20, 10, 20, 20)

        app_title = QLabel("KK Pharmacy")
        app_title.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        app_title.setStyleSheet("color: #FFFFFF; background-color: transparent;")
        app_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_layout.addWidget(app_title)

        app_subtitle = QLabel("Management System")
        app_subtitle.setFont(QFont("Segoe UI", 12))
        app_subtitle.setStyleSheet("color: rgba(255, 255, 255, 0.8); background-color: transparent;")
        app_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_layout.addWidget(app_subtitle)

        # User info and role label
        username = self.current_user.get('username', 'Unknown')
        user_label = QLabel(f"👤 {username}")
        user_label.setFont(QFont("Segoe UI", 12))
        user_label.setStyleSheet("color: #FFFFFF; background-color: transparent; padding: 5px;")
        user_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_layout.addWidget(user_label)

        # Role badge with color coding
        role_colors = {
            'SUPERUSER': '#9B59B6',  # Purple
            'ADMIN': '#E67E22',       # Orange
            'USER': '#00A99D'         # Teal
        }
        role_color = role_colors.get(self.user_role, '#00A99D')
        role_label = QLabel(f"🔑 {self.user_role}")
        role_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        role_label.setStyleSheet(f"color: {role_color}; background-color: rgba(255,255,255,0.1); border-radius: 12px; padding: 6px 12px;")
        role_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_layout.addWidget(role_label)

        layout.addWidget(title_frame)

        # Navigation buttons
        self.nav_buttons = []

        # Define navigation items based on role
        # Page indices:
        # 0 = Dashboard
        # 1 = Inventory
        # 2 = Billing/POS
        # 3 = Returns
        # 4 = Reports
        # 5 = Settings
        # 6 = User Management
        
        if self.user_role == "USER":
            # Staff users: only Billing and Returns
            nav_items = [
                ("💳 Billing / POS", 2),
                ("↩️ Returns", 3),
            ]
        elif self.user_role == "ADMIN":
            # Admin: all except User Management for superusers
            nav_items = [
                ("📊 Dashboard", 0),
                ("📦 Inventory", 1),
                ("💳 Billing / POS", 2),
                ("↩️ Returns", 3),
                ("📈 Reports", 4),
                ("⚙️ Settings", 5),
                ("👥 User Management", 6),
            ]
        else:  # SUPERUSER
            # Superuser: full access
            nav_items = [
                ("📊 Dashboard", 0),
                ("📦 Inventory", 1),
                ("💳 Billing / POS", 2),
                ("↩️ Returns", 3),
                ("📈 Reports", 4),
                ("⚙️ Settings", 5),
                ("👥 User Management", 6),
            ]

        for text, page_index in nav_items:
            button = QPushButton(text)
            button.setObjectName("sidebarButton")
            button.setFont(QFont("Segoe UI", 13))
            button.setMinimumHeight(48)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(lambda checked, idx=page_index: self.show_page(idx))
            layout.addWidget(button)
            # Store all buttons with their page index for proper indexing
            while len(self.nav_buttons) <= page_index:
                self.nav_buttons.append(None)
            self.nav_buttons[page_index] = button

        layout.addStretch()

        # Logout button
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        logout_btn.setMinimumHeight(50)
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #E74C3C;
                color: white;
                border: none;
                border-radius: 10px;
                margin: 10px 15px;
                padding: 12px;
            }
            QPushButton:hover {
                background-color: #C0392B;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)

        # Footer
        footer = QLabel("© 2026 KK Pharmacy")
        footer.setFont(QFont("Segoe UI", 10))
        footer.setStyleSheet("color: rgba(255, 255, 255, 0.7); padding: 10px;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer)

        return sidebar

    def logout(self) -> None:
        """Handle logout action."""
        reply = QMessageBox.question(
            self,
            "Confirm Logout",
            f"Are you sure you want to logout?\n\nUser: {self.current_user.get('full_name', 'Unknown')}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            # Close the main window and restart the application
            self.close()
            # Restart the application by importing and calling main
            import sys
            import os
            python = sys.executable
            os.execl(python, python, *sys.argv)

    def show_page(self, index: int) -> None:
        """
        Show page at given index with role-based access control.

        Args:
            index: Page index
        """
        page_names = {
            0: "Dashboard",
            1: "Inventory Management",
            2: "Billing / POS",
            3: "Returns Management",
            4: "Sales Reports",
            5: "Settings",
            6: "User Management"
        }

        # Role-based access control
        # USER role: can only access Billing/POS (index 2) and Returns (index 3)
        # ADMIN role: can access all pages
        # SUPERUSER role: can access all pages
        
        if self.user_role == "USER":
            # Staff users can only access Billing and Returns
            if index not in [2, 3]:
                QMessageBox.warning(
                    self,
                    "Access Denied",
                    f"You do not have permission to access {page_names.get(index, 'this page')}.\n"
                    "Staff users can only access Billing/POS and Returns."
                )
                return

        # Update current page index
        self.current_page_index = index

        # Update navigation button states
        self.update_nav_buttons(index)

        # Switch page
        self.pages.setCurrentIndex(index)

        # Refresh data when switching to pages
        self.refresh_current_page(index)

    def refresh_current_page(self, index: int) -> None:
        """
        Refresh data for the current page.

        Args:
            index: Page index
        """
        if index == 0:  # Dashboard
            self.dashboard_page.refresh_data()
        elif index == 1:  # Inventory
            if hasattr(self.inventory_page, 'refresh_data'):
                self.inventory_page.refresh_data()
        elif index == 2:  # Billing/POS
            if hasattr(self.billing_page, 'refresh_data'):
                self.billing_page.refresh_data()
        elif index == 3:  # Returns
            if hasattr(self.returns_page, 'refresh_data'):
                self.returns_page.refresh_data()
        elif index == 4:  # Reports
            if hasattr(self.reports_page, 'refresh_data'):
                self.reports_page.refresh_data()

    def update_nav_button_lock(self, index: int, locked: bool) -> None:
        """
        Update the lock icon on a navigation button.

        Args:
            index: Button index
            locked: Whether the page is locked
        """
        page_names = ["Dashboard", "Inventory", "Billing / POS", "Reports", "Settings"]
        if index < len(self.nav_buttons):
            icon = "🔒 " if locked else ""
            self.nav_buttons[index].setText(f"{icon}{page_names[index]}")

    def update_nav_buttons(self, active_index: int) -> None:
        """
        Update navigation button states.

        Args:
            active_index: Index of the active page
        """
        for i, button in enumerate(self.nav_buttons):
            if button is not None:
                button.setProperty("active", "true" if i == active_index else "false")
                button.style().unpolish(button)
                button.style().polish(button)

    def switch_reports_tab(self, tab_index: int) -> None:
        """
        Switch to a specific tab in the Reports page.

        Args:
            tab_index: Tab index (0=Sales Reports, 1=Inventory Reports)
        """
        if tab_index == 0:
            self.reports_page.switch_to_sales_tab()
        elif tab_index == 1:
            self.reports_page.switch_to_inventory_tab()

    def closeEvent(self, event) -> None:
        """Handle window close event."""
        self.db_manager.close()
        event.accept()
