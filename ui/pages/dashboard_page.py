"""
Dashboard Page Module
Shows summary cards and statistics with modern design.
Clickable cards show detailed information.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QFrame, QTableWidget, QTableWidgetItem, 
                              QHeaderView, QPushButton, QSizePolicy, QGraphicsDropShadowEffect,
                              QScrollArea, QDialog, QAbstractItemView)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont
from datetime import datetime

from services.inventory_service import InventoryService
from services.billing_service import BillingService
from services.settings_service import SettingsService


class DetailDialog(QDialog):
    """Dialog to show detailed information when clicking on dashboard cards."""
    
    def __init__(self, parent, title, icon, color, headers, data, empty_message="No data available"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumSize(700, 500)
        self.setModal(True)
        self.init_ui(title, icon, color, headers, data, empty_message)
    
    def init_ui(self, title, icon, color, headers, data, empty_message):
        self.setStyleSheet("QDialog { background-color: #F5F5F5; }")
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Header
        header = QFrame()
        header.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border: none;
            }}
        """)
        header.setMinimumHeight(80)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(25, 20, 25, 20)
        
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 32))
        icon_label.setStyleSheet("color: white; background: transparent;")
        header_layout.addWidget(icon_label)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))
        title_label.setStyleSheet("color: white; background: transparent;")
        header_layout.addWidget(title_label)
        
        count_label = QLabel(f"({len(data)} items)")
        count_label.setFont(QFont("Segoe UI", 14))
        count_label.setStyleSheet("color: rgba(255,255,255,0.8); background: transparent;")
        header_layout.addWidget(count_label)
        
        header_layout.addStretch()
        
        close_btn = QPushButton("✕")
        close_btn.setFixedSize(40, 40)
        close_btn.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: rgba(255,255,255,0.2);
                color: white;
                border: none;
                border-radius: 20px;
            }
            QPushButton:hover {
                background-color: rgba(255,255,255,0.3);
            }
        """)
        close_btn.clicked.connect(self.close)
        header_layout.addWidget(close_btn)
        
        layout.addWidget(header)
        
        # Content
        content = QWidget()
        content.setStyleSheet("background-color: white;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 20, 20, 20)
        
        # Table
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        table.setAlternatingRowColors(True)
        table.setStyleSheet(f"""
            QTableWidget {{
                border: 1px solid #E0E0E0;
                border-radius: 10px;
                background-color: white;
                alternate-background-color: #FAFAFA;
                gridline-color: #F0F0F0;
            }}
            QTableWidget::item {{
                padding: 12px;
                color: #333333;
                border-bottom: 1px solid #F0F0F0;
            }}
            QTableWidget::item:selected {{
                background-color: {color}20;
                color: #333333;
            }}
            QHeaderView::section {{
                background-color: {color};
                color: white;
                padding: 14px;
                border: none;
                font-weight: bold;
                font-size: 12px;
            }}
        """)
        
        if data:
            table.setRowCount(len(data))
            for r, row in enumerate(data):
                for c, cell in enumerate(row):
                    item = QTableWidgetItem(str(cell))
                    item.setFont(QFont("Segoe UI", 11))
                    table.setItem(r, c, item)
                table.setRowHeight(r, 50)
        else:
            table.setRowCount(1)
            item = QTableWidgetItem(empty_message)
            item.setForeground(QColor("#27AE60"))
            item.setFont(QFont("Segoe UI", 12))
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            table.setItem(0, 0, item)
            table.setSpan(0, 0, 1, len(headers))
            table.setRowHeight(0, 60)
        
        content_layout.addWidget(table)
        
        # Close button at bottom
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        close_btn2 = QPushButton("Close")
        close_btn2.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        close_btn2.setMinimumSize(120, 45)
        close_btn2.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn2.setStyleSheet(f"""
            QPushButton {{
                background-color: {color};
                color: white;
                border: none;
                border-radius: 10px;
                padding: 10px 30px;
            }}
            QPushButton:hover {{
                background-color: {color}DD;
            }}
        """)
        close_btn2.clicked.connect(self.close)
        btn_layout.addWidget(close_btn2)
        
        content_layout.addLayout(btn_layout)
        
        layout.addWidget(content)


class DashboardPage(QWidget):
    """Dashboard page showing key metrics."""

    LOW_STOCK_THRESHOLD = 2
    
    # Signal to navigate to other pages (int = page index)
    navigate_to_page = pyqtSignal(int)
    # Signal to navigate to reports with specific tab (int = tab index: 0=sales, 1=inventory)
    navigate_to_reports_tab = pyqtSignal(int)

    def __init__(self, inventory_service: InventoryService,
                 billing_service: BillingService,
                 settings_service: SettingsService,
                 backup_scheduler=None):
        super().__init__()
        self.inventory_service = inventory_service
        self.billing_service = billing_service
        self.settings_service = settings_service
        self.backup_scheduler = backup_scheduler
        self.backup_status_widget = None
        self._is_google_authenticated = False  # Initialize authentication status
        self.build_ui()
    
    def go_to_inventory(self):
        """Navigate to inventory page."""
        self.navigate_to_page.emit(1)  # Index 1 is Inventory
    
    def go_to_billing(self):
        """Navigate to billing/POS page."""
        self.navigate_to_page.emit(2)  # Index 2 is Billing/POS
    
    def go_to_sales_reports(self):
        """Navigate to reports page (Sales Reports tab)."""
        self.navigate_to_reports_tab.emit(0)  # Tab 0 is Sales Reports
        self.navigate_to_page.emit(3)  # Index 3 is Reports
    
    def go_to_inventory_reports(self):
        """Navigate to reports page (Inventory Reports tab)."""
        self.navigate_to_reports_tab.emit(1)  # Tab 1 is Inventory Reports
        self.navigate_to_page.emit(3)  # Index 3 is Reports

    def add_shadow(self, widget, blur=15, offset=3, color=QColor(0, 0, 0, 30)):
        """Add drop shadow effect to widget."""
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(blur)
        shadow.setXOffset(offset)
        shadow.setYOffset(offset)
        shadow.setColor(color)
        widget.setGraphicsEffect(shadow)

    def build_ui(self):
        """Build the user interface."""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Scroll area for content
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background-color: #F5F5F5; border: none; }")
        
        # Content widget
        content = QWidget()
        content.setStyleSheet("background-color: #F5F5F5;")
        layout = QVBoxLayout(content)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Header Section
        header = QHBoxLayout()
        header.setSpacing(15)
        
        # Title with icon
        title_container = QHBoxLayout()
        title_container.setSpacing(10)
        
        # Dashboard icon (using emoji as placeholder)
        icon_label = QLabel("📊")
        icon_label.setFont(QFont("DejaVu Sans", 28))
        icon_label.setStyleSheet("background: transparent; border: none;")
        title_container.addWidget(icon_label)
        
        title_text = QVBoxLayout()
        page_title = QLabel("Dashboard")
        page_title.setFont(QFont("DejaVu Sans", 26, QFont.Weight.Bold))
        page_title.setStyleSheet("color: #1a1a2e; background: transparent; border: none;")
        title_text.addWidget(page_title)
        
        welcome_text = QLabel("Welcome back! Here's KK Pharmacy overview")
        welcome_text.setFont(QFont("DejaVu Sans", 11))
        welcome_text.setStyleSheet("color: #666666; background: transparent; border: none;")
        title_text.addWidget(welcome_text)
        title_container.addLayout(title_text)
        
        header.addLayout(title_container)
        header.addStretch()
        
        # Date and refresh
        right_section = QVBoxLayout()
        right_section.setAlignment(Qt.AlignmentFlag.AlignRight)
        
        today = datetime.now()
        date_text = QLabel(today.strftime("📅 %A, %B %d, %Y"))
        date_text.setFont(QFont("DejaVu Sans", 11))
        date_text.setStyleSheet("color: #666666; background: transparent; border: none;")
        date_text.setAlignment(Qt.AlignmentFlag.AlignRight)
        right_section.addWidget(date_text)
        
        time_text = QLabel(today.strftime("🕐 %I:%M %p"))
        time_text.setFont(QFont("DejaVu Sans", 10))
        time_text.setStyleSheet("color: #888888; background: transparent; border: none;")
        time_text.setAlignment(Qt.AlignmentFlag.AlignRight)
        right_section.addWidget(time_text)
        
        header.addLayout(right_section)
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setFont(QFont("DejaVu Sans", 11, QFont.Weight.Bold))
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #00A99D;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 24px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #008F85;
            }
            QPushButton:pressed {
                background-color: #007A72;
            }
        """)
        refresh_btn.clicked.connect(self.refresh_data)
        header.addWidget(refresh_btn)
        
        layout.addLayout(header)

        # Backup Status Notification
        backup_status_widget = self.create_backup_status_widget()
        if backup_status_widget:
            layout.addWidget(backup_status_widget)

        # Load data
        try:
            total_products = self.inventory_service.get_total_medicines_count()
            low_stock_items = self.inventory_service.get_low_stock_medicines(self.LOW_STOCK_THRESHOLD)
            expiring_items = self.inventory_service.get_expiring_medicines(30)
            expired_items = self.inventory_service.get_expired_medicines()
            
            today_date = today.strftime('%Y-%m-%d')
            today_sales = self.billing_service.get_daily_sales(today_date)
            today_revenue = sum(s['grand_total'] for s in today_sales)
            
            month_start = today.strftime('%Y-%m-01')
            month_end = today.strftime('%Y-%m-%d')
            monthly_data = self.billing_service.get_sales_summary(month_start, month_end)
        except Exception as e:
            print("Dashboard data error:", e)
            total_products = 0
            low_stock_items = []
            expiring_items = []
            expired_items = []
            today_revenue = 0
            today_sales = []
            monthly_data = {'total_invoices': 0, 'total_sales': 0, 'average_sale': 0}

        # Quick Actions Section
        actions_title = QLabel("⚡ Quick Actions")
        actions_title.setFont(QFont("DejaVu Sans", 16, QFont.Weight.Bold))
        actions_title.setStyleSheet("color: #1a1a2e; background: transparent; border: none;")
        layout.addWidget(actions_title)
        
        actions_row = QHBoxLayout()
        actions_row.setSpacing(15)
        
        # Inventory Button
        inventory_btn = self.make_action_button(
            "📦", "Inventory", "Manage your stock",
            "#3498DB", "#EBF5FB", self.go_to_inventory
        )
        actions_row.addWidget(inventory_btn)
        
        # Sales/Billing Button
        sales_btn = self.make_action_button(
            "🛒", "New Sale", "Create a new invoice",
            "#27AE60", "#EAFAF1", self.go_to_billing
        )
        actions_row.addWidget(sales_btn)
        
        # Sales Reports Button
        sales_reports_btn = self.make_action_button(
            "📈", "Sales Reports", "View sales analytics",
            "#9B59B6", "#F5EEF8", self.go_to_sales_reports
        )
        actions_row.addWidget(sales_reports_btn)
        
        # Inventory Reports Button
        inventory_reports_btn = self.make_action_button(
            "📋", "Stock Reports", "View inventory reports",
            "#E67E22", "#FDF2E9", self.go_to_inventory_reports
        )
        actions_row.addWidget(inventory_reports_btn)
        
        actions_row.addStretch()
        layout.addLayout(actions_row)

        # Store data for click handlers
        self.all_products = self.inventory_service.get_all_medicines() if total_products > 0 else []
        self.low_stock_items = low_stock_items
        self.expiring_items = expiring_items
        self.expired_items = expired_items
        self.today_sales = today_sales
        self.monthly_data = monthly_data

        # Stats Row 1 - Main metrics (clickable)
        stats1 = QHBoxLayout()
        stats1.setSpacing(20)
        stats1.addWidget(self.make_clickable_card(
            "💊", "TOTAL PRODUCTS", str(total_products), 
            "Items in Inventory • Click to view", "#00A99D", "#E8F8F7",
            self.show_all_products
        ))
        stats1.addWidget(self.make_clickable_card(
            "💰", "TODAY'S SALES", f"Rs. {int(today_revenue):,}", 
            f"{len(today_sales)} invoice(s) • Click to view", "#F7941D", "#FFF5E6",
            self.show_today_sales
        ))
        stats1.addWidget(self.make_clickable_card(
            "⚠️", "LOW STOCK", str(len(low_stock_items)), 
            "Need restocking • Click to view", "#E74C3C", "#FDEDEC",
            self.show_low_stock
        ))
        layout.addLayout(stats1)

        # Stats Row 2 - Secondary metrics (clickable)
        stats2 = QHBoxLayout()
        stats2.setSpacing(20)
        stats2.addWidget(self.make_clickable_card(
            "⏰", "EXPIRING SOON", str(len(expiring_items)), 
            "Within 30 days • Click to view", "#F39C12", "#FEF9E7",
            self.show_expiring_soon
        ))
        stats2.addWidget(self.make_clickable_card(
            "❌", "EXPIRED", str(len(expired_items)), 
            "Needs attention • Click to view", "#C0392B", "#F9EBEA",
            self.show_expired
        ))
        stats2.addWidget(self.make_clickable_card(
            "📈", "MONTHLY REVENUE", f"Rs. {int(monthly_data.get('total_sales', 0)):,}", 
            f"{monthly_data.get('total_invoices', 0)} invoice(s) • Click to view", "#27AE60", "#EAFAF1",
            self.show_monthly_sales
        ))
        layout.addLayout(stats2)

        # Tables Section Title
        tables_title = QLabel("📋 Quick Overview")
        tables_title.setFont(QFont("DejaVu Sans", 16, QFont.Weight.Bold))
        tables_title.setStyleSheet("color: #1a1a2e; background: transparent; border: none; margin-top: 10px;")
        layout.addWidget(tables_title)

        # Tables Row
        tables = QHBoxLayout()
        tables.setSpacing(20)

        # Low Stock Table
        low_data = [[item['name'], f"{item['quantity']} left"] for item in low_stock_items[:5]]
        tables.addWidget(self.make_table(
            "🔴 Low Stock Alerts", "#E74C3C", 
            ["Medicine", "Remaining"], low_data, 
            "✅ All items well stocked!"
        ))

        # Expiring Table
        exp_data = []
        for item in expiring_items[:5]:
            try:
                exp_date = datetime.strptime(item['expiry_date'], '%Y-%m-%d')
                days_left = (exp_date - datetime.now()).days
                exp_data.append([item['name'], f"{days_left} days left"])
            except:
                exp_data.append([item['name'], "N/A"])
        tables.addWidget(self.make_table(
            "🟡 Expiring Soon", "#F7941D", 
            ["Medicine", "Time Left"], exp_data, 
            "✅ No items expiring soon!"
        ))

        layout.addLayout(tables)

        # Monthly Summary Section
        summary_title = QLabel("📊 Monthly Summary")
        summary_title.setFont(QFont("DejaVu Sans", 16, QFont.Weight.Bold))
        summary_title.setStyleSheet("color: #1a1a2e; background: transparent; border: none; margin-top: 10px;")
        layout.addWidget(summary_title)

        summary = QHBoxLayout()
        summary.setSpacing(15)
        summary.addWidget(self.make_summary("💊", "Total Medicines", str(total_products), "#00A99D"))
        summary.addWidget(self.make_summary("🧾", "Invoices", str(monthly_data.get('total_invoices', 0)), "#3498DB"))
        summary.addWidget(self.make_summary("💵", "Revenue", f"Rs. {int(monthly_data.get('total_sales', 0)):,}", "#27AE60"))
        summary.addWidget(self.make_summary("📊", "Avg Sale", f"Rs. {int(monthly_data.get('average_sale', 0)):,}", "#9B59B6"))
        layout.addLayout(summary)

        layout.addStretch()
        
        scroll.setWidget(content)
        main_layout.addWidget(scroll)

    def make_action_button(self, icon, title, subtitle, color, bg_color, callback):
        """Create a quick action button."""
        btn_frame = QFrame()
        btn_frame.setFixedSize(200, 100)
        btn_frame.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_frame.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border: 2px solid {color};
                border-radius: 16px;
            }}
            QFrame:hover {{
                background-color: {bg_color};
                border: 2px solid {color};
            }}
        """)
        self.add_shadow(btn_frame, blur=10, offset=2)
        
        # Make the frame clickable
        btn_frame.mousePressEvent = lambda e: callback()
        
        layout = QHBoxLayout(btn_frame)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(12)
        
        # Icon
        icon_container = QFrame()
        icon_container.setFixedSize(50, 50)
        icon_container.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border-radius: 12px;
                border: none;
            }}
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("DejaVu Sans", 22))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("background: transparent; border: none;")
        icon_layout.addWidget(icon_label)
        layout.addWidget(icon_container)
        
        # Text content
        text_container = QWidget()
        text_container.setStyleSheet("background: transparent;")
        text_layout = QVBoxLayout(text_container)
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(2)
        
        title_label = QLabel(title)
        title_label.setFont(QFont("DejaVu Sans", 14, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        text_layout.addWidget(title_label)
        
        subtitle_label = QLabel(subtitle)
        subtitle_label.setFont(QFont("DejaVu Sans", 9))
        subtitle_label.setStyleSheet("color: #888888; background: transparent; border: none;")
        text_layout.addWidget(subtitle_label)
        
        layout.addWidget(text_container)
        
        return btn_frame

    def make_card(self, icon, title, value, subtitle, color, bg_color):
        """Create a modern stat card with icon."""
        card = QFrame()
        card.setMinimumHeight(130)
        card.setMaximumHeight(150)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border: none;
                border-radius: 16px;
            }}
        """)
        self.add_shadow(card)
        
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(15)
        
        # Icon container
        icon_container = QFrame()
        icon_container.setFixedSize(60, 60)
        icon_container.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border-radius: 15px;
                border: none;
            }}
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("DejaVu Sans", 24))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("background: transparent; border: none;")
        icon_layout.addWidget(icon_label)
        card_layout.addWidget(icon_container)
        
        # Content area
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        box = QVBoxLayout(content)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(5)
        
        t = QLabel(title)
        t.setFont(QFont("DejaVu Sans", 10, QFont.Weight.Bold))
        t.setStyleSheet(f"color: #888888; background: transparent; border: none; letter-spacing: 1px;")
        box.addWidget(t)
        
        v = QLabel(value)
        v.setFont(QFont("DejaVu Sans", 26, QFont.Weight.Bold))
        v.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        box.addWidget(v)
        
        s = QLabel(subtitle)
        s.setFont(QFont("DejaVu Sans", 10))
        s.setStyleSheet("color: #999999; background: transparent; border: none;")
        box.addWidget(s)
        
        card_layout.addWidget(content)
        card_layout.addStretch()
        
        return card

    def make_table(self, title, color, headers, rows, empty_text):
        """Create a modern data table."""
        frame = QFrame()
        frame.setMinimumHeight(200)
        frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: none;
                border-radius: 16px;
            }
        """)
        self.add_shadow(frame)
        
        box = QVBoxLayout(frame)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(0)
        
        # Header
        hdr = QFrame()
        hdr.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border-radius: 16px 16px 0 0;
                border: none;
            }}
        """)
        hdr.setMinimumHeight(50)
        hdr_box = QHBoxLayout(hdr)
        hdr_box.setContentsMargins(20, 12, 20, 12)
        hdr_lbl = QLabel(title)
        hdr_lbl.setFont(QFont("DejaVu Sans", 13, QFont.Weight.Bold))
        hdr_lbl.setStyleSheet("color: white; background: transparent; border: none;")
        hdr_box.addWidget(hdr_lbl)
        
        count_label = QLabel(f"({len(rows)} items)")
        count_label.setFont(QFont("DejaVu Sans", 10))
        count_label.setStyleSheet("color: rgba(255,255,255,0.8); background: transparent; border: none;")
        hdr_box.addWidget(count_label)
        hdr_box.addStretch()
        
        box.addWidget(hdr)
        
        # Table
        tbl = QTableWidget()
        tbl.setColumnCount(len(headers))
        tbl.setHorizontalHeaderLabels(headers)
        tbl.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tbl.verticalHeader().setVisible(False)
        tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        tbl.setAlternatingRowColors(True)
        tbl.setStyleSheet(f"""
            QTableWidget {{
                border: none;
                background-color: #FFFFFF;
                alternate-background-color: #FAFAFA;
                gridline-color: #F0F0F0;
            }}
            QTableWidget::item {{
                padding: 12px;
                color: #333333;
                border-bottom: 1px solid #F0F0F0;
            }}
            QTableWidget::item:selected {{
                background-color: {color}20;
                color: #333333;
            }}
            QHeaderView::section {{
                background-color: #F8F9FA;
                color: #555555;
                padding: 12px;
                border: none;
                border-bottom: 2px solid #E0E0E0;
                font-weight: bold;
                font-size: 12px;
            }}
            QHeaderView::section:first {{
                text-align: left;
                padding-left: 15px;
            }}
        """)
        
        # Set header alignment - first column (Medicine) left-aligned
        tbl.horizontalHeaderItem(0).setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        if len(headers) > 1:
            tbl.horizontalHeaderItem(1).setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        
        if rows:
            tbl.setRowCount(len(rows))
            for r, row in enumerate(rows):
                for c, cell in enumerate(row):
                    item = QTableWidgetItem(str(cell))
                    item.setFont(QFont("DejaVu Sans", 11))
                    
                    # Set alignment based on column
                    if c == 0:
                        # Medicine name - left aligned
                        item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                    else:
                        # Remaining/Time Left - center aligned
                        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                        item.setForeground(QColor(color))
                        item.setFont(QFont("DejaVu Sans", 11, QFont.Weight.Bold))
                    
                    tbl.setItem(r, c, item)
            tbl.setRowHeight(0, 45)
            for i in range(len(rows)):
                tbl.setRowHeight(i, 45)
        else:
            tbl.setRowCount(1)
            item = QTableWidgetItem(empty_text)
            item.setForeground(QColor("#27AE60"))
            item.setFont(QFont("DejaVu Sans", 12))
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            tbl.setItem(0, 0, item)
            tbl.setSpan(0, 0, 1, len(headers))
            tbl.setRowHeight(0, 60)
        
        box.addWidget(tbl)
        return frame

    def make_summary(self, icon, title, value, color):
        """Create a modern summary box."""
        frame = QFrame()
        frame.setMinimumHeight(90)
        frame.setMaximumHeight(100)
        frame.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        frame.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 12px;
                border: none;
            }
        """)
        self.add_shadow(frame, blur=10, offset=2)
        
        frame_layout = QHBoxLayout(frame)
        frame_layout.setContentsMargins(15, 15, 15, 15)
        frame_layout.setSpacing(12)
        
        # Icon
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("DejaVu Sans", 20))
        icon_label.setStyleSheet("background: transparent; border: none;")
        frame_layout.addWidget(icon_label)
        
        # Content area
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        box = QVBoxLayout(content)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(3)
        
        t = QLabel(title)
        t.setFont(QFont("DejaVu Sans", 9, QFont.Weight.Bold))
        t.setStyleSheet("color: #888888; background: transparent; border: none;")
        box.addWidget(t)
        
        v = QLabel(value)
        v.setFont(QFont("DejaVu Sans", 18, QFont.Weight.Bold))
        v.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        box.addWidget(v)
        
        frame_layout.addWidget(content)
        frame_layout.addStretch()
        
        return frame

    def make_clickable_card(self, icon, title, value, subtitle, color, bg_color, callback):
        """Create a clickable modern stat card with icon."""
        card = QFrame()
        card.setMinimumHeight(130)
        card.setMaximumHeight(150)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #FFFFFF;
                border: 2px solid transparent;
                border-radius: 16px;
            }}
            QFrame:hover {{
                border: 2px solid {color};
                background-color: {bg_color};
            }}
        """)
        self.add_shadow(card)
        
        # Make clickable
        card.mousePressEvent = lambda e: callback()
        
        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(15)
        
        # Icon container
        icon_container = QFrame()
        icon_container.setFixedSize(60, 60)
        icon_container.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border-radius: 15px;
                border: none;
            }}
        """)
        icon_layout = QVBoxLayout(icon_container)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("DejaVu Sans", 24))
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet("background: transparent; border: none;")
        icon_layout.addWidget(icon_label)
        card_layout.addWidget(icon_container)
        
        # Content area
        content = QWidget()
        content.setStyleSheet("background: transparent;")
        box = QVBoxLayout(content)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(5)
        
        t = QLabel(title)
        t.setFont(QFont("DejaVu Sans", 10, QFont.Weight.Bold))
        t.setStyleSheet(f"color: #888888; background: transparent; border: none; letter-spacing: 1px;")
        box.addWidget(t)
        
        v = QLabel(value)
        v.setFont(QFont("DejaVu Sans", 26, QFont.Weight.Bold))
        v.setStyleSheet(f"color: {color}; background: transparent; border: none;")
        box.addWidget(v)
        
        s = QLabel(subtitle)
        s.setFont(QFont("DejaVu Sans", 9))
        s.setStyleSheet("color: #999999; background: transparent; border: none;")
        box.addWidget(s)
        
        card_layout.addWidget(content)
        card_layout.addStretch()
        
        return card

    def show_all_products(self):
        """Show all products in a dialog."""
        data = []
        for item in self.all_products:
            data.append([
                item.get('name', ''),
                item.get('generic_name', ''),
                f"Rs. {item.get('price', 0):.2f}",
                str(item.get('quantity', 0)),
                item.get('expiry_date', 'N/A')
            ])
        
        dialog = DetailDialog(
            self, "All Products", "💊", "#00A99D",
            ["Name", "Generic Name", "Price", "Qty", "Expiry"],
            data, "No products in inventory"
        )
        dialog.exec()

    def show_today_sales(self):
        """Show today's sales in a dialog."""
        data = []
        for sale in self.today_sales:
            data.append([
                sale.get('invoice_number', ''),
                sale.get('customer_name', 'Walk-in'),
                f"Rs. {sale.get('grand_total', 0):.2f}",
                sale.get('payment_method', 'Cash'),
                sale.get('created_at', '')[:16] if sale.get('created_at') else ''
            ])
        
        dialog = DetailDialog(
            self, "Today's Sales", "💰", "#F7941D",
            ["Invoice #", "Customer", "Amount", "Payment", "Time"],
            data, "No sales today"
        )
        dialog.exec()

    def show_low_stock(self):
        """Show low stock items in a dialog."""
        data = []
        for item in self.low_stock_items:
            data.append([
                item.get('name', ''),
                item.get('generic_name', ''),
                str(item.get('quantity', 0)),
                f"Rs. {item.get('price', 0):.2f}",
                item.get('expiry_date', 'N/A')
            ])
        
        dialog = DetailDialog(
            self, "Low Stock Items", "⚠️", "#E74C3C",
            ["Name", "Generic Name", "Qty Left", "Price", "Expiry"],
            data, "All items are well stocked!"
        )
        dialog.exec()

    def show_expiring_soon(self):
        """Show expiring soon items in a dialog."""
        data = []
        for item in self.expiring_items:
            try:
                exp_date = datetime.strptime(item['expiry_date'], '%Y-%m-%d')
                days_left = (exp_date - datetime.now()).days
                days_text = f"{days_left} days"
            except:
                days_text = "N/A"
            
            data.append([
                item.get('name', ''),
                item.get('generic_name', ''),
                str(item.get('quantity', 0)),
                item.get('expiry_date', 'N/A'),
                days_text
            ])
        
        dialog = DetailDialog(
            self, "Expiring Soon", "⏰", "#F39C12",
            ["Name", "Generic Name", "Qty", "Expiry Date", "Days Left"],
            data, "No items expiring soon!"
        )
        dialog.exec()

    def show_expired(self):
        """Show expired items in a dialog."""
        data = []
        for item in self.expired_items:
            try:
                exp_date = datetime.strptime(item['expiry_date'], '%Y-%m-%d')
                days_expired = (datetime.now() - exp_date).days
                days_text = f"{days_expired} days ago"
            except:
                days_text = "N/A"
            
            data.append([
                item.get('name', ''),
                item.get('generic_name', ''),
                str(item.get('quantity', 0)),
                item.get('expiry_date', 'N/A'),
                days_text
            ])
        
        dialog = DetailDialog(
            self, "Expired Items", "❌", "#C0392B",
            ["Name", "Generic Name", "Qty", "Expiry Date", "Expired"],
            data, "No expired items!"
        )
        dialog.exec()

    def show_monthly_sales(self):
        """Show monthly sales summary in a dialog."""
        # Get monthly sales data
        today = datetime.now()
        month_start = today.strftime('%Y-%m-01')
        month_end = today.strftime('%Y-%m-%d')
        
        try:
            monthly_sales = self.billing_service.get_sales_by_date_range(month_start, month_end)
        except:
            monthly_sales = []
        
        data = []
        for sale in monthly_sales:
            data.append([
                sale.get('invoice_number', ''),
                sale.get('customer_name', 'Walk-in'),
                f"Rs. {sale.get('grand_total', 0):.2f}",
                sale.get('payment_method', 'Cash'),
                sale.get('created_at', '')[:10] if sale.get('created_at') else ''
            ])
        
        dialog = DetailDialog(
            self, "Monthly Sales", "📈", "#27AE60",
            ["Invoice #", "Customer", "Amount", "Payment", "Date"],
            data, "No sales this month"
        )
        dialog.exec()

    def create_backup_status_widget(self):
        """Create a backup status notification widget."""
        if not self.backup_scheduler:
            return None
        
        try:
            status = self.backup_scheduler.get_status()
            last_backup = status.get('last_backup_time', 'Never')
            last_status = status.get('last_backup_status', '')
            last_cloud_sync = status.get('last_cloud_sync_time', 'Never')
            
            # Check if cloud backup is needed based on local tracking (no network call)
            needs_cloud_backup = self.backup_scheduler.needs_cloud_backup(hours=24)
            
            # Determine if cloud backup is working based on last status
            cloud_ok = last_cloud_sync != 'Never' and 'Success' in str(last_status)
            cloud_pending = 'Partial' in str(last_status) or 'Local' in str(last_status)
            
            # Don't show notification if everything is OK and no backup needed
            if cloud_ok and not cloud_pending and not needs_cloud_backup:
                self._is_google_authenticated = True  # Assume authenticated if last backup was successful
                return None
            
            # Check if token file exists (quick local check, no network call)
            token_exists = self.backup_scheduler.has_token_file()
            
            # Store authentication status for use in trigger_manual_backup
            # We assume authenticated if token exists and last backup was successful
            self._is_google_authenticated = token_exists and (cloud_ok or last_cloud_sync != 'Never')
            
            # Create notification widget
            frame = QFrame()
            frame.setMinimumHeight(70)
            frame.setMaximumHeight(80)
            self.backup_status_widget = frame  # Store reference for later hiding
            
            if not self._is_google_authenticated:
                # Not authenticated - need to authenticate first
                bg_color = "#FFF3CD"
                border_color = "#F7941D"
                icon = "🔐"
                title = "Google Drive Not Connected"
                message = "Click 'Connect & Backup' to authenticate with Google Drive."
                button_text = "🔗 Connect & Backup"
            elif needs_cloud_backup or cloud_pending:
                # Authenticated but backup needed
                bg_color = "#E8F4FD"
                border_color = "#3498DB"
                icon = "☁️"
                title = "Cloud Backup Needed"
                if last_cloud_sync == 'Never':
                    message = "No cloud backup found. Click to upload backup to Google Drive."
                else:
                    message = f"Last cloud sync: {last_cloud_sync}. Click to sync now."
                button_text = "☁️ Backup Now"
            else:
                # Info - no recent backup
                bg_color = "#E8F4FD"
                border_color = "#3498DB"
                icon = "ℹ️"
                title = "Backup Status"
                message = f"Last backup: {last_backup}"
                button_text = "☁️ Backup Now"
            
            frame.setStyleSheet(f"""
                QFrame {{
                    background-color: {bg_color};
                    border: 2px solid {border_color};
                    border-radius: 12px;
                }}
            """)
            
            layout = QHBoxLayout(frame)
            layout.setContentsMargins(15, 10, 15, 10)
            layout.setSpacing(15)
            
            # Icon
            icon_label = QLabel(icon)
            icon_label.setFont(QFont("DejaVu Sans", 24))
            icon_label.setStyleSheet("background: transparent; border: none;")
            layout.addWidget(icon_label)
            
            # Text content
            text_container = QWidget()
            text_container.setStyleSheet("background: transparent;")
            text_layout = QVBoxLayout(text_container)
            text_layout.setContentsMargins(0, 0, 0, 0)
            text_layout.setSpacing(2)
            
            title_label = QLabel(title)
            title_label.setFont(QFont("DejaVu Sans", 12, QFont.Weight.Bold))
            title_label.setStyleSheet(f"color: {border_color}; background: transparent; border: none;")
            text_layout.addWidget(title_label)
            
            message_label = QLabel(message)
            message_label.setFont(QFont("DejaVu Sans", 10))
            message_label.setStyleSheet("color: #666666; background: transparent; border: none;")
            message_label.setWordWrap(True)
            text_layout.addWidget(message_label)
            
            layout.addWidget(text_container, 1)
            
            # Backup Now button
            backup_btn = QPushButton(button_text)
            backup_btn.setFont(QFont("DejaVu Sans", 10, QFont.Weight.Bold))
            backup_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            backup_btn.setMinimumWidth(140)
            backup_btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {border_color};
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 10px 15px;
                }}
                QPushButton:hover {{
                    background-color: {border_color}DD;
                }}
            """)
            backup_btn.clicked.connect(self.trigger_manual_backup)
            layout.addWidget(backup_btn)
            
            # Dismiss button
            dismiss_btn = QPushButton("✕")
            dismiss_btn.setFixedSize(30, 30)
            dismiss_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            dismiss_btn.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #999999;
                    border: none;
                    border-radius: 15px;
                    font-size: 16px;
                }
                QPushButton:hover {
                    background-color: rgba(0,0,0,0.1);
                    color: #666666;
                }
            """)
            dismiss_btn.clicked.connect(lambda: frame.hide())
            layout.addWidget(dismiss_btn)
            
            return frame
            
        except Exception as e:
            print(f"Error creating backup status widget: {e}")
            return None

    def trigger_manual_backup(self):
        """Trigger a manual backup - directly uploads if already authenticated."""
        from PyQt6.QtWidgets import QMessageBox
        
        if not self.backup_scheduler:
            QMessageBox.warning(self, "Backup", "Backup scheduler not available.")
            return
        
        # Check if already authenticated
        is_authenticated = getattr(self, '_is_google_authenticated', False)
        
        # Check if backup is already up-to-date (within last hour)
        hours_since_sync = self.backup_scheduler.get_hours_since_cloud_sync()
        
        if is_authenticated:
            # Check if backup was done very recently (within 1 hour)
            if hours_since_sync >= 0 and hours_since_sync < 1:
                # Backup is very recent - ask if they really want to backup again
                minutes_ago = int(hours_since_sync * 60)
                reply = QMessageBox.question(
                    self,
                    "Backup Already Up-to-Date",
                    f"✅ Your last cloud backup was {minutes_ago} minutes ago.\n\n"
                    "Your data is already safely backed up to Google Drive.\n\n"
                    "Do you still want to create another backup?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No
                )
                
                if reply == QMessageBox.StandardButton.No:
                    # Hide the banner since backup is up-to-date
                    if self.backup_status_widget:
                        self.backup_status_widget.hide()
                    return
            
            # Already authenticated - just confirm and upload directly
            if hours_since_sync >= 0 and hours_since_sync < 24:
                hours_text = f"{hours_since_sync:.1f} hours ago"
            else:
                hours_text = "more than 24 hours ago" if hours_since_sync >= 24 else "never"
            
            reply = QMessageBox.question(
                self,
                "Cloud Backup",
                f"Upload backup to Google Drive now?\n\n"
                f"Last cloud sync: {hours_text}\n\n"
                "This will create a new backup and sync to your Google Drive.",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Show brief progress message
                QMessageBox.information(
                    self,
                    "Backup Started",
                    "Backup is uploading to Google Drive...\n\n"
                    "The dashboard will refresh when complete."
                )
                
                # Run backup in background thread (no browser needed)
                import threading
                def run_backup():
                    try:
                        success = self.backup_scheduler.run_backup_now(allow_browser=False)
                        # Schedule refresh on main thread using QTimer
                        from PyQt6.QtCore import QTimer
                        QTimer.singleShot(0, self.refresh_data)
                    except Exception as e:
                        print(f"Manual backup failed: {e}")
                
                backup_thread = threading.Thread(target=run_backup, daemon=True)
                backup_thread.start()
        else:
            # Not authenticated - need to open browser for first-time auth
            reply = QMessageBox.question(
                self,
                "Connect to Google Drive",
                "This will connect your Google Drive account for automatic backups.\n\n"
                "A browser window will open for Google authentication.\n"
                "You only need to do this once - the connection will be saved.\n\n"
                "Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.Yes
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Show progress message
                QMessageBox.information(
                    self,
                    "Authentication Required",
                    "A browser window will open for Google authentication.\n\n"
                    "Please sign in with your Google account and allow access.\n\n"
                    "The dashboard will refresh when complete."
                )
                
                # Run backup in background thread (with browser auth)
                import threading
                def run_backup():
                    try:
                        success = self.backup_scheduler.run_backup_now(allow_browser=True)
                        # Schedule refresh on main thread using QTimer
                        from PyQt6.QtCore import QTimer
                        QTimer.singleShot(0, self.refresh_data)
                    except Exception as e:
                        print(f"Manual backup failed: {e}")
                
                backup_thread = threading.Thread(target=run_backup, daemon=True)
                backup_thread.start()

    def refresh_data(self):
        """Refresh the dashboard."""
        if self.layout():
            QWidget().setLayout(self.layout())
        self.build_ui()
