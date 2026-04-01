"""
Inventory Page Module
Medicine inventory management with CRUD operations.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTableWidget, QTableWidgetItem,
                              QLineEdit, QComboBox, QMessageBox, QDialog,
                              QFormLayout, QDoubleSpinBox, QSpinBox, QDateEdit,
                              QHeaderView, QFrame)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QColor
from datetime import datetime, timedelta

from services.inventory_service import InventoryService


class InventoryPage(QWidget):
    """Inventory management page."""

    MEDICINE_TYPES = ["Tablet", "Capsule", "Syrup", "Injection", "Vaccine",
                      "Cream", "Drops", "Inhaler", "Surgical", "Other"]

    def __init__(self, inventory_service: InventoryService):
        """
        Initialize inventory page.

        Args:
            inventory_service: InventoryService instance
        """
        super().__init__()
        self.inventory_service = inventory_service
        self.init_ui()
        self.load_medicines()

    def init_ui(self) -> None:
        """Initialize user interface."""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header
        header_layout = QHBoxLayout()

        title_label = QLabel("Inventory Management")
        title_label.setObjectName("titleLabel")
        header_layout.addWidget(title_label)

        header_layout.addStretch()

        add_button = QPushButton("+ Add Medicine")
        add_button.setObjectName("successButton")
        add_button.clicked.connect(self.add_medicine)
        header_layout.addWidget(add_button)

        layout.addLayout(header_layout)

        # Search and filters
        filter_layout = QHBoxLayout()
        filter_layout.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by name, company, batch, or type...")
        self.search_input.textChanged.connect(self.search_medicines)
        filter_layout.addWidget(self.search_input, 2)

        self.company_filter = QComboBox()
        self.company_filter.addItem("All Companies")
        self.company_filter.currentTextChanged.connect(self.search_medicines)
        filter_layout.addWidget(self.company_filter, 1)

        self.type_filter = QComboBox()
        self.type_filter.addItem("All Types")
        self.type_filter.addItems(self.MEDICINE_TYPES)
        self.type_filter.currentTextChanged.connect(self.search_medicines)
        filter_layout.addWidget(self.type_filter, 1)

        refresh_button = QPushButton("Refresh")
        refresh_button.clicked.connect(self.load_medicines)
        filter_layout.addWidget(refresh_button)

        layout.addLayout(filter_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        # Use shorter header names to prevent truncation
        self.table.setHorizontalHeaderLabels([
            "ID", "Name", "Company", "Type", "Batch", "Buy Price",
            "Sell Price", "Qty", "Buy Date", "Expiry", "Actions"
        ])

        # Table styling - Use ResizeToContents for most columns to prevent truncation
        header = self.table.horizontalHeader()
        
        # Set minimum section size to prevent truncation
        header.setMinimumSectionSize(50)
        
        # Center align all header labels
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # ID - Fixed small width
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 40)
        
        # Name - Stretch to fill available space
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        
        # Company - Stretch
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        
        # Type - Fixed width (increased for better visibility)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(3, 75)
        
        # Batch - Fixed width (increased to show full batch numbers)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(4, 85)
        
        # Buy Price - Fixed width
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(5, 90)
        
        # Sell Price - Fixed width
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(6, 90)
        
        # Quantity - Fixed small width (increased slightly)
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(7, 45)
        
        # Buy Date - Fixed width
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(8, 90)
        
        # Expiry - Fixed width
        header.setSectionResizeMode(9, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(9, 90)
        
        # Actions - Fixed width for buttons
        header.setSectionResizeMode(10, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(10, 155)
        
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        # Ensure action buttons are fully visible (icons can increase height)
        self.table.verticalHeader().setDefaultSectionSize(46)

        layout.addWidget(self.table)

        self.setLayout(layout)

    def load_medicines(self) -> None:
        """Load all medicines into table."""
        medicines = self.inventory_service.get_all_medicines()
        self.populate_table(medicines)

        # Update filters
        companies = self.inventory_service.get_companies()
        current_company = self.company_filter.currentText()
        self.company_filter.clear()
        self.company_filter.addItem("All Companies")
        self.company_filter.addItems(companies)
        if current_company in companies:
            self.company_filter.setCurrentText(current_company)

    def populate_table(self, medicines: list) -> None:
        """
        Populate table with medicine data.

        Args:
            medicines: List of medicine dictionaries
        """
        self.table.setRowCount(0)

        for medicine in medicines:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # ID - center aligned
            id_item = QTableWidgetItem(str(medicine['id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, id_item)

            # Name - center aligned (matching header)
            name_item = QTableWidgetItem(medicine['name'])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 1, name_item)

            # Company - center aligned (matching header)
            company_item = QTableWidgetItem(medicine['company_name'])
            company_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 2, company_item)

            # Type - center aligned
            type_item = QTableWidgetItem(medicine['medicine_type'])
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 3, type_item)

            # Batch - center aligned
            batch_item = QTableWidgetItem(medicine['batch_number'])
            batch_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 4, batch_item)


            # Purchase Price - simple text, right aligned
            purchase_price_item = QTableWidgetItem(f"Rs.{medicine['purchase_price']:,.2f}")
            purchase_price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 5, purchase_price_item)

            # Sale Price - simple text, right aligned
            sale_price_item = QTableWidgetItem(f"Rs.{medicine['sale_price']:,.2f}")
            sale_price_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 6, sale_price_item)

            # Quantity - center aligned
            qty_item = QTableWidgetItem(str(medicine['quantity']))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 7, qty_item)

            # Purchase Date - center aligned
            purchase_date_item = QTableWidgetItem(medicine['purchase_date'])
            purchase_date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 8, purchase_date_item)

            # Expiry Date - center aligned
            expiry_date_item = QTableWidgetItem(medicine['expiry_date'])
            expiry_date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 9, expiry_date_item)

            # Highlight expiry status
            expiry_date = datetime.strptime(medicine['expiry_date'], '%Y-%m-%d')
            today = datetime.now()
            days_to_expiry = (expiry_date - today).days

            def _set_row_colors(bg: str, fg: str) -> None:
                """Safely colorize row cells."""
                bg_color = QColor(bg)
                fg_color = QColor(fg)

                for col in range(10):
                    item = self.table.item(row, col)
                    if item is not None:
                        item.setBackground(bg_color)
                        item.setForeground(fg_color)

            if days_to_expiry < 0:
                # Expired - red
                _set_row_colors("#f38ba8", "#1e1e2e")
            elif days_to_expiry <= 30:
                # Expiring soon - yellow
                _set_row_colors("#f9e2af", "#1e1e2e")

            # Action buttons - Modern pill-shaped style
            actions_widget = QWidget()
            actions_widget.setStyleSheet("background-color: transparent;")
            actions_layout = QHBoxLayout(actions_widget)
            # Reduce extra padding and align buttons to the top of the cell
            actions_layout.setContentsMargins(2, 2, 2, 2)
            actions_layout.setSpacing(5)
            actions_layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

            # Edit button - Blue (matching user management)
            edit_btn = QPushButton("✏️ Edit")
            edit_btn.setToolTip(f"Edit {medicine['name']}")
            edit_btn.setFixedSize(70, 28)
            edit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            edit_btn.setStyleSheet(
                "QPushButton { background-color: #3498DB; border: none; border-radius: 14px; "
                "font-size: 10px; font-weight: bold; color: white; padding: 4px 8px; } "
                "QPushButton:hover { background-color: #2980B9; }"
            )
            edit_btn.clicked.connect(lambda checked, m=medicine: self.edit_medicine(m))
            actions_layout.addWidget(edit_btn)

            # Delete button - Red (matching user management)
            delete_btn = QPushButton("🗑️ Delete")
            delete_btn.setToolTip(f"Delete {medicine['name']}")
            delete_btn.setFixedSize(76, 28)
            delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            delete_btn.setStyleSheet(
                "QPushButton { background-color: #E74C3C; border: none; border-radius: 14px; "
                "font-size: 10px; font-weight: bold; color: white; padding: 4px 8px; } "
                "QPushButton:hover { background-color: #C0392B; }"
            )
            delete_btn.clicked.connect(lambda checked, m_id=medicine['id']: self.delete_medicine(m_id))
            actions_layout.addWidget(delete_btn)

            self.table.setCellWidget(row, 10, actions_widget)

    def search_medicines(self) -> None:
        """Search medicines with filters."""
        search_term = self.search_input.text()
        company = self.company_filter.currentText()
        medicine_type = self.type_filter.currentText()

        company = "" if company == "All Companies" else company
        medicine_type = "" if medicine_type == "All Types" else medicine_type

        medicines = self.inventory_service.search_medicines(search_term, company, medicine_type)
        self.populate_table(medicines)

    def add_medicine(self) -> None:
        """Show add medicine dialog."""
        dialog = MedicineDialog(self, self.inventory_service)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_medicines()

    def edit_medicine(self, medicine: dict) -> None:
        """
        Show edit medicine dialog.

        Args:
            medicine: Medicine data dictionary
        """
        dialog = MedicineDialog(self, self.inventory_service, medicine)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_medicines()

    def delete_medicine(self, medicine_id: int) -> None:
        """
        Delete medicine with confirmation.

        Args:
            medicine_id: Medicine ID to delete
        """
        reply = QMessageBox.question(
            self, "Confirm Deletion",
            "Are you sure you want to delete this medicine from inventory?\n\n"
            "This action cannot be undone.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            if self.inventory_service.delete_medicine(medicine_id):
                QMessageBox.information(self, "Success", "Medicine deleted successfully")
                self.load_medicines()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete medicine")

    def refresh_data(self) -> None:
        """Refresh inventory data - called when switching to this page."""
        self.load_medicines()


class MedicineDialog(QDialog):
    """Dialog for adding/editing medicine."""

    def __init__(self, parent: QWidget, inventory_service: InventoryService,
                 medicine: dict = None):
        """
        Initialize medicine dialog.

        Args:
            parent: Parent widget
            inventory_service: InventoryService instance
            medicine: Medicine data for editing (None for new)
        """
        super().__init__(parent)
        self.inventory_service = inventory_service
        self.medicine = medicine
        self.is_edit = medicine is not None
        self.init_ui()

    def init_ui(self) -> None:
        """Initialize user interface."""
        self.setWindowTitle("Edit Medicine" if self.is_edit else "Add Medicine")
        self.setModal(True)
        self.setMinimumWidth(500)

        layout = QVBoxLayout()
        layout.setSpacing(15)

        # Form
        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        # Input field style
        input_style = """
            QLineEdit {
                padding: 8px 12px;
                border: 2px solid #E0E0E0;
                border-radius: 6px;
                font-size: 13px;
            }
            QLineEdit:focus {
                border-color: #00A99D;
            }
        """

        # Name
        self.name_input = QLineEdit()
        self.name_input.setStyleSheet(input_style)
        self.name_input.setPlaceholderText("Enter medicine name")
        form_layout.addRow("Name:", self.name_input)

        # Company
        self.company_input = QLineEdit()
        self.company_input.setStyleSheet(input_style)
        self.company_input.setPlaceholderText("Enter company name")
        form_layout.addRow("Company:", self.company_input)

        # Type
        self.type_combo = QComboBox()
        self.type_combo.addItems(InventoryPage.MEDICINE_TYPES)
        form_layout.addRow("Type:", self.type_combo)

        # Batch number
        self.batch_input = QLineEdit()
        self.batch_input.setStyleSheet(input_style)
        self.batch_input.setPlaceholderText("Enter batch number")
        form_layout.addRow("Batch Number:", self.batch_input)

        # Purchase price - Simple text input
        self.purchase_price_input = QLineEdit()
        self.purchase_price_input.setStyleSheet(input_style)
        self.purchase_price_input.setPlaceholderText("Enter purchase price (e.g., 100.00)")
        self.purchase_price_input.setText("0.00")
        form_layout.addRow("Purchase Price:", self.purchase_price_input)

        # Sale price - Simple text input
        self.sale_price_input = QLineEdit()
        self.sale_price_input.setStyleSheet(input_style)
        self.sale_price_input.setPlaceholderText("Enter sale price (e.g., 150.00)")
        self.sale_price_input.setText("0.00")
        form_layout.addRow("Sale Price:", self.sale_price_input)

        # Quantity - Simple text input
        self.quantity_input = QLineEdit()
        self.quantity_input.setStyleSheet(input_style)
        self.quantity_input.setPlaceholderText("Enter quantity")
        self.quantity_input.setText("0")
        form_layout.addRow("Quantity:", self.quantity_input)

        # Purchase date
        self.purchase_date_input = QDateEdit()
        self.purchase_date_input.setCalendarPopup(True)
        self.purchase_date_input.setDate(QDate.currentDate())
        form_layout.addRow("Purchase Date:", self.purchase_date_input)

        # Expiry date
        self.expiry_date_input = QDateEdit()
        self.expiry_date_input.setCalendarPopup(True)
        self.expiry_date_input.setDate(QDate.currentDate().addYears(1))
        form_layout.addRow("Expiry Date:", self.expiry_date_input)

        layout.addLayout(form_layout)

        # Buttons
        button_layout = QHBoxLayout()
        button_layout.addStretch()

        save_button = QPushButton("Update" if self.is_edit else "Save")
        save_button.setObjectName("successButton")
        save_button.clicked.connect(self.save_medicine)
        button_layout.addWidget(save_button)

        cancel_button = QPushButton("Cancel")
        cancel_button.setObjectName("secondaryButton")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)

        layout.addLayout(button_layout)

        self.setLayout(layout)

        # Populate if editing
        if self.is_edit:
            self.populate_fields()

    def populate_fields(self) -> None:
        """Populate fields with medicine data."""
        self.name_input.setText(self.medicine['name'])
        self.company_input.setText(self.medicine['company_name'])
        self.type_combo.setCurrentText(self.medicine['medicine_type'])
        self.batch_input.setText(self.medicine['batch_number'])
        self.purchase_price_input.setText(f"{self.medicine['purchase_price']:.2f}")
        self.sale_price_input.setText(f"{self.medicine['sale_price']:.2f}")
        self.quantity_input.setText(str(self.medicine['quantity']))

        purchase_date = QDate.fromString(self.medicine['purchase_date'], "yyyy-MM-dd")
        self.purchase_date_input.setDate(purchase_date)

        expiry_date = QDate.fromString(self.medicine['expiry_date'], "yyyy-MM-dd")
        self.expiry_date_input.setDate(expiry_date)

    def save_medicine(self) -> None:
        """Save medicine data."""
        # Validate
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Validation Error", "Please enter medicine name")
            return

        if not self.company_input.text().strip():
            QMessageBox.warning(self, "Validation Error", "Please enter company name")
            return

        if not self.batch_input.text().strip():
            QMessageBox.warning(self, "Validation Error", "Please enter batch number")
            return

        # Validate and parse purchase price
        try:
            purchase_price = float(self.purchase_price_input.text().strip())
            if purchase_price < 0:
                raise ValueError("Price cannot be negative")
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid purchase price (e.g., 100.00)")
            return

        # Validate and parse sale price
        try:
            sale_price = float(self.sale_price_input.text().strip())
            if sale_price < 0:
                raise ValueError("Price cannot be negative")
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid sale price (e.g., 150.00)")
            return

        # Validate and parse quantity
        try:
            quantity = int(self.quantity_input.text().strip())
            if quantity < 0:
                raise ValueError("Quantity cannot be negative")
        except ValueError:
            QMessageBox.warning(self, "Validation Error", "Please enter a valid quantity (whole number)")
            return

        # Prepare data
        medicine_data = {
            'name': self.name_input.text().strip(),
            'company_name': self.company_input.text().strip(),
            'medicine_type': self.type_combo.currentText(),
            'batch_number': self.batch_input.text().strip(),
            'purchase_price': purchase_price,
            'sale_price': sale_price,
            'quantity': quantity,
            'purchase_date': self.purchase_date_input.date().toString("yyyy-MM-dd"),
            'expiry_date': self.expiry_date_input.date().toString("yyyy-MM-dd")
        }

        # Save
        try:
            if self.is_edit:
                success = self.inventory_service.update_medicine(self.medicine['id'], medicine_data)
                message = "Medicine updated successfully"
            else:
                success = self.inventory_service.add_medicine(medicine_data)
                message = "Medicine added successfully"

            if success:
                QMessageBox.information(self, "Success", message)
                self.accept()
            else:
                QMessageBox.critical(self, "Error", "Failed to save medicine")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save medicine: {str(e)}")