"""
Billing/POS Page Module
Point of sale interface for creating invoices.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTableWidget, QTableWidgetItem,
                              QLineEdit, QComboBox, QMessageBox, QFrame,
                              QHeaderView, QDoubleSpinBox, QSpinBox, QRadioButton,
                              QButtonGroup, QCompleter)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QFont

from services.inventory_service import InventoryService
from services.billing_service import BillingService
from services.settings_service import SettingsService
from utils.pdf_generator import PDFGenerator


class BillingPage(QWidget):
    """Point of sale billing page."""

    def __init__(self, inventory_service: InventoryService,
                 billing_service: BillingService,
                 settings_service: SettingsService,
                 current_user: dict = None):
        """
        Initialize billing page.

        Args:
            inventory_service: InventoryService instance
            billing_service: BillingService instance
            settings_service: SettingsService instance
            current_user: Current logged-in user dictionary
        """
        super().__init__()
        self.inventory_service = inventory_service
        self.billing_service = billing_service
        self.settings_service = settings_service
        self.current_user = current_user or {'id': 0, 'username': 'guest', 'full_name': 'Guest', 'role': 'USER'}
        self.pdf_generator = PDFGenerator()

        self.cart_items = []
        self.init_ui()
        
        # Load initial products alphabetically
        self.load_initial_products()

    def load_initial_products(self) -> None:
        """Load products alphabetically on page load."""
        medicines = self.inventory_service.get_all_medicines_alphabetically()
        self.populate_search_results(medicines)

    def init_ui(self) -> None:
        """Initialize user interface."""
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Left side - Product search and cart
        left_layout = QVBoxLayout()
        left_layout.setSpacing(15)

        # Title
        title_label = QLabel("Point of Sale")
        title_label.setObjectName("titleLabel")
        left_layout.addWidget(title_label)

        # Product search
        search_label = QLabel("Search Product:")
        search_label.setStyleSheet("font-weight: 600;")
        left_layout.addWidget(search_label)

        search_layout = QHBoxLayout()
        self.product_search = QLineEdit()
        self.product_search.setPlaceholderText("Type product name, company, or batch number...")
        self.product_search.textChanged.connect(self.search_products)
        search_layout.addWidget(self.product_search)

        self.add_to_cart_button = QPushButton("Add to Cart")
        self.add_to_cart_button.setEnabled(False)
        self.add_to_cart_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_to_cart_button.setStyleSheet("""
            QPushButton {
                background-color: #00A99D;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px 20px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #008F85;
            }
            QPushButton:pressed {
                background-color: #007A72;
            }
            QPushButton:disabled {
                background-color: #BDC3C7;
                color: #7F8C8D;
            }
        """)
        self.add_to_cart_button.clicked.connect(self.add_selected_to_cart)
        search_layout.addWidget(self.add_to_cart_button)

        left_layout.addLayout(search_layout)

        # Search results
        self.search_results_table = QTableWidget()
        self.search_results_table.setColumnCount(6)
        self.search_results_table.setHorizontalHeaderLabels([
            "ID", "Name", "Type", "Company", "Stock", "Price"
        ])
        self.search_results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.search_results_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.search_results_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.search_results_table.setMaximumHeight(200)
        self.search_results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.search_results_table.horizontalHeader().setVisible(True)  # Ensure header is visible
        self.search_results_table.verticalHeader().setVisible(False)
        self.search_results_table.setShowGrid(False)  # Hide grid lines for cleaner look
        self.search_results_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # Remove focus rectangle completely
        # Hide scrollbars completely - table shows limited results anyway
        self.search_results_table.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.search_results_table.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        # Only enable "Add to Cart" button when row is selected
        self.search_results_table.itemSelectionChanged.connect(self.on_product_selected)
        # Double-click DISABLED - items can only be added via "Add to Cart" button to prevent accidental additions
        self.search_results_table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                background-color: white;
                outline: none;
            }
            QTableWidget::item {
                padding: 10px 8px;
                border-bottom: 1px solid #F0F0F0;
                outline: none;
            }
            QTableWidget::item:selected {
                background-color: #E8F8F5;
                color: #00A99D;
                outline: none;
            }
            QTableWidget::item:hover {
                background-color: #F8F8F8;
            }
            QTableWidget::item:focus {
                outline: none;
                border: none;
            }
            QHeaderView::section {
                background-color: #00A99D;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
            QTableCornerButton::section {
                background-color: #00A99D;
                border: none;
            }
            QScrollBar:vertical {
                border: none;
                background-color: #F0F0F0;
                width: 10px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #BDBDBD;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #9E9E9E;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: none;
            }
        """)
        left_layout.addWidget(self.search_results_table)

        # Cart section
        cart_label = QLabel("Shopping Cart:")
        cart_label.setStyleSheet("font-weight: 600; font-size: 16px; margin-top: 10px;")
        left_layout.addWidget(cart_label)

        # Cart table - simplified with integrated quantity controls
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(5)
        self.cart_table.setHorizontalHeaderLabels([
            "Product", "Type", "Price", "Quantity", "Total"
        ])
        self.cart_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.cart_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.cart_table.setColumnWidth(3, 160)  # Width for quantity selector
        self.cart_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.cart_table.verticalHeader().setVisible(False)
        self.cart_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.cart_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)  # Disable selection
        self.cart_table.setFocusPolicy(Qt.FocusPolicy.NoFocus)  # Remove focus rectangle
        self.cart_table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #E0E0E0;
                border-radius: 8px;
                background-color: white;
                gridline-color: #F0F0F0;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #F0F0F0;
            }
            QTableWidget::item:selected {
                background-color: white;
                color: #333333;
            }
            QTableWidget::item:hover {
                background-color: #F8F9FA;
            }
            QHeaderView::section {
                background-color: #00A99D;
                color: white;
                padding: 12px 10px;
                border: none;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        left_layout.addWidget(self.cart_table)

        main_layout.addLayout(left_layout, 7)

        # Right side - Invoice summary
        right_layout = QVBoxLayout()
        right_layout.setSpacing(15)

        # Summary card
        summary_frame = QFrame()
        summary_frame.setObjectName("card")
        summary_frame.setProperty("class", "card")
        summary_frame.setMinimumWidth(300)

        summary_layout = QVBoxLayout(summary_frame)
        summary_layout.setSpacing(15)

        # Title
        summary_title = QLabel("Invoice Summary")
        summary_title.setStyleSheet("font-size: 18px; font-weight: 700; color: #00A99D;")
        summary_layout.addWidget(summary_title)

        # Subtotal
        subtotal_row = QHBoxLayout()
        subtotal_label = QLabel("Subtotal:")
        subtotal_label.setStyleSheet("font-size: 14px; color: #333333;")
        self.subtotal_value = QLabel("Rs.0.00")
        self.subtotal_value.setStyleSheet("font-size: 14px; font-weight: 600; color: #333333;")
        subtotal_row.addWidget(subtotal_label)
        subtotal_row.addStretch()
        subtotal_row.addWidget(self.subtotal_value)
        summary_layout.addLayout(subtotal_row)

        # Discount section
        discount_label = QLabel("Discount:")
        discount_label.setStyleSheet("font-size: 14px; margin-top: 10px; color: #333333;")
        summary_layout.addWidget(discount_label)

        # Discount type buttons (styled as toggle buttons)
        discount_type_layout = QHBoxLayout()
        discount_type_layout.setSpacing(0)
        self.discount_group = QButtonGroup()

        self.percentage_radio = QRadioButton("  %  Percentage")
        self.percentage_radio.setChecked(True)
        self.percentage_radio.toggled.connect(self.on_discount_type_changed)
        self.percentage_radio.setStyleSheet("""
            QRadioButton {
                background-color: #00A99D;
                color: white;
                padding: 10px 15px;
                border-top-left-radius: 8px;
                border-bottom-left-radius: 8px;
                font-weight: bold;
            }
            QRadioButton:!checked {
                background-color: #F0F0F0;
                color: #666666;
            }
            QRadioButton::indicator {
                width: 0px;
                height: 0px;
            }
        """)
        self.discount_group.addButton(self.percentage_radio)
        discount_type_layout.addWidget(self.percentage_radio)

        self.fixed_radio = QRadioButton("  Rs.  Fixed")
        self.fixed_radio.toggled.connect(self.on_discount_type_changed)
        self.fixed_radio.setStyleSheet("""
            QRadioButton {
                background-color: #F0F0F0;
                color: #666666;
                padding: 10px 15px;
                border-top-right-radius: 8px;
                border-bottom-right-radius: 8px;
                font-weight: bold;
            }
            QRadioButton:checked {
                background-color: #00A99D;
                color: white;
            }
            QRadioButton::indicator {
                width: 0px;
                height: 0px;
            }
        """)
        self.discount_group.addButton(self.fixed_radio)
        discount_type_layout.addWidget(self.fixed_radio)

        discount_type_layout.addStretch()
        summary_layout.addLayout(discount_type_layout)

        # Discount value - Simple text input
        discount_input_layout = QHBoxLayout()
        
        self.discount_input = QLineEdit()
        self.discount_input.setText("0")
        self.discount_input.setPlaceholderText("Enter discount...")
        self.discount_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.discount_input.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.discount_input.setFixedHeight(45)
        self.discount_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                color: #2C3E50;
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 8px 15px;
                selection-background-color: #00A99D;
                selection-color: white;
            }
            QLineEdit:focus {
                border-color: #00A99D;
                background-color: #FAFFFE;
            }
        """)
        self.discount_input.textChanged.connect(self.on_discount_text_changed)
        discount_input_layout.addWidget(self.discount_input)
        
        # Discount type indicator label
        self.discount_type_label = QLabel("%")
        self.discount_type_label.setFixedWidth(40)
        self.discount_type_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.discount_type_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.discount_type_label.setStyleSheet("""
            QLabel {
                background-color: #00A99D;
                color: white;
                border-radius: 8px;
                padding: 8px;
            }
        """)
        discount_input_layout.addWidget(self.discount_type_label)
        
        summary_layout.addLayout(discount_input_layout)

        # Discount amount
        discount_amount_row = QHBoxLayout()
        discount_amount_label = QLabel("Discount Amount:")
        discount_amount_label.setStyleSheet("font-size: 13px; color: #666666;")
        self.discount_amount_value = QLabel("Rs.0.00")
        self.discount_amount_value.setStyleSheet("font-size: 13px; color: #E74C3C; font-weight: 600;")
        discount_amount_row.addWidget(discount_amount_label)
        discount_amount_row.addStretch()
        discount_amount_row.addWidget(self.discount_amount_value)
        summary_layout.addLayout(discount_amount_row)

        # Separator line
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #E0E0E0;")
        separator.setFixedHeight(2)
        summary_layout.addWidget(separator)

        # Grand total
        grand_total_row = QHBoxLayout()
        grand_total_label = QLabel("Grand Total:")
        grand_total_label.setStyleSheet("font-size: 18px; font-weight: 700; color: #333333;")
        self.grand_total_value = QLabel("Rs.0.00")
        self.grand_total_value.setStyleSheet("font-size: 22px; font-weight: 700; color: #00A99D;")
        grand_total_row.addWidget(grand_total_label)
        grand_total_row.addStretch()
        grand_total_row.addWidget(self.grand_total_value)
        summary_layout.addLayout(grand_total_row)

        summary_layout.addStretch()

        # Action buttons with better styling
        self.checkout_button = QPushButton("✓  Complete Sale")
        self.checkout_button.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.checkout_button.setFixedHeight(50)
        self.checkout_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.checkout_button.setEnabled(False)
        self.checkout_button.setStyleSheet("""
            QPushButton {
                background-color: #27AE60;
                color: white;
                border: none;
                border-radius: 10px;
                padding: 12px 20px;
            }
            QPushButton:hover {
                background-color: #219A52;
            }
            QPushButton:pressed {
                background-color: #1E8449;
            }
            QPushButton:disabled {
                background-color: #BDC3C7;
                color: #7F8C8D;
            }
        """)
        self.checkout_button.clicked.connect(self.complete_sale)
        summary_layout.addWidget(self.checkout_button)

        clear_button = QPushButton("🗑  Clear Cart")
        clear_button.setFont(QFont("Segoe UI", 11))
        clear_button.setFixedHeight(45)
        clear_button.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_button.setStyleSheet("""
            QPushButton {
                background-color: #FADBD8;
                color: #E74C3C;
                border: 2px solid #F1948A;
                border-radius: 10px;
                padding: 10px 20px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #E74C3C;
                color: white;
                border-color: #E74C3C;
            }
            QPushButton:pressed {
                background-color: #C0392B;
            }
        """)
        clear_button.clicked.connect(self.clear_cart)
        summary_layout.addWidget(clear_button)

        right_layout.addWidget(summary_frame)
        right_layout.addStretch()

        main_layout.addLayout(right_layout, 3)

        self.setLayout(main_layout)

    def search_products(self) -> None:
        """Search products based on input."""
        search_term = self.product_search.text().strip()

        if len(search_term) < 2:
            # Show all products alphabetically when search is empty or too short
            self.load_initial_products()
            return

        medicines = self.inventory_service.search_medicines(search_term)
        self.populate_search_results(medicines)

    def populate_search_results(self, medicines: list) -> None:
        """
        Populate search results table.

        Args:
            medicines: List of medicine dictionaries
        """
        self.search_results_table.setRowCount(0)

        for medicine in medicines[:10]:  # Limit to 10 results
            if medicine['quantity'] <= 0:
                continue  # Skip out of stock

            row = self.search_results_table.rowCount()
            self.search_results_table.insertRow(row)

            # ID - center aligned
            id_item = QTableWidgetItem(str(medicine['id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.search_results_table.setItem(row, 0, id_item)

            # Name - left aligned
            name_item = QTableWidgetItem(medicine['name'])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            self.search_results_table.setItem(row, 1, name_item)

            # Type - center aligned
            type_item = QTableWidgetItem(medicine['medicine_type'])
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.search_results_table.setItem(row, 2, type_item)

            # Company - left aligned
            company_item = QTableWidgetItem(medicine['company_name'])
            company_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            self.search_results_table.setItem(row, 3, company_item)

            # Stock - center aligned
            stock_item = QTableWidgetItem(str(medicine['quantity']))
            stock_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.search_results_table.setItem(row, 4, stock_item)

            # Price - right aligned
            price_item = QTableWidgetItem(f"Rs.{medicine['sale_price']:,.2f}")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.search_results_table.setItem(row, 5, price_item)

    def on_product_selected(self) -> None:
        """Handle product selection."""
        self.add_to_cart_button.setEnabled(True)

    def add_selected_to_cart(self) -> None:
        """Add selected product to cart."""
        selected_rows = self.search_results_table.selectedIndexes()
        if not selected_rows:
            return

        row = selected_rows[0].row()
        medicine_id = int(self.search_results_table.item(row, 0).text())

        medicine = self.inventory_service.get_medicine_by_id(medicine_id)
        if not medicine:
            return

        # Check if already in cart
        for item in self.cart_items:
            if item['medicine_id'] == medicine_id:
                # Increase quantity
                if item['quantity'] < medicine['quantity']:
                    item['quantity'] += 1
                    item['total'] = item['quantity'] * item['price']
                    self.update_cart_table()
                    self.update_totals()
                else:
                    QMessageBox.warning(self, "Stock Limit", "Not enough stock available")
                return

        # Add new item
        cart_item = {
            'medicine_id': medicine['id'],
            'medicine_name': medicine['name'],
            'medicine_type': medicine['medicine_type'],
            'price': medicine['sale_price'],
            'quantity': 1,
            'total': medicine['sale_price'],
            'max_stock': medicine['quantity']
        }
        self.cart_items.append(cart_item)
        self.update_cart_table()
        self.update_totals()

        # Clear selection
        self.search_results_table.clearSelection()
        self.add_to_cart_button.setEnabled(False)

    def update_cart_table(self) -> None:
        """Update cart table display with integrated quantity controls."""
        self.cart_table.setRowCount(0)
        self.cart_table.verticalHeader().setDefaultSectionSize(55)

        for idx, item in enumerate(self.cart_items):
            row = self.cart_table.rowCount()
            self.cart_table.insertRow(row)

            # Product name
            name_item = QTableWidgetItem(item['medicine_name'])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            self.cart_table.setItem(row, 0, name_item)

            # Type
            type_item = QTableWidgetItem(item['medicine_type'])
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 1, type_item)

            # Price
            price_item = QTableWidgetItem(f"Rs.{item['price']:,.2f}")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.cart_table.setItem(row, 2, price_item)

            # Quantity - Simple editable text input (type quantity directly)
            qty_input = QLineEdit()
            qty_input.setText(str(item['quantity']))
            qty_input.setFixedSize(100, 40)
            qty_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
            qty_input.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
            qty_input.setProperty("row_index", row)
            qty_input.setProperty("max_stock", item['max_stock'])
            qty_input.setStyleSheet("""
                QLineEdit {
                    background-color: white;
                    color: #2C3E50;
                    border: 2px solid #00A99D;
                    border-radius: 8px;
                    padding: 5px 10px;
                    selection-background-color: #00A99D;
                    selection-color: white;
                }
                QLineEdit:focus {
                    border-color: #008F85;
                    background-color: #FAFFFE;
                }   
            """)
            # Update price instantly when text changes (not just on editingFinished)
            qty_input.textChanged.connect(lambda text, inp=qty_input, r=row: self.on_quantity_changed_instant(text, inp, r))
            self.cart_table.setCellWidget(row, 3, qty_input)

            # Total
            total_item = QTableWidgetItem(f"Rs.{item['total']:,.2f}")
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            total_item.setFont(self.cart_table.font())
            self.cart_table.setItem(row, 4, total_item)

        self.checkout_button.setEnabled(len(self.cart_items) > 0)

    def on_quantity_changed_instant(self, text: str, input_field: QLineEdit, row: int) -> None:
        """
        Handle quantity change instantly as user types.

        Args:
            text: The current text in the input field
            input_field: The QLineEdit widget
            row: Table row index
        """
        if row >= len(self.cart_items):
            return
            
        item = self.cart_items[row]
        text = text.strip()
        
        # If empty, don't update yet (user is still typing)
        if not text:
            return
        
        # Validate input - only process if it's a valid number
        try:
            new_qty = int(text)
        except ValueError:
            # Invalid input, don't update
            return
        
        # If quantity is 0 or negative, don't update yet (will handle on focus lost)
        if new_qty <= 0:
            return
        
        max_stock = item['max_stock']
        
        # Cap at max stock
        if new_qty > max_stock:
            new_qty = max_stock
            # Don't change the input text while typing, just cap the calculation
        
        # Update the item and totals instantly
        item['quantity'] = new_qty
        item['total'] = item['quantity'] * item['price']
        
        # Update total cell instantly
        total_item = QTableWidgetItem(f"Rs.{item['total']:,.2f}")
        total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.cart_table.setItem(row, 4, total_item)
        
        # Update invoice totals instantly
        self.update_totals()

    def on_quantity_edited(self, input_field: QLineEdit, row: int) -> None:
        """
        Handle quantity edit when user finishes typing (for validation).

        Args:
            input_field: The QLineEdit widget
            row: Table row index
        """
        if row >= len(self.cart_items):
            return
            
        item = self.cart_items[row]
        text = input_field.text().strip()
        max_stock = item['max_stock']
        
        # Validate input
        try:
            new_qty = int(text)
        except ValueError:
            # Invalid input, reset to current quantity
            input_field.setText(str(item['quantity']))
            QMessageBox.warning(self, "Invalid Input", "Please enter a valid number")
            return
        
        # If quantity is 0 or negative, remove the item
        if new_qty <= 0:
            self.cart_items.pop(row)
            self.update_cart_table()
            self.update_totals()
            return
        
        # Validate max quantity
        if new_qty > max_stock:
            new_qty = max_stock
            input_field.setText(str(max_stock))
            QMessageBox.warning(self, "Stock Limit", 
                f"Maximum available stock is {max_stock}")
        
        # Update if changed
        if item['quantity'] != new_qty:
            item['quantity'] = new_qty
            item['total'] = item['quantity'] * item['price']
            # Update total cell
            total_item = QTableWidgetItem(f"Rs.{item['total']:,.2f}")
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.cart_table.setItem(row, 4, total_item)
            self.update_totals()

    def update_quantity_direct(self, row: int, new_qty: int) -> None:
        """
        Update quantity when user changes the spinbox value.

        Args:
            row: Table row index
            new_qty: New quantity value
        """
        if row < len(self.cart_items):
            item = self.cart_items[row]
            
            # If quantity is 0, remove the item
            if new_qty == 0:
                self.cart_items.pop(row)
                self.update_cart_table()
                self.update_totals()
                return
            
            # Validate max quantity
            if new_qty > item['max_stock']:
                new_qty = item['max_stock']
                QMessageBox.warning(self, "Stock Limit", 
                    f"Maximum available stock is {item['max_stock']}")
            
            # Only update if changed
            if item['quantity'] != new_qty:
                item['quantity'] = new_qty
                item['total'] = item['quantity'] * item['price']
                # Update total cell without rebuilding entire table
                total_item = QTableWidgetItem(f"Rs.{item['total']:,.2f}")
                total_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
                self.cart_table.setItem(row, 4, total_item)
                self.update_totals()

    def decrease_or_remove(self, row: int) -> None:
        """
        Decrease item quantity or remove if quantity is 1.

        Args:
            row: Table row index
        """
        if row < len(self.cart_items):
            item = self.cart_items[row]
            if item['quantity'] > 1:
                item['quantity'] -= 1
                item['total'] = item['quantity'] * item['price']
                self.update_cart_table()
                self.update_totals()
            else:
                # Remove item if quantity would become 0
                self.cart_items.pop(row)
                self.update_cart_table()
                self.update_totals()

    def increase_quantity(self, row: int) -> None:
        """
        Increase item quantity.

        Args:
            row: Table row index
        """
        if row < len(self.cart_items):
            item = self.cart_items[row]
            if item['quantity'] < item['max_stock']:
                item['quantity'] += 1
                item['total'] = item['quantity'] * item['price']
                self.update_cart_table()
                self.update_totals()
            else:
                QMessageBox.warning(self, "Stock Limit", "Not enough stock available")

    def decrease_quantity(self, row: int) -> None:
        """
        Decrease item quantity.

        Args:
            row: Table row index
        """
        if row < len(self.cart_items):
            item = self.cart_items[row]
            if item['quantity'] > 1:
                item['quantity'] -= 1
                item['total'] = item['quantity'] * item['price']
                self.update_cart_table()
                self.update_totals()

    def remove_from_cart(self, row: int) -> None:
        """
        Remove item from cart.

        Args:
            row: Table row index
        """
        if row < len(self.cart_items):
            self.cart_items.pop(row)
            self.update_cart_table()
            self.update_totals()

    def on_discount_type_changed(self) -> None:
        """Handle discount type toggle change."""
        if self.percentage_radio.isChecked():
            self.discount_type_label.setText("%")
        else:
            self.discount_type_label.setText("Rs.")
        self.update_totals()

    def on_discount_text_changed(self) -> None:
        """Handle discount text change - update totals in real-time."""
        # Update totals immediately when discount value changes
        self.update_totals()

    def get_discount_value(self) -> float:
        """Get the discount value from the input field."""
        text = self.discount_input.text().strip()
        if not text:
            return 0.0
        try:
            value = float(text)
            # For percentage, cap at 100
            if self.percentage_radio.isChecked() and value > 100:
                value = 100
                self.discount_input.setText("100")
            return max(0, value)
        except ValueError:
            return 0.0

    def update_totals(self) -> None:
        """Update invoice totals."""
        discount_type = 'percentage' if self.percentage_radio.isChecked() else 'fixed'
        discount_value = self.get_discount_value()

        totals = self.billing_service.calculate_totals(self.cart_items, discount_type, discount_value)

        self.subtotal_value.setText(f"Rs.{totals['subtotal']:,.2f}")
        self.discount_amount_value.setText(f"Rs.{totals['discount_amount']:,.2f}")
        self.grand_total_value.setText(f"Rs.{totals['grand_total']:,.2f}")

    def complete_sale(self) -> None:
        """Complete sale and generate invoice."""
        if not self.cart_items:
            return

        # Validate stock availability
        for item in self.cart_items:
            if not self.inventory_service.check_stock_availability(item['medicine_id'], item['quantity']):
                QMessageBox.warning(
                    self, "Insufficient Stock",
                    f"Not enough stock for {item['medicine_name']}"
                )
                return

        # Create invoice
        discount_type = 'percentage' if self.percentage_radio.isChecked() else 'fixed'
        discount_value = self.get_discount_value()

        success, invoice_id, message = self.billing_service.create_invoice(
            self.cart_items, discount_type, discount_value, self.current_user.get('id')
        )

        if success:
            # Generate PDF
            invoice_data = self.billing_service.get_invoice_by_id(invoice_id)
            invoice_items = self.billing_service.get_invoice_items(invoice_id)
            pharmacy_info = self.settings_service.get_settings()
            
            # Add salesperson info to invoice data
            salesperson_name = self.current_user.get('full_name', 'Unknown')

            pdf_path = self.pdf_generator.generate_invoice(invoice_data, invoice_items, pharmacy_info, salesperson_name)
            
            # Ask user what to do with the invoice
            reply = QMessageBox.question(
                self, "Invoice Generated",
                f"{message}\n\nWould you like to print the invoice?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                # Print the invoice
                if not self.pdf_generator.print_with_dialog(pdf_path):
                    QMessageBox.warning(self, "Print Error", "Could not open print dialog. Opening PDF instead.")
                    self.pdf_generator.open_pdf(pdf_path)
            else:
                # Just open the PDF
                self.pdf_generator.open_pdf(pdf_path)

            # Clear cart
            self.clear_cart()
        else:
            QMessageBox.critical(self, "Error", message)

    def clear_cart(self) -> None:
        """Clear shopping cart and reload product list."""
        self.cart_items.clear()
        self.update_cart_table()
        self.update_totals()
        self.product_search.clear()
        # Reload products with updated stock instead of clearing the list
        self.load_initial_products()

    def refresh_data(self) -> None:
        """Refresh product data - reload products from database."""
        # Reload products alphabetically
        self.load_initial_products()
        # Clear any selection
        self.search_results_table.clearSelection()
        self.add_to_cart_button.setEnabled(False)