"""
Reports Page Module
View sales reports, low stock, and expiry reports.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTableWidget, QTableWidgetItem,
                              QComboBox, QDateEdit, QTabWidget, QFrame,
                              QHeaderView, QGridLayout, QMessageBox)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QColor, QFont
from datetime import datetime
from pathlib import Path

from services.inventory_service import InventoryService
from services.billing_service import BillingService
from services.settings_service import SettingsService
from utils.pdf_generator import PDFGenerator


class ReportsPage(QWidget):
    """Reports and analytics page."""

    def __init__(self, inventory_service: InventoryService,
                 billing_service: BillingService,
                 settings_service: SettingsService):
        """
        Initialize reports page.

        Args:
            inventory_service: InventoryService instance
            billing_service: BillingService instance
            settings_service: SettingsService instance
        """
        super().__init__()
        self.inventory_service = inventory_service
        self.billing_service = billing_service
        self.settings_service = settings_service
        self.init_ui()

    def init_ui(self) -> None:
        """Initialize user interface."""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Title
        title_label = QLabel("Reports & Analytics")
        title_label.setObjectName("titleLabel")
        layout.addWidget(title_label)

        # Tab widget with styled tabs
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                background-color: #FFFFFF;
                margin-top: -1px;
            }
            QTabBar::tab {
                background-color: #F5F5F5;
                color: #666666;
                border: 1px solid #E0E0E0;
                border-bottom: none;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                padding: 12px 30px;
                margin-right: 4px;
                font-size: 13px;
                font-weight: 600;
                min-width: 140px;
            }
            QTabBar::tab:selected {
                background-color: #00A99D;
                color: #FFFFFF;
                border: 1px solid #00A99D;
                border-bottom: none;
            }
            QTabBar::tab:hover:!selected {
                background-color: #E8F8F7;
                color: #00A99D;
            }
            QTabBar::tab:first {
                margin-left: 0px;
            }
        """)

        # Sales reports tab
        self.tabs.addTab(self.create_sales_tab(), "📈  Sales Reports")

        # Inventory reports tab
        self.tabs.addTab(self.create_inventory_tab(), "📦  Inventory Reports")

        layout.addWidget(self.tabs)

        self.setLayout(layout)
        
        # Load all sales data by default
        self.load_all_sales_data()
    
    def switch_to_sales_tab(self):
        """Switch to Sales Reports tab."""
        self.tabs.setCurrentIndex(0)
    
    def switch_to_inventory_tab(self):
        """Switch to Inventory Reports tab."""
        self.tabs.setCurrentIndex(1)

    def create_sales_tab(self) -> QWidget:
        """
        Create sales reports tab.

        Returns:
            Tab widget
        """
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)

        # Date filters
        filter_frame = QFrame()
        filter_frame.setObjectName("card")
        filter_frame.setProperty("class", "card")
        filter_layout = QHBoxLayout(filter_frame)

        filter_layout.addWidget(QLabel("From:"))
        self.sales_start_date = QDateEdit()
        self.sales_start_date.setCalendarPopup(True)
        self.sales_start_date.setDate(QDate.currentDate().addMonths(-1))
        filter_layout.addWidget(self.sales_start_date)

        filter_layout.addWidget(QLabel("To:"))
        self.sales_end_date = QDateEdit()
        self.sales_end_date.setCalendarPopup(True)
        self.sales_end_date.setDate(QDate.currentDate())
        filter_layout.addWidget(self.sales_end_date)

        generate_btn = QPushButton("Generate Report")
        generate_btn.setObjectName("successButton")
        generate_btn.clicked.connect(self.generate_sales_report)
        filter_layout.addWidget(generate_btn)

        # PDF Download Button
        self.sales_pdf_btn = QPushButton("📄 Download PDF")
        self.sales_pdf_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.sales_pdf_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.sales_pdf_btn.setStyleSheet("""
            QPushButton {
                background-color: #E74C3C;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #C0392B;
            }
            QPushButton:pressed {
                background-color: #A93226;
            }
        """)
        self.sales_pdf_btn.clicked.connect(self.download_sales_pdf)
        filter_layout.addWidget(self.sales_pdf_btn)

        # Clear Filter Button
        self.clear_sales_btn = QPushButton("🔄 Clear Filter")
        self.clear_sales_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.clear_sales_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_sales_btn.setToolTip("Clear date filter and show all sales data")
        self.clear_sales_btn.setStyleSheet("""
            QPushButton {
                background-color: #95A5A6;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #7F8C8D;
            }
            QPushButton:pressed {
                background-color: #6C7A7D;
            }
        """)
        self.clear_sales_btn.clicked.connect(self.clear_sales_filter)
        filter_layout.addWidget(self.clear_sales_btn)

        filter_layout.addStretch()

        layout.addWidget(filter_frame)

        # Summary cards
        self.sales_summary_layout = QGridLayout()
        self.sales_summary_layout.setSpacing(15)
        layout.addLayout(self.sales_summary_layout)

        # Sales table (header separated from body so the vertical scrollbar starts below the header)
        sales_container = QFrame()
        sales_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 10px;
            }
        """)
        sales_layout = QVBoxLayout(sales_container)
        sales_layout.setContentsMargins(0, 0, 0, 0)
        sales_layout.setSpacing(0)

        # Header table (non-scrollable)
        self.sales_header = QTableWidget()
        self.sales_header.setColumnCount(7)
        self.sales_header.setRowCount(0)
        self.sales_header.setHorizontalHeaderLabels([
            "Invoice #", "Date", "Subtotal", "Discount Type",
            "Discount Value", "Discount Amount", "Grand Total"
        ])
        self.sales_header.setFixedHeight(42)
        self.sales_header.verticalHeader().setVisible(False)
        self.sales_header.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.sales_header.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.sales_header.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        self.sales_header.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        self.sales_header.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }
            QHeaderView::section {
                background-color: #00A99D;
                color: white;
                padding: 12px 8px;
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
        # Set fixed column widths for header
        sales_header_obj = self.sales_header.horizontalHeader()
        sales_header_obj.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        sales_header_obj.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # Invoice #
        self.sales_header.setColumnWidth(0, 150)
        sales_header_obj.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)  # Date
        self.sales_header.setColumnWidth(1, 140)
        sales_header_obj.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)  # Subtotal
        self.sales_header.setColumnWidth(2, 90)
        sales_header_obj.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Discount Type
        self.sales_header.setColumnWidth(3, 100)
        sales_header_obj.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Discount Value
        self.sales_header.setColumnWidth(4, 100)
        sales_header_obj.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)  # Discount Amount
        self.sales_header.setColumnWidth(5, 120)
        sales_header_obj.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)  # Grand Total - stretch
        sales_layout.addWidget(self.sales_header)

        # Body table (scrollable)
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(7)
        self.sales_table.horizontalHeader().setVisible(False)
        self.sales_table.verticalHeader().setVisible(False)
        self.sales_table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        self.sales_table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        # Set matching fixed column widths for body
        body_header = self.sales_table.horizontalHeader()
        body_header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.sales_table.setColumnWidth(0, 150)
        body_header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.sales_table.setColumnWidth(1, 140)
        body_header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.sales_table.setColumnWidth(2, 90)
        body_header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.sales_table.setColumnWidth(3, 100)
        body_header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.sales_table.setColumnWidth(4, 100)
        body_header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.sales_table.setColumnWidth(5, 120)
        body_header.setSectionResizeMode(6, QHeaderView.ResizeMode.Stretch)
        self.sales_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.sales_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.sales_table.setShowGrid(False)
        self.sales_table.setAlternatingRowColors(True)
        self.sales_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
                gridline-color: transparent;
                outline: none;
            }
            QTableWidget::item {
                padding: 10px 8px;
                border-bottom: 1px solid #F0F0F0;
            }
            QTableWidget::item:alternate {
                background-color: #FAFAFA;
            }
        """)

        # Sync horizontal scroll between header and body
        self.sales_table.horizontalScrollBar().valueChanged.connect(
            self.sales_header.horizontalScrollBar().setValue
        )

        sales_layout.addWidget(self.sales_table)
        layout.addWidget(sales_container)

        # Medicine type sales
        type_label = QLabel("Sales by Medicine Type:")
        type_label.setStyleSheet("font-size: 16px; font-weight: 600; margin-top: 15px;")
        layout.addWidget(type_label)

        # Medicine type sales table (header separated from body)
        type_container = QFrame()
        type_container.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E0E0E0;
                border-radius: 10px;
            }
        """)
        type_layout = QVBoxLayout(type_container)
        type_layout.setContentsMargins(0, 0, 0, 0)
        type_layout.setSpacing(0)

        self.type_sales_header = QTableWidget()
        self.type_sales_header.setColumnCount(4)
        self.type_sales_header.setRowCount(0)
        self.type_sales_header.setHorizontalHeaderLabels([
            "Medicine Type", "Quantity Sold", "Total Sales", "Invoice Count"
        ])
        self.type_sales_header.setFixedHeight(42)
        self.type_sales_header.verticalHeader().setVisible(False)
        self.type_sales_header.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.type_sales_header.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.type_sales_header.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        self.type_sales_header.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        self.type_sales_header.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
            }
            QHeaderView::section {
                background-color: #00A99D;
                color: white;
                padding: 12px 8px;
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
        type_header_obj = self.type_sales_header.horizontalHeader()
        type_header_obj.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        type_header_obj.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        type_layout.addWidget(self.type_sales_header)

        self.type_sales_table = QTableWidget()
        self.type_sales_table.setColumnCount(4)
        self.type_sales_table.horizontalHeader().setVisible(False)
        self.type_sales_table.verticalHeader().setVisible(False)
        self.type_sales_table.setVerticalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        self.type_sales_table.setHorizontalScrollMode(QTableWidget.ScrollMode.ScrollPerPixel)
        type_body_header = self.type_sales_table.horizontalHeader()
        type_body_header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.type_sales_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.type_sales_table.setShowGrid(False)
        self.type_sales_table.setAlternatingRowColors(True)
        self.type_sales_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
                gridline-color: transparent;
                outline: none;
            }
            QTableWidget::item {
                padding: 10px 8px;
                border-bottom: 1px solid #F0F0F0;
            }
            QTableWidget::item:alternate {
                background-color: #FAFAFA;
            }
        """)

        self.type_sales_table.horizontalScrollBar().valueChanged.connect(
            self.type_sales_header.horizontalScrollBar().setValue
        )

        type_layout.addWidget(self.type_sales_table)
        layout.addWidget(type_container)

        return tab

    def create_inventory_tab(self) -> QWidget:
        """
        Create inventory reports tab.

        Returns:
            Tab widget
        """
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setSpacing(15)

        # Report type selector
        selector_layout = QHBoxLayout()

        selector_layout.addWidget(QLabel("Report Type:"))

        self.inventory_report_type = QComboBox()
        self.inventory_report_type.addItems([
            "All Inventory",
            "Low Stock Items",
            "Expiring Soon (30 days)",
            "Expired Medicines"
        ])
        self.inventory_report_type.currentTextChanged.connect(self.generate_inventory_report)
        selector_layout.addWidget(self.inventory_report_type, 1)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.generate_inventory_report)
        selector_layout.addWidget(refresh_btn)

        # PDF Download Button
        self.inventory_pdf_btn = QPushButton("📄 Download PDF")
        self.inventory_pdf_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.inventory_pdf_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.inventory_pdf_btn.setStyleSheet("""
            QPushButton {
                background-color: #E74C3C;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #C0392B;
            }
            QPushButton:pressed {
                background-color: #A93226;
            }
        """)
        self.inventory_pdf_btn.clicked.connect(self.download_inventory_pdf)
        selector_layout.addWidget(self.inventory_pdf_btn)

        selector_layout.addStretch()

        layout.addLayout(selector_layout)

        # Inventory table
        self.inventory_table = QTableWidget()
        self.inventory_table.setColumnCount(10)
        # Use shorter header names to prevent truncation
        self.inventory_table.setHorizontalHeaderLabels([
            "ID", "Name", "Company", "Type", "Batch", "Qty",
            "Price", "Buy Date", "Expiry", "Status"
        ])
        inv_header = self.inventory_table.horizontalHeader()
        inv_header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        inv_header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.inventory_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.inventory_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.inventory_table)

        # Generate initial report
        self.generate_inventory_report()

        return tab

    def generate_sales_report(self) -> None:
        """Generate sales report for selected date range."""
        start_date = self.sales_start_date.date().toString("yyyy-MM-dd")
        end_date = self.sales_end_date.date().toString("yyyy-MM-dd")

        # Get summary
        summary = self.billing_service.get_sales_summary(start_date, end_date)

        # Clear and update summary cards
        for i in reversed(range(self.sales_summary_layout.count())):
            self.sales_summary_layout.itemAt(i).widget().deleteLater()

        summary_data = [
            ("Total Invoices", str(summary['total_invoices']), "#89b4fa"),
            ("Total Sales", f"Rs. {summary['total_sales']:,.2f}", "#a6e3a1"),
            ("Average Sale", f"Rs. {summary['average_sale']:,.2f}", "#fab387"),
        ]

        for idx, (title, value, color) in enumerate(summary_data):
            card = self.create_summary_card(title, value, color)
            self.sales_summary_layout.addWidget(card, 0, idx)

        # Get invoices
        invoices = self.billing_service.get_sales_summary(start_date, end_date)

        # Get actual invoice list
        start_dt = datetime.strptime(start_date, '%Y-%m-%d')
        end_dt = datetime.strptime(end_date, '%Y-%m-%d')

        all_invoices = self.billing_service.get_all_invoices()
        filtered_invoices = [
            inv for inv in all_invoices
            if start_date <= inv['invoice_date'][:10] <= end_date
        ]

        # Populate sales table
        self.sales_table.setRowCount(0)
        for invoice in filtered_invoices:
            row = self.sales_table.rowCount()
            self.sales_table.insertRow(row)

            # Invoice # - center aligned (matching header)
            invoice_item = QTableWidgetItem(invoice['invoice_number'])
            invoice_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sales_table.setItem(row, 0, invoice_item)

            # Date - center aligned
            date_item = QTableWidgetItem(invoice['invoice_date'])
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sales_table.setItem(row, 1, date_item)

            # Subtotal - center aligned (matching header)
            subtotal_item = QTableWidgetItem(f"Rs. {invoice['subtotal']:.2f}")
            subtotal_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sales_table.setItem(row, 2, subtotal_item)

            # Discount Type - center aligned
            discount_type_item = QTableWidgetItem(invoice['discount_type'].title())
            discount_type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sales_table.setItem(row, 3, discount_type_item)

            # Discount Value - center aligned
            discount_value_item = QTableWidgetItem(str(invoice['discount_value']))
            discount_value_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sales_table.setItem(row, 4, discount_value_item)

            # Discount Amount - center aligned (matching header)
            discount_amount_item = QTableWidgetItem(f"Rs. {invoice['discount_amount']:.2f}")
            discount_amount_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sales_table.setItem(row, 5, discount_amount_item)

            # Grand Total - center aligned (matching header)
            grand_total_item = QTableWidgetItem(f"Rs. {invoice['grand_total']:.2f}")
            grand_total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.sales_table.setItem(row, 6, grand_total_item)

        # Get sales by medicine type
        type_sales = self.billing_service.get_sales_by_medicine_type(start_date, end_date)

        self.type_sales_table.setRowCount(0)
        for type_data in type_sales:
            row = self.type_sales_table.rowCount()
            self.type_sales_table.insertRow(row)

            # Medicine Type - center aligned (matching header)
            type_item = QTableWidgetItem(type_data['medicine_type'])
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.type_sales_table.setItem(row, 0, type_item)

            # Quantity Sold - center aligned
            qty_item = QTableWidgetItem(str(type_data['quantity_sold']))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.type_sales_table.setItem(row, 1, qty_item)

            # Total Sales - center aligned (matching header)
            sales_item = QTableWidgetItem(f"Rs. {type_data['total_sales']:.2f}")
            sales_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.type_sales_table.setItem(row, 2, sales_item)

            # Invoice Count - center aligned
            count_item = QTableWidgetItem(str(type_data['invoice_count']))
            count_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.type_sales_table.setItem(row, 3, count_item)

    def generate_inventory_report(self) -> None:
        """Generate inventory report based on selected type."""
        report_type = self.inventory_report_type.currentText()

        if report_type == "All Inventory":
            medicines = self.inventory_service.get_all_medicines()
        elif report_type == "Low Stock Items":
            settings = self.settings_service.get_settings()
            threshold = settings['low_stock_threshold'] if settings else 10
            medicines = self.inventory_service.get_low_stock_medicines(threshold)
        elif report_type == "Expiring Soon (30 days)":
            medicines = self.inventory_service.get_expiring_medicines(30)
        else:  # Expired
            medicines = self.inventory_service.get_expired_medicines()

        # Populate table
        self.inventory_table.setRowCount(0)

        # Get settings for low stock threshold
        settings = self.settings_service.get_settings()
        low_stock_threshold = settings['low_stock_threshold'] if settings else 10

        for medicine in medicines:
            row = self.inventory_table.rowCount()
            self.inventory_table.insertRow(row)

            # ID - center aligned
            id_item = QTableWidgetItem(str(medicine['id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.inventory_table.setItem(row, 0, id_item)

            # Name - center aligned (matching header)
            name_item = QTableWidgetItem(medicine['name'])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.inventory_table.setItem(row, 1, name_item)

            # Company - center aligned (matching header)
            company_item = QTableWidgetItem(medicine['company_name'])
            company_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.inventory_table.setItem(row, 2, company_item)

            # Type - center aligned
            type_item = QTableWidgetItem(medicine['medicine_type'])
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.inventory_table.setItem(row, 3, type_item)

            # Batch - center aligned
            batch_item = QTableWidgetItem(medicine['batch_number'])
            batch_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.inventory_table.setItem(row, 4, batch_item)

            # Quantity - center aligned
            qty_item = QTableWidgetItem(str(medicine['quantity']))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.inventory_table.setItem(row, 5, qty_item)

            # Sale Price - center aligned (matching header)
            price_item = QTableWidgetItem(f"Rs. {medicine['sale_price']:.2f}")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.inventory_table.setItem(row, 6, price_item)

            # Purchase Date - center aligned
            purchase_date_item = QTableWidgetItem(medicine['purchase_date'])
            purchase_date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.inventory_table.setItem(row, 7, purchase_date_item)

            # Expiry Date - center aligned
            expiry_date_item = QTableWidgetItem(medicine['expiry_date'])
            expiry_date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.inventory_table.setItem(row, 8, expiry_date_item)

            # Status - determine based on report type or actual status for All Inventory
            if report_type == "Low Stock Items":
                status = "Low Stock"
                color = QColor("#f9e2af")
            elif report_type == "Expired Medicines":
                status = "Expired"
                color = QColor("#f38ba8")
            elif report_type == "Expiring Soon (30 days)":
                expiry_date = datetime.strptime(medicine['expiry_date'], '%Y-%m-%d')
                days = (expiry_date - datetime.now()).days
                status = f"Expires in {days} days"
                color = QColor("#fab387")
            else:  # All Inventory - determine status dynamically
                expiry_date = datetime.strptime(medicine['expiry_date'], '%Y-%m-%d')
                days_to_expiry = (expiry_date - datetime.now()).days
                quantity = medicine['quantity']
                
                if days_to_expiry < 0:
                    status = "Expired"
                    color = QColor("#f38ba8")
                elif days_to_expiry <= 30:
                    status = f"Expires in {days_to_expiry}d"
                    color = QColor("#fab387")
                elif quantity <= low_stock_threshold:
                    status = "Low Stock"
                    color = QColor("#f9e2af")
                else:
                    status = "In Stock"
                    color = QColor("#a6e3a1")

            status_item = QTableWidgetItem(status)
            status_item.setBackground(color)
            status_item.setForeground(QColor("#1e1e2e"))
            self.inventory_table.setItem(row, 9, status_item)

    def create_summary_card(self, title: str, value: str, color: str) -> QFrame:
        """
        Create summary card.

        Args:
            title: Card title
            value: Value to display
            color: Color for title

        Returns:
            QFrame widget
        """
        card = QFrame()
        card.setObjectName("card")
        card.setProperty("class", "card")
        card.setFixedHeight(100)

        layout = QVBoxLayout(card)
        layout.setSpacing(8)
        layout.setContentsMargins(15, 12, 15, 12)

        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {color}; font-size: 12px; font-weight: 600; text-transform: uppercase;")
        layout.addWidget(title_label)

        # For currency values, separate Rs. and amount for better alignment
        if value.startswith("Rs."):
            # Create horizontal layout for Rs. and amount
            value_layout = QHBoxLayout()
            value_layout.setSpacing(5)
            value_layout.setContentsMargins(0, 0, 0, 0)
            
            rs_label = QLabel("Rs.")
            rs_label.setStyleSheet(f"color: {color}; font-size: 16px; font-weight: 600;")
            value_layout.addWidget(rs_label)
            
            # Extract the amount part (after "Rs. ")
            amount = value[4:] if len(value) > 4 else value[3:]
            amount_label = QLabel(amount)
            amount_label.setStyleSheet(f"color: {color}; font-size: 24px; font-weight: 700;")
            value_layout.addWidget(amount_label)
            
            value_layout.addStretch()
            layout.addLayout(value_layout)
        else:
            value_label = QLabel(value)
            value_label.setStyleSheet(f"color: {color}; font-size: 24px; font-weight: 700;")
            layout.addWidget(value_label)

        layout.addStretch()

        return card

    def download_sales_pdf(self) -> None:
        """Generate and download Sales Report as PDF."""
        try:
            # Check if there's data to export
            if self.sales_table.rowCount() == 0:
                QMessageBox.warning(
                    self, "No Data",
                    "No sales data to export.\n\nPlease generate a report first by clicking 'Generate Report'."
                )
                return

            # Get date range
            start_date = self.sales_start_date.date().toString("yyyy-MM-dd")
            end_date = self.sales_end_date.date().toString("yyyy-MM-dd")

            # Get summary data
            summary = self.billing_service.get_sales_summary(start_date, end_date)

            # Get pharmacy info
            pharmacy_info = self.settings_service.get_settings()
            if not pharmacy_info:
                pharmacy_info = {
                    'pharmacy_name': 'KK Pharmacy',
                    'phone': '',
                    'address': ''
                }

            # Create reports directory
            reports_dir = Path("reports")
            reports_dir.mkdir(exist_ok=True)

            # Generate filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"Sales_Report_{start_date}_to_{end_date}_{timestamp}.pdf"
            filepath = reports_dir / filename

            # Generate PDF using reportlab
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

            doc = SimpleDocTemplate(
                str(filepath),
                pagesize=A4,
                rightMargin=0.5 * inch,
                leftMargin=0.5 * inch,
                topMargin=0.5 * inch,
                bottomMargin=0.5 * inch
            )

            elements = []
            styles = getSampleStyleSheet()

            # Title style
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=20,
                textColor=colors.HexColor('#00A99D'),
                spaceAfter=6,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )

            # Subtitle style
            subtitle_style = ParagraphStyle(
                'Subtitle',
                parent=styles['Normal'],
                fontSize=12,
                textColor=colors.HexColor('#666666'),
                alignment=TA_CENTER,
                spaceAfter=20
            )

            # Header
            elements.append(Paragraph(pharmacy_info.get('pharmacy_name', 'KK Pharmacy'), title_style))
            elements.append(Paragraph(f"Sales Report: {start_date} to {end_date}", subtitle_style))
            elements.append(Spacer(1, 0.2 * inch))

            # Summary section
            summary_title = ParagraphStyle(
                'SummaryTitle',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=colors.HexColor('#2c3e50'),
                spaceAfter=10,
                fontName='Helvetica-Bold'
            )
            elements.append(Paragraph("Summary", summary_title))

            summary_data = [
                ['Total Invoices', 'Total Sales', 'Average Sale'],
                [
                    str(summary['total_invoices']),
                    f"Rs. {summary['total_sales']:,.2f}",
                    f"Rs. {summary['average_sale']:,.2f}"
                ]
            ]

            summary_table = Table(summary_data, colWidths=[2.3 * inch, 2.3 * inch, 2.3 * inch])
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#00A99D')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 10),
                ('FONT', (0, 1), (-1, -1), 'Helvetica', 10),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 10),
            ]))
            elements.append(summary_table)
            elements.append(Spacer(1, 0.3 * inch))

            # Invoice details section
            elements.append(Paragraph("Invoice Details", summary_title))

            # Get data from table
            invoice_data = [['Invoice #', 'Date', 'Subtotal', 'Discount', 'Grand Total']]
            for row in range(self.sales_table.rowCount()):
                invoice_data.append([
                    self.sales_table.item(row, 0).text() if self.sales_table.item(row, 0) else '',
                    self.sales_table.item(row, 1).text()[:10] if self.sales_table.item(row, 1) else '',
                    self.sales_table.item(row, 2).text() if self.sales_table.item(row, 2) else '',
                    self.sales_table.item(row, 5).text() if self.sales_table.item(row, 5) else '',
                    self.sales_table.item(row, 6).text() if self.sales_table.item(row, 6) else '',
                ])

            invoice_table = Table(invoice_data, colWidths=[1.4 * inch, 1.2 * inch, 1.3 * inch, 1.3 * inch, 1.3 * inch])
            invoice_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 9),
                ('FONT', (0, 1), (-1, -1), 'Helvetica', 8),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
            ]))
            elements.append(invoice_table)
            elements.append(Spacer(1, 0.3 * inch))

            # Sales by Medicine Type section
            if self.type_sales_table.rowCount() > 0:
                elements.append(Paragraph("Sales by Medicine Type", summary_title))

                type_data = [['Medicine Type', 'Quantity Sold', 'Total Sales', 'Invoice Count']]
                for row in range(self.type_sales_table.rowCount()):
                    type_data.append([
                        self.type_sales_table.item(row, 0).text() if self.type_sales_table.item(row, 0) else '',
                        self.type_sales_table.item(row, 1).text() if self.type_sales_table.item(row, 1) else '',
                        self.type_sales_table.item(row, 2).text() if self.type_sales_table.item(row, 2) else '',
                        self.type_sales_table.item(row, 3).text() if self.type_sales_table.item(row, 3) else '',
                    ])

                type_table = Table(type_data, colWidths=[2 * inch, 1.5 * inch, 1.7 * inch, 1.3 * inch])
                type_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 9),
                    ('FONT', (0, 1), (-1, -1), 'Helvetica', 8),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                ]))
                elements.append(type_table)

            # Footer
            elements.append(Spacer(1, 0.5 * inch))
            footer_style = ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.HexColor('#888888'),
                alignment=TA_CENTER
            )
            elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", footer_style))

            # Build PDF
            doc.build(elements)

            # Open the PDF
            pdf_gen = PDFGenerator()
            pdf_gen.open_pdf(str(filepath))

            QMessageBox.information(
                self, "Success",
                f"✅ Sales Report PDF generated successfully!\n\nSaved to: {filepath}"
            )

        except Exception as e:
            QMessageBox.critical(
                self, "Error",
                f"❌ Failed to generate PDF:\n\n{str(e)}"
            )

    def clear_sales_filter(self) -> None:
        """Clear date filter and show all sales data."""
        # Reset date range to show all data (from beginning of time to today)
        # Set start date to a very early date to include all records
        self.sales_start_date.setDate(QDate(2020, 1, 1))
        self.sales_end_date.setDate(QDate.currentDate())
        
        # Generate report with all data
        self.generate_sales_report()

    def load_all_sales_data(self) -> None:
        """Load all sales data without date filter (called on page init)."""
        # Get all invoices
        all_invoices = self.billing_service.get_all_invoices()
        
        if not all_invoices:
            return
        
        # Find the earliest and latest dates
        dates = [inv['invoice_date'][:10] for inv in all_invoices if inv.get('invoice_date')]
        if dates:
            earliest_date = min(dates)
            latest_date = max(dates)
            
            # Set date range to cover all data
            self.sales_start_date.setDate(QDate.fromString(earliest_date, "yyyy-MM-dd"))
            self.sales_end_date.setDate(QDate.currentDate())
        
        # Generate the report
        self.generate_sales_report()

    def download_inventory_pdf(self) -> None:
        """Generate and download Inventory Report as PDF."""
        try:
            # Check if there's data to export
            if self.inventory_table.rowCount() == 0:
                QMessageBox.warning(
                    self, "No Data",
                    "No inventory data to export.\n\nThe current report has no items."
                )
                return

            # Get report type
            report_type = self.inventory_report_type.currentText()

            # Get pharmacy info
            pharmacy_info = self.settings_service.get_settings()
            if not pharmacy_info:
                pharmacy_info = {
                    'pharmacy_name': 'KK Pharmacy',
                    'phone': '',
                    'address': ''
                }

            # Create reports directory
            reports_dir = Path("reports")
            reports_dir.mkdir(exist_ok=True)

            # Generate filename with timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            report_name = report_type.replace(" ", "_").replace("(", "").replace(")", "")
            filename = f"Inventory_Report_{report_name}_{timestamp}.pdf"
            filepath = reports_dir / filename

            # Generate PDF using reportlab
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

            doc = SimpleDocTemplate(
                str(filepath),
                pagesize=A4,
                rightMargin=0.4 * inch,
                leftMargin=0.4 * inch,
                topMargin=0.5 * inch,
                bottomMargin=0.5 * inch
            )

            elements = []
            styles = getSampleStyleSheet()

            # Title style
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=20,
                textColor=colors.HexColor('#00A99D'),
                spaceAfter=6,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )

            # Subtitle style
            subtitle_style = ParagraphStyle(
                'Subtitle',
                parent=styles['Normal'],
                fontSize=12,
                textColor=colors.HexColor('#666666'),
                alignment=TA_CENTER,
                spaceAfter=20
            )

            # Header
            elements.append(Paragraph(pharmacy_info.get('pharmacy_name', 'KK Pharmacy'), title_style))
            elements.append(Paragraph(f"Inventory Report: {report_type}", subtitle_style))
            elements.append(Spacer(1, 0.2 * inch))

            # Summary
            summary_style = ParagraphStyle(
                'Summary',
                parent=styles['Normal'],
                fontSize=11,
                textColor=colors.HexColor('#2c3e50'),
                alignment=TA_LEFT,
                spaceAfter=15
            )
            elements.append(Paragraph(f"<b>Total Items:</b> {self.inventory_table.rowCount()}", summary_style))
            elements.append(Spacer(1, 0.1 * inch))

            # Determine header color based on report type
            if report_type == "All Inventory":
                header_color = colors.HexColor('#00A99D')  # Teal for all inventory
            elif report_type == "Low Stock Items":
                header_color = colors.HexColor('#f39c12')  # Orange for low stock
            elif report_type == "Expired Medicines":
                header_color = colors.HexColor('#e74c3c')  # Red for expired
            else:  # Expiring Soon
                header_color = colors.HexColor('#e67e22')  # Dark orange for expiring

            # Inventory table data
            inventory_data = [['Name', 'Company', 'Type', 'Batch', 'Qty', 'Price', 'Expiry', 'Status']]
            for row in range(self.inventory_table.rowCount()):
                inventory_data.append([
                    self.inventory_table.item(row, 1).text()[:20] if self.inventory_table.item(row, 1) else '',
                    self.inventory_table.item(row, 2).text()[:15] if self.inventory_table.item(row, 2) else '',
                    self.inventory_table.item(row, 3).text()[:10] if self.inventory_table.item(row, 3) else '',
                    self.inventory_table.item(row, 4).text() if self.inventory_table.item(row, 4) else '',
                    self.inventory_table.item(row, 5).text() if self.inventory_table.item(row, 5) else '',
                    self.inventory_table.item(row, 6).text() if self.inventory_table.item(row, 6) else '',
                    self.inventory_table.item(row, 8).text() if self.inventory_table.item(row, 8) else '',
                    self.inventory_table.item(row, 9).text()[:15] if self.inventory_table.item(row, 9) else '',
                ])

            inventory_table = Table(
                inventory_data,
                colWidths=[1.1 * inch, 0.9 * inch, 0.7 * inch, 0.7 * inch, 0.5 * inch, 0.8 * inch, 0.8 * inch, 0.9 * inch]
            )
            inventory_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), header_color),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONT', (0, 0), (-1, 0), 'Helvetica-Bold', 8),
                ('FONT', (0, 1), (-1, -1), 'Helvetica', 7),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ecf0f1')]),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
            ]))
            elements.append(inventory_table)

            # Footer
            elements.append(Spacer(1, 0.5 * inch))
            footer_style = ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.HexColor('#888888'),
                alignment=TA_CENTER
            )
            elements.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", footer_style))

            # Build PDF
            doc.build(elements)

            # Open the PDF
            pdf_gen = PDFGenerator()
            pdf_gen.open_pdf(str(filepath))

            QMessageBox.information(
                self, "Success",
                f"✅ Inventory Report PDF generated successfully!\n\nSaved to: {filepath}"
            )

        except Exception as e:
            QMessageBox.critical(
                self, "Error",
                f"❌ Failed to generate PDF:\n\n{str(e)}"
            )