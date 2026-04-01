"""
Returns Page Module
Invoice-based medicine returns with 10-day return policy.
SUPERUSER and ADMIN can bypass the policy for returns beyond 10 days.
USER role cannot bypass - they must contact an admin.
User-friendly design with clear visual hierarchy and intuitive interactions.
"""

from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QTableWidget, QTableWidgetItem,
                              QLineEdit, QMessageBox, QDialog, QFormLayout,
                              QSpinBox, QTextEdit, QHeaderView, QCheckBox, QFrame,
                              QScrollArea, QComboBox, QGroupBox, QSizePolicy,
                              QGraphicsDropShadowEffect, QSlider)
from PyQt6.QtCore import Qt, QDate, QSize
from PyQt6.QtGui import QColor, QFont, QIcon
from datetime import datetime

from services.returns_service import ReturnsService
from services.inventory_service import InventoryService


class ReturnsPage(QWidget):
    """Returns management page with invoice-based returns."""

    def __init__(self, returns_service: ReturnsService, inventory_service: InventoryService, user_role: str = "User"):
        super().__init__()
        self.returns_service = returns_service
        self.inventory_service = inventory_service
        self.user_role = user_role
        self.init_ui()
        self.load_returns()

    def init_ui(self) -> None:
        """Initialize user interface."""
        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Header Section
        header_widget = QWidget()
        header_widget.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #16A085, stop:1 #1ABC9C);
                border-radius: 12px;
            }
        """)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 15, 20, 15)

        # Title and subtitle
        title_section = QVBoxLayout()
        title_label = QLabel("📦 Medicine Returns")
        title_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: white; background: transparent;")
        title_section.addWidget(title_label)

        subtitle_label = QLabel("Process returns and manage refunds easily")
        subtitle_label.setFont(QFont("Segoe UI", 10))
        subtitle_label.setStyleSheet("color: rgba(255,255,255,0.85); background: transparent;")
        title_section.addWidget(subtitle_label)

        header_layout.addLayout(title_section)
        header_layout.addStretch()

        # Policy badge
        policy_widget = QWidget()
        policy_widget.setStyleSheet("""
            QWidget {
                background-color: rgba(255,255,255,0.2);
                border-radius: 8px;
            }
        """)
        policy_layout = QVBoxLayout(policy_widget)
        policy_layout.setContentsMargins(15, 10, 15, 10)
        policy_layout.setSpacing(2)

        policy_title = QLabel("Return Policy")
        policy_title.setFont(QFont("Segoe UI", 9))
        policy_title.setStyleSheet("color: rgba(255,255,255,0.8); background: transparent;")
        policy_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        policy_layout.addWidget(policy_title)

        policy_days = QLabel(f"{self.returns_service.RETURN_POLICY_DAYS} Days")
        policy_days.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        policy_days.setStyleSheet("color: white; background: transparent;")
        policy_days.setAlignment(Qt.AlignmentFlag.AlignCenter)
        policy_layout.addWidget(policy_days)

        header_layout.addWidget(policy_widget)

        # Process Return button
        add_button = QPushButton("  + New Return")
        add_button.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        add_button.setCursor(Qt.CursorShape.PointingHandCursor)
        add_button.setFixedHeight(45)
        add_button.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: #16A085;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #F0F0F0;
            }
        """)
        add_button.clicked.connect(self.process_return)
        header_layout.addWidget(add_button)

        layout.addWidget(header_widget)

        # Search Section
        search_frame = QFrame()
        search_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #E0E0E0;
            }
        """)
        search_layout = QHBoxLayout(search_frame)
        search_layout.setContentsMargins(15, 12, 15, 12)
        search_layout.setSpacing(12)

        search_icon = QLabel("🔍")
        search_icon.setFont(QFont("Segoe UI", 14))
        search_icon.setStyleSheet("background: transparent;")
        search_layout.addWidget(search_icon)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search by invoice number (e.g., INV-20260310-001)")
        self.search_input.setFont(QFont("Segoe UI", 11))
        self.search_input.setStyleSheet("""
            QLineEdit {
                border: none;
                background: transparent;
                padding: 8px;
            }
        """)
        self.search_input.returnPressed.connect(self.search_invoice)
        search_layout.addWidget(self.search_input, 1)

        search_button = QPushButton("Search")
        search_button.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        search_button.setCursor(Qt.CursorShape.PointingHandCursor)
        search_button.setFixedSize(100, 38)
        search_button.setStyleSheet("""
            QPushButton {
                background-color: #16A085;
                color: white;
                border: none;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #138D75;
            }
        """)
        search_button.clicked.connect(self.search_invoice)
        search_layout.addWidget(search_button)

        refresh_button = QPushButton("↻ Refresh")
        refresh_button.setFont(QFont("Segoe UI", 10))
        refresh_button.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_button.setFixedSize(100, 38)
        refresh_button.setStyleSheet("""
            QPushButton {
                background-color: #F8F9FA;
                color: #495057;
                border: 1px solid #DEE2E6;
                border-radius: 6px;
            }
            QPushButton:hover {
                background-color: #E9ECEF;
                border-color: #16A085;
            }
        """)
        refresh_button.clicked.connect(self.load_returns)
        search_layout.addWidget(refresh_button)

        layout.addWidget(search_frame)

        # Returns History Section
        history_frame = QFrame()
        history_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                border: 1px solid #E0E0E0;
            }
        """)
        history_layout = QVBoxLayout(history_frame)
        history_layout.setContentsMargins(0, 0, 0, 0)
        history_layout.setSpacing(0)

        # History header
        history_header = QWidget()
        history_header.setStyleSheet("""
            QWidget {
                background-color: #F8F9FA;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
                border-bottom: 1px solid #E0E0E0;
            }
        """)
        history_header_layout = QHBoxLayout(history_header)
        history_header_layout.setContentsMargins(20, 15, 20, 15)

        history_label = QLabel("📋 Returns History")
        history_label.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        history_label.setStyleSheet("color: #2C3E50; background: transparent;")
        history_header_layout.addWidget(history_label)

        history_header_layout.addStretch()

        self.count_label = QLabel("0 records")
        self.count_label.setFont(QFont("Segoe UI", 10))
        self.count_label.setStyleSheet("color: #7F8C8D; background: transparent;")
        history_header_layout.addWidget(self.count_label)

        history_layout.addWidget(history_header)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            "ID", "Invoice #", "Medicine", "Batch",
            "Qty", "Unit Price", "Total", "Reason", "Date", "Actions"
        ])

        self.table.setStyleSheet("""
            QTableWidget {
                border: none;
                background-color: white;
                gridline-color: #F0F0F0;
                alternate-background-color: #F8FFFE;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #F0F0F0;
                color: #2C3E50;
            }
            QTableWidget::item:alternate {
                background-color: #F8FFFE;
            }
            QTableWidget::item:selected {
                background-color: #E8F6F3;
                color: #16A085;
            }
            QHeaderView::section {
                background-color: #16A085;
                color: white;
                padding: 12px 8px;
                border: none;
                font-weight: bold;
            }
        """)

        # Set column widths - use fixed widths for all columns for proper alignment
        header = self.table.horizontalHeader()
        header.setMinimumSectionSize(40)
        
        # Center align all header labels
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # ID - Fixed small width
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(0, 40)
        
        # Invoice # - Fixed width (increased)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(1, 70)
        
        # Medicine - Stretch to fill available space
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        
        # Batch - Fixed width (increased)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(3, 80)
        
        # Qty - Fixed small width (increased)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(4, 45)
        
        # Unit Price - Fixed width
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(5, 90)
        
        # Total - Fixed width
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(6, 95)
        
        # Reason - Stretch to fill remaining space
        header.setSectionResizeMode(7, QHeaderView.ResizeMode.Stretch)
        
        # Date - Fixed width (increased to show full date)
        header.setSectionResizeMode(8, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(8, 100)
        
        # Actions - Fixed width
        header.setSectionResizeMode(9, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(9, 70)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(55)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)

        history_layout.addWidget(self.table)
        layout.addWidget(history_frame, 1)
        self.setLayout(layout)

    def load_returns(self) -> None:
        """Load all returns into table."""
        returns = self.returns_service.get_all_returns()
        self.populate_table(returns)
        self.count_label.setText(f"{len(returns)} record{'s' if len(returns) != 1 else ''}")

    def populate_table(self, returns: list) -> None:
        """Populate table with return data."""
        self.table.setRowCount(0)

        for return_item in returns:
            row = self.table.rowCount()
            self.table.insertRow(row)

            # ID - center aligned
            id_item = QTableWidgetItem(str(return_item['id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, id_item)

            # Invoice # - center aligned
            invoice_item = QTableWidgetItem(str(return_item.get('invoice_id', 'N/A')))
            invoice_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 1, invoice_item)

            # Medicine - center aligned (matching header)
            medicine_item = QTableWidgetItem(return_item['medicine_name'])
            medicine_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 2, medicine_item)

            # Batch - center aligned
            batch_item = QTableWidgetItem(return_item['batch_number'])
            batch_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 3, batch_item)

            # Qty - center aligned
            qty_item = QTableWidgetItem(str(return_item['quantity']))
            qty_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 4, qty_item)

            # Unit Price - center aligned (matching header)
            price_item = QTableWidgetItem(f"Rs. {return_item['return_price']:.2f}")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 5, price_item)

            # Total - center aligned (matching header)
            total_item = QTableWidgetItem(f"Rs. {return_item['total_amount']:.2f}")
            total_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            total_item.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            self.table.setItem(row, 6, total_item)

            # Reason - center aligned (matching header)
            reason_item = QTableWidgetItem(return_item.get('return_reason', 'N/A'))
            reason_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            reason_item.setToolTip(return_item.get('return_reason', 'N/A'))
            self.table.setItem(row, 7, reason_item)

            # Date - center aligned
            date_item = QTableWidgetItem(return_item['return_date'])
            date_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 8, date_item)

            if self.user_role == "Admin":
                actions_widget = QWidget()
                actions_widget.setStyleSheet("background-color: transparent;")
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(5, 5, 5, 5)

                delete_btn = QPushButton("🗑 Delete")
                delete_btn.setToolTip("Delete this return record")
                delete_btn.setFixedSize(85, 35)
                delete_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                delete_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #FEE2E2;
                        border: 1px solid #FECACA;
                        border-radius: 6px;
                        font-weight: bold;
                        color: #DC2626;
                    }
                    QPushButton:hover {
                        background-color: #DC2626;
                        color: white;
                    }
                """)
                delete_btn.clicked.connect(lambda checked, r_id=return_item['id']: self.delete_return(r_id))
                actions_layout.addWidget(delete_btn)
                self.table.setCellWidget(row, 9, actions_widget)
            else:
                no_action = QTableWidgetItem("—")
                no_action.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, 9, no_action)

    def search_invoice(self) -> None:
        """Search and display invoice for returns - supports partial search."""
        search_term = self.search_input.text().strip()
        if not search_term:
            QMessageBox.warning(self, "Input Required", 
                "Please enter an invoice number or last few digits.\n\nExample: 001 or INV-20260310-001")
            return

        # First try exact match
        invoice = self.returns_service.get_invoice_by_number(search_term)
        
        if invoice:
            # Exact match found, proceed directly
            self._open_return_dialog(invoice)
        else:
            # Try partial search
            invoices = self.returns_service.search_invoices_by_partial(search_term)
            
            if not invoices:
                QMessageBox.warning(self, "No Invoices Found", 
                    f"No invoices found matching: {search_term}\n\n"
                    "Try searching with different digits or the full invoice number.")
                return
            elif len(invoices) == 1:
                # Only one match, proceed directly
                self._open_return_dialog(invoices[0])
            else:
                # Multiple matches, show selection dialog
                dialog = InvoiceSelectionDialog(self, invoices, search_term)
                if dialog.exec() == QDialog.DialogCode.Accepted:
                    selected_invoice = dialog.get_selected_invoice()
                    if selected_invoice:
                        self._open_return_dialog(selected_invoice)

    def _open_return_dialog(self, invoice: dict) -> None:
        """Open the return dialog for a specific invoice."""
        is_valid, days_passed = self.returns_service.validate_return_policy(invoice['invoice_date'])
        dialog = InvoiceReturnDialog(self, self.returns_service, invoice, is_valid, days_passed, self.user_role)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_returns()
            self.search_input.clear()

    def process_return(self) -> None:
        """Process a return - prompt for invoice number."""
        dialog = QuickSearchDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            invoice_number = dialog.get_invoice_number()
            if invoice_number:
                self.search_input.setText(invoice_number)
                self.search_invoice()

    def delete_return(self, return_id: int) -> None:
        """Delete return with confirmation (Admin only)."""
        msg_box = QMessageBox(self)
        msg_box.setWindowTitle("Confirm Deletion")
        msg_box.setText("Are you sure you want to delete this return?")
        msg_box.setInformativeText(
            "This action will:\n• Remove the return record\n• Adjust inventory\n\nThis cannot be undone."
        )
        msg_box.setIcon(QMessageBox.Icon.Warning)
        msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg_box.setDefaultButton(QMessageBox.StandardButton.No)

        if msg_box.exec() == QMessageBox.StandardButton.Yes:
            if self.returns_service.delete_return(return_id):
                QMessageBox.information(self, "Success", "Return record deleted successfully!")
                self.load_returns()
            else:
                QMessageBox.critical(self, "Error", "Failed to delete return record.")

    def refresh_data(self) -> None:
        """Refresh returns data - called when switching to this page."""
        self.load_returns()


class InvoiceSelectionDialog(QDialog):
    """Dialog to select from multiple matching invoices."""

    def __init__(self, parent: QWidget, invoices: list, search_term: str):
        super().__init__(parent)
        self.invoices = invoices
        self.search_term = search_term
        self.selected_invoice = None
        self.init_ui()

    def init_ui(self) -> None:
        self.setWindowTitle("Select Invoice")
        self.setModal(True)
        self.setMinimumWidth(700)
        self.setMinimumHeight(450)

        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Header
        header = QWidget()
        header.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #3498DB, stop:1 #2980B9);
            }
        """)
        header.setFixedHeight(80)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(25, 15, 25, 15)

        title = QLabel(f"🔍 Multiple Invoices Found")
        title.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: white; background: transparent;")
        header_layout.addWidget(title)

        subtitle = QLabel(f"Found {len(self.invoices)} invoices matching \"{self.search_term}\" - Please select one")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255,255,255,0.9); background: transparent;")
        header_layout.addWidget(subtitle)

        layout.addWidget(header)

        # Content
        content = QWidget()
        content.setStyleSheet("background-color: #F5F7FA;")
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 20, 20, 20)
        content_layout.setSpacing(10)

        # Invoice list
        self.invoice_list = QVBoxLayout()
        self.invoice_list.setSpacing(8)

        self.selected_card = None
        self.invoice_cards = []

        for invoice in self.invoices:
            card = self._create_invoice_card(invoice)
            self.invoice_list.addWidget(card)
            self.invoice_cards.append((card, invoice))

        # Scroll area for invoices
        scroll_widget = QWidget()
        scroll_widget.setLayout(self.invoice_list)
        scroll_widget.setStyleSheet("background: transparent;")

        scroll_area = QScrollArea()
        scroll_area.setWidget(scroll_widget)
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background: transparent;
            }
        """)

        content_layout.addWidget(scroll_area)
        layout.addWidget(content, 1)

        # Footer
        footer = QWidget()
        footer.setStyleSheet("background-color: white; border-top: 1px solid #E0E0E0;")
        footer.setFixedHeight(70)
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(20, 0, 20, 0)

        tip_label = QLabel("💡 Click on an invoice to select it")
        tip_label.setFont(QFont("Segoe UI", 10))
        tip_label.setStyleSheet("color: #7F8C8D;")
        footer_layout.addWidget(tip_label)

        footer_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFont(QFont("Segoe UI", 10))
        cancel_btn.setFixedSize(100, 40)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #F8F9FA;
                color: #495057;
                border: 1px solid #DEE2E6;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #E9ECEF;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        footer_layout.addWidget(cancel_btn)

        self.select_btn = QPushButton("Select Invoice")
        self.select_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        self.select_btn.setFixedSize(140, 40)
        self.select_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.select_btn.setEnabled(False)
        self.select_btn.setStyleSheet("""
            QPushButton {
                background-color: #3498DB;
                color: white;
                border: none;
                border-radius: 8px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
            QPushButton:disabled {
                background-color: #BDC3C7;
            }
        """)
        self.select_btn.clicked.connect(self.accept)
        footer_layout.addWidget(self.select_btn)

        layout.addWidget(footer)
        self.setLayout(layout)

    def _create_invoice_card(self, invoice: dict) -> QFrame:
        """Create a clickable invoice card."""
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
                border: 2px solid #E8E8E8;
            }
            QFrame:hover {
                border-color: #3498DB;
            }
        """)
        card.setCursor(Qt.CursorShape.PointingHandCursor)
        card.setFixedHeight(80)

        card_layout = QHBoxLayout(card)
        card_layout.setContentsMargins(18, 12, 18, 12)
        card_layout.setSpacing(25)

        # Invoice number (highlighted)
        inv_num = invoice['invoice_number']
        # Highlight the matching part
        highlighted = inv_num.replace(self.search_term, f"<b style='color: #3498DB;'>{self.search_term}</b>")
        
        inv_label = QLabel(f"📄 {highlighted}")
        inv_label.setFont(QFont("Segoe UI", 12))
        inv_label.setStyleSheet("color: #2C3E50; background: transparent;")
        inv_label.setTextFormat(Qt.TextFormat.RichText)
        card_layout.addWidget(inv_label)

        # Date
        date_str = invoice['invoice_date']
        if ' ' in date_str:
            date_str = date_str.split(' ')[0]
        
        date_label = QLabel(f"📅 {date_str}")
        date_label.setFont(QFont("Segoe UI", 10))
        date_label.setStyleSheet("color: #7F8C8D; background: transparent;")
        card_layout.addWidget(date_label)

        # Total
        total_label = QLabel(f"💰 Rs. {invoice['grand_total']:.2f}")
        total_label.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        total_label.setStyleSheet("color: #27AE60; background: transparent;")
        card_layout.addWidget(total_label)

        card_layout.addStretch()

        # Select indicator
        select_indicator = QLabel("○")
        select_indicator.setFont(QFont("Segoe UI", 16))
        select_indicator.setStyleSheet("color: #BDC3C7; background: transparent;")
        select_indicator.setObjectName("select_indicator")
        card_layout.addWidget(select_indicator)

        # Make card clickable
        card.mousePressEvent = lambda event, inv=invoice, c=card: self._select_invoice(inv, c)

        return card

    def _select_invoice(self, invoice: dict, card: QFrame) -> None:
        """Handle invoice selection."""
        # Deselect previous
        if self.selected_card:
            self.selected_card.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border-radius: 10px;
                    border: 2px solid #E8E8E8;
                }
                QFrame:hover {
                    border-color: #3498DB;
                }
            """)
            indicator = self.selected_card.findChild(QLabel, "select_indicator")
            if indicator:
                indicator.setText("○")
                indicator.setStyleSheet("color: #BDC3C7; background: transparent;")

        # Select new
        self.selected_invoice = invoice
        self.selected_card = card
        card.setStyleSheet("""
            QFrame {
                background-color: #EBF5FB;
                border-radius: 10px;
                border: 2px solid #3498DB;
            }
        """)
        indicator = card.findChild(QLabel, "select_indicator")
        if indicator:
            indicator.setText("●")
            indicator.setStyleSheet("color: #3498DB; background: transparent;")

        self.select_btn.setEnabled(True)

    def get_selected_invoice(self) -> dict:
        return self.selected_invoice


class QuickSearchDialog(QDialog):
    """Quick search dialog for invoice lookup."""

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.invoice_number = ""
        self.init_ui()

    def init_ui(self) -> None:
        self.setWindowTitle("Process New Return")
        self.setModal(True)
        self.setFixedSize(420, 280)

        layout = QVBoxLayout()
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(12)

        header = QLabel("🔍 Find Invoice")
        header.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        header.setStyleSheet("color: #2C3E50;")
        layout.addWidget(header)

        desc = QLabel("Enter invoice number or just the last 3-4 digits")
        desc.setFont(QFont("Segoe UI", 10))
        desc.setStyleSheet("color: #7F8C8D;")
        layout.addWidget(desc)

        # Tip label - fixed text without escaped quotes
        tip = QLabel("💡 Tip: You can search with just 001 or 0001\n    instead of the full number")
        tip.setFont(QFont("Segoe UI", 9))
        tip.setStyleSheet("""
            QLabel {
                color: #3498DB;
                background: #EBF5FB;
                padding: 10px 12px;
                border-radius: 6px;
            }
        """)
        layout.addWidget(tip)

        self.input = QLineEdit()
        self.input.setPlaceholderText("e.g., 001 or INV-20260310-001")
        self.input.setFont(QFont("Segoe UI", 12))
        self.input.setStyleSheet("""
            QLineEdit {
                border: 2px solid #E0E0E0;
                border-radius: 8px;
                padding: 12px 15px;
            }
            QLineEdit:focus {
                border-color: #16A085;
            }
        """)
        self.input.returnPressed.connect(self.accept)
        layout.addWidget(self.input)

        layout.addSpacing(5)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFont(QFont("Segoe UI", 10))
        cancel_btn.setFixedHeight(42)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #F8F9FA;
                color: #495057;
                border: 1px solid #DEE2E6;
                border-radius: 8px;
                padding: 10px 25px;
            }
            QPushButton:hover {
                background-color: #E9ECEF;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)

        search_btn = QPushButton("Search Invoice")
        search_btn.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
        search_btn.setFixedHeight(42)
        search_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #16A085;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 25px;
            }
            QPushButton:hover {
                background-color: #138D75;
            }
        """)
        search_btn.clicked.connect(self.accept)
        button_layout.addWidget(search_btn)

        layout.addLayout(button_layout)
        self.setLayout(layout)

    def get_invoice_number(self) -> str:
        return self.input.text().strip()


class QuantitySelector(QWidget):
    """Custom quantity selector with big visible + and - buttons."""

    def __init__(self, min_val: int = 0, max_val: int = 100, initial: int = 0, parent=None):
        super().__init__(parent)
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial
        self.callback = None
        self.init_ui()

    def init_ui(self):
        layout = QHBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Minus button - RED
        self.minus_btn = QPushButton()
        self.minus_btn.setText("−")  # Unicode minus sign U+2212
        self.minus_btn.setFixedSize(48, 48)
        self.minus_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.minus_btn.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        self.minus_btn.setStyleSheet("""
            QPushButton {
                background-color: #E74C3C;
                color: white;
                border: none;
                border-top-left-radius: 10px;
                border-bottom-left-radius: 10px;
            }
            QPushButton:hover {
                background-color: #C0392B;
            }
            QPushButton:pressed {
                background-color: #A93226;
            }
            QPushButton:disabled {
                background-color: #D5D8DC;
                color: #ABB2B9;
            }
        """)
        self.minus_btn.clicked.connect(self.decrement)
        layout.addWidget(self.minus_btn)

        # Value display - center box
        self.value_label = QLabel(str(self.value))
        self.value_label.setFixedSize(50, 48)
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.value_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self.value_label.setStyleSheet("""
            QLabel {
                background-color: #FAFAFA;
                color: #2C3E50;
                border-top: 2px solid #E0E0E0;
                border-bottom: 2px solid #E0E0E0;
            }
        """)
        layout.addWidget(self.value_label)

        # Plus button - GREEN
        self.plus_btn = QPushButton()
        self.plus_btn.setText("+")
        self.plus_btn.setFixedSize(48, 48)
        self.plus_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.plus_btn.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        self.plus_btn.setStyleSheet("""
            QPushButton {
                background-color: #27AE60;
                color: white;
                border: none;
                border-top-right-radius: 10px;
                border-bottom-right-radius: 10px;
            }
            QPushButton:hover {
                background-color: #219A52;
            }
            QPushButton:pressed {
                background-color: #1E8449;
            }
            QPushButton:disabled {
                background-color: #D5D8DC;
                color: #ABB2B9;
            }
        """)
        self.plus_btn.clicked.connect(self.increment)
        layout.addWidget(self.plus_btn)

        self.setLayout(layout)
        self.update_buttons()

    def increment(self):
        if self.value < self.max_val:
            self.value += 1
            self.value_label.setText(str(self.value))
            self.update_buttons()
            if self.callback:
                self.callback()

    def decrement(self):
        if self.value > self.min_val:
            self.value -= 1
            self.value_label.setText(str(self.value))
            self.update_buttons()
            if self.callback:
                self.callback()

    def update_buttons(self):
        self.minus_btn.setEnabled(self.value > self.min_val)
        self.plus_btn.setEnabled(self.value < self.max_val)
        
        # Update value label color based on value
        if self.value > 0:
            self.value_label.setStyleSheet("""
                QLabel {
                    background-color: #D5F5E3;
                    color: #1E8449;
                    border-top: 2px solid #27AE60;
                    border-bottom: 2px solid #27AE60;
                    font-weight: bold;
                }
            """)
        else:
            self.value_label.setStyleSheet("""
                QLabel {
                    background-color: #FAFAFA;
                    color: #2C3E50;
                    border-top: 2px solid #E0E0E0;
                    border-bottom: 2px solid #E0E0E0;
                }
            """)

    def get_value(self) -> int:
        return self.value

    def set_callback(self, callback):
        self.callback = callback


class InvoiceReturnDialog(QDialog):
    """Dialog for processing invoice-based returns with user-friendly design."""

    def __init__(self, parent: QWidget, returns_service: ReturnsService,
                 invoice: dict, is_within_policy: bool, days_passed: int, user_role: str):
        super().__init__(parent)
        self.returns_service = returns_service
        self.invoice = invoice
        self.is_within_policy = is_within_policy
        self.days_passed = days_passed
        self.user_role = user_role
        self.quantity_selectors = []
        self.reason_inputs = []
        self.init_ui()

    def init_ui(self) -> None:
        self.setWindowTitle("Process Return")
        self.setModal(True)
        self.setMinimumWidth(950)
        self.setMinimumHeight(680)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Header
        header_widget = QWidget()
        header_widget.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
                    stop:0 #16A085, stop:1 #1ABC9C);
            }
        """)
        header_widget.setFixedHeight(90)
        header_layout = QVBoxLayout(header_widget)
        header_layout.setContentsMargins(25, 15, 25, 15)

        title_label = QLabel("📦 Process Invoice Return")
        title_label.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title_label.setStyleSheet("color: white; background: transparent;")
        header_layout.addWidget(title_label)

        subtitle = QLabel("Review invoice details and select items to return")
        subtitle.setFont(QFont("Segoe UI", 10))
        subtitle.setStyleSheet("color: rgba(255,255,255,0.9); background: transparent;")
        header_layout.addWidget(subtitle)

        main_layout.addWidget(header_widget)

        # Scrollable content
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: #F5F7FA;
            }
            QScrollBar:vertical {
                background: #F0F0F0;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background: #C0C0C0;
                border-radius: 5px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #A0A0A0;
            }
        """)

        content_widget = QWidget()
        content_widget.setStyleSheet("background-color: #F5F7FA;")
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(25, 20, 25, 20)
        content_layout.setSpacing(18)

        # Invoice Summary Card
        invoice_card = self._create_invoice_card()
        content_layout.addWidget(invoice_card)

        # Policy Status Banner
        if self.is_within_policy:
            status_banner = self._create_status_banner(
                "✅", "Eligible for Return",
                f"This invoice is within the {self.returns_service.RETURN_POLICY_DAYS}-day return window. You can process the return now.",
                "#D1FAE5", "#059669", "#047857"
            )
        else:
            status_banner = self._create_status_banner(
                "⚠️", "Return Policy Expired",
                f"This invoice is {self.days_passed} days old, exceeding the {self.returns_service.RETURN_POLICY_DAYS}-day policy. Admin approval required.",
                "#FEF3C7", "#D97706", "#B45309"
            )
        content_layout.addWidget(status_banner)

        # Admin/Superuser Override or Blocked Message for USER
        self.admin_bypass = None
        if not self.is_within_policy:
            # SUPERUSER and ADMIN can bypass the 10-day policy
            if self.user_role in ["SUPERUSER", "ADMIN", "Admin"]:
                override_card = self._create_admin_override_card()
                content_layout.addWidget(override_card)
            else:
                # USER role cannot bypass - must contact admin
                blocked_banner = self._create_status_banner(
                    "🚫", "Access Restricted",
                    f"Return period has expired ({self.days_passed} days). Only ADMIN or SUPERUSER can process returns beyond the {self.returns_service.RETURN_POLICY_DAYS}-day policy. Please contact an administrator.",
                    "#FEE2E2", "#DC2626", "#B91C1C"
                )
                content_layout.addWidget(blocked_banner)

        # Items Selection Section Header
        items_header = self._create_items_header()
        content_layout.addLayout(items_header)

        # Items Cards
        self.items_container = QVBoxLayout()
        self.items_container.setSpacing(12)
        self.load_invoice_items()

        items_frame = QFrame()
        items_frame.setStyleSheet("background: transparent;")
        items_frame.setLayout(self.items_container)
        content_layout.addWidget(items_frame)

        content_layout.addStretch()

        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area, 1)

        # Footer
        footer_widget = self._create_footer()
        main_layout.addWidget(footer_widget)

        self.setLayout(main_layout)

    def _create_invoice_card(self) -> QFrame:
        """Create the invoice details card."""
        invoice_card = QFrame()
        invoice_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #E8E8E8;
            }
        """)
        invoice_card_layout = QVBoxLayout(invoice_card)
        invoice_card_layout.setContentsMargins(0, 0, 0, 0)
        invoice_card_layout.setSpacing(0)

        # Card header
        card_header = QWidget()
        card_header.setStyleSheet("""
            QWidget {
                background-color: #F8F9FA;
                border-top-left-radius: 12px;
                border-top-right-radius: 12px;
            }
        """)
        card_header_layout = QHBoxLayout(card_header)
        card_header_layout.setContentsMargins(20, 12, 20, 12)

        card_title = QLabel("📄 Invoice Details")
        card_title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        card_title.setStyleSheet("color: #2C3E50; background: transparent;")
        card_header_layout.addWidget(card_title)

        invoice_card_layout.addWidget(card_header)

        # Card body with invoice info
        card_body = QWidget()
        card_body.setStyleSheet("background: transparent;")
        card_body_layout = QHBoxLayout(card_body)
        card_body_layout.setContentsMargins(20, 18, 20, 18)
        card_body_layout.setSpacing(40)

        # Parse invoice date for display
        invoice_date_str = self.invoice['invoice_date']
        try:
            # Handle different date formats
            if ' ' in invoice_date_str:
                invoice_date_str = invoice_date_str.split(' ')[0]
        except:
            pass

        info_items = [
            ("Invoice #", self.invoice['invoice_number'], "#3498DB"),
            ("Date", invoice_date_str, "#9B59B6"),
            ("Days Ago", f"{self.days_passed} days", "#E74C3C" if not self.is_within_policy else "#27AE60"),
            ("Total", f"Rs. {self.invoice['grand_total']:.2f}", "#16A085"),
        ]

        for label, value, color in info_items:
            item_layout = QVBoxLayout()
            item_layout.setSpacing(4)

            item_label = QLabel(label.upper())
            item_label.setFont(QFont("Segoe UI", 9))
            item_label.setStyleSheet("color: #95A5A6; background: transparent; letter-spacing: 1px;")
            item_layout.addWidget(item_label)

            item_value = QLabel(str(value))
            item_value.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
            item_value.setStyleSheet(f"color: {color}; background: transparent;")
            item_layout.addWidget(item_value)

            card_body_layout.addLayout(item_layout)

        card_body_layout.addStretch()
        invoice_card_layout.addWidget(card_body)

        return invoice_card

    def _create_status_banner(self, icon: str, title: str, desc: str, bg_color: str, title_color: str, desc_color: str) -> QFrame:
        """Create a status banner widget."""
        banner = QFrame()
        banner.setStyleSheet(f"""
            QFrame {{
                background-color: {bg_color};
                border-radius: 12px;
            }}
        """)
        banner_layout = QHBoxLayout(banner)
        banner_layout.setContentsMargins(20, 16, 20, 16)
        banner_layout.setSpacing(15)

        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 28))
        icon_label.setStyleSheet("background: transparent;")
        icon_label.setFixedWidth(45)
        banner_layout.addWidget(icon_label)

        text_layout = QVBoxLayout()
        text_layout.setSpacing(4)

        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {title_color}; background: transparent;")
        text_layout.addWidget(title_label)

        desc_label = QLabel(desc)
        desc_label.setFont(QFont("Segoe UI", 10))
        desc_label.setStyleSheet(f"color: {desc_color}; background: transparent;")
        desc_label.setWordWrap(True)
        text_layout.addWidget(desc_label)

        banner_layout.addLayout(text_layout, 1)
        return banner

    def _create_admin_override_card(self) -> QFrame:
        """Create admin override checkbox card."""
        override_card = QFrame()
        override_card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                border: 2px dashed #16A085;
            }
        """)
        override_layout = QHBoxLayout(override_card)
        override_layout.setContentsMargins(20, 18, 20, 18)
        override_layout.setSpacing(15)

        self.admin_bypass = QCheckBox()
        self.admin_bypass.setFixedSize(28, 28)
        self.admin_bypass.setStyleSheet("""
            QCheckBox::indicator {
                width: 26px;
                height: 26px;
                border-radius: 6px;
                border: 3px solid #16A085;
                background: white;
            }
            QCheckBox::indicator:checked {
                background-color: #16A085;
            }
        """)
        override_layout.addWidget(self.admin_bypass)

        override_text_layout = QVBoxLayout()
        override_text_layout.setSpacing(4)

        override_title = QLabel("🔐 Admin Override Required")
        override_title.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        override_title.setStyleSheet("color: #16A085; background: transparent;")
        override_text_layout.addWidget(override_title)

        override_desc = QLabel("Check this box to approve the return despite the expired policy")
        override_desc.setFont(QFont("Segoe UI", 10))
        override_desc.setStyleSheet("color: #7F8C8D; background: transparent;")
        override_text_layout.addWidget(override_desc)

        override_layout.addLayout(override_text_layout, 1)
        return override_card

    def _create_items_header(self) -> QHBoxLayout:
        """Create the items section header."""
        items_section_header = QHBoxLayout()
        
        items_title = QLabel("🛒 Select Items to Return")
        items_title.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        items_title.setStyleSheet("color: #2C3E50;")
        items_section_header.addWidget(items_title)

        items_section_header.addStretch()

        # Validation info
        validation_label = QLabel("⚠️ You can only return up to the purchased quantity")
        validation_label.setFont(QFont("Segoe UI", 10))
        validation_label.setStyleSheet("color: #E67E22; background: #FEF9E7; padding: 6px 12px; border-radius: 4px;")
        items_section_header.addWidget(validation_label)

        return items_section_header

    def _create_footer(self) -> QWidget:
        """Create the footer with refund and buttons."""
        footer_widget = QWidget()
        footer_widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border-top: 1px solid #E0E0E0;
            }
        """)
        footer_widget.setFixedHeight(80)
        footer_layout = QHBoxLayout(footer_widget)
        footer_layout.setContentsMargins(25, 0, 25, 0)

        # Refund summary
        refund_frame = QFrame()
        refund_frame.setStyleSheet("""
            QFrame {
                background-color: #E8F8F5;
                border-radius: 8px;
                border: 1px solid #A3E4D7;
            }
        """)
        refund_layout = QHBoxLayout(refund_frame)
        refund_layout.setContentsMargins(15, 8, 15, 8)

        refund_icon = QLabel("💰")
        refund_icon.setFont(QFont("Segoe UI", 16))
        refund_icon.setStyleSheet("background: transparent;")
        refund_layout.addWidget(refund_icon)

        self.refund_label = QLabel("Refund: Rs. 0.00")
        self.refund_label.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        self.refund_label.setStyleSheet("color: #16A085; background: transparent;")
        refund_layout.addWidget(self.refund_label)

        footer_layout.addWidget(refund_frame)
        footer_layout.addStretch()

        cancel_button = QPushButton("Cancel")
        cancel_button.setFont(QFont("Segoe UI", 11))
        cancel_button.setFixedSize(120, 48)
        cancel_button.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #F8F9FA;
                color: #495057;
                border: 2px solid #DEE2E6;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #E9ECEF;
                border-color: #CED4DA;
            }
        """)
        cancel_button.clicked.connect(self.reject)
        footer_layout.addWidget(cancel_button)

        save_button = QPushButton("✓  Process Return")
        save_button.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        save_button.setFixedSize(180, 48)
        save_button.setCursor(Qt.CursorShape.PointingHandCursor)
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #16A085;
                color: white;
                border: none;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #138D75;
            }
        """)
        save_button.clicked.connect(self.save_returns)
        footer_layout.addWidget(save_button)

        return footer_widget

    def load_invoice_items(self) -> None:
        """Load invoice items as individual cards with quantity validation."""
        items = self.returns_service.get_invoice_items(self.invoice['id'])
        returned_qtys = self.returns_service.get_returned_quantities(self.invoice['id'])

        self.quantity_selectors = []
        self.reason_inputs = []

        for item in items:
            already_returned = returned_qtys.get(item['medicine_id'], 0)
            purchased_qty = item['quantity']
            max_return = purchased_qty - already_returned

            # Item card
            item_card = QFrame()
            item_card.setStyleSheet("""
                QFrame {
                    background-color: white;
                    border-radius: 12px;
                    border: 1px solid #E8E8E8;
                }
                QFrame:hover {
                    border-color: #16A085;
                    border-width: 2px;
                }
            """)
            item_layout = QHBoxLayout(item_card)
            item_layout.setContentsMargins(20, 18, 20, 18)
            item_layout.setSpacing(25)

            # Medicine info section
            info_layout = QVBoxLayout()
            info_layout.setSpacing(8)

            medicine_name = QLabel(item['medicine_name'])
            medicine_name.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
            medicine_name.setStyleSheet("color: #2C3E50;")
            info_layout.addWidget(medicine_name)

            # Details row
            details_widget = QWidget()
            details_widget.setStyleSheet("background: transparent;")
            details_layout = QHBoxLayout(details_widget)
            details_layout.setContentsMargins(0, 0, 0, 0)
            details_layout.setSpacing(12)

            # Get batch number safely
            batch_num = item.get('batch_number')
            if batch_num is None or batch_num == '':
                batch_num = 'N/A'

            batch_label = QLabel(f"📦 Batch: {batch_num}")
            batch_label.setFont(QFont("Segoe UI", 10))
            batch_label.setStyleSheet("color: #7F8C8D; background: #F8F9FA; padding: 5px 10px; border-radius: 4px;")
            details_layout.addWidget(batch_label)

            # Show purchased quantity clearly
            purchased_label = QLabel(f"🛒 Purchased: {purchased_qty}")
            purchased_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
            purchased_label.setStyleSheet("color: #3498DB; background: #EBF5FB; padding: 5px 10px; border-radius: 4px;")
            details_layout.addWidget(purchased_label)

            # Show already returned if any
            if already_returned > 0:
                returned_label = QLabel(f"↩️ Returned: {already_returned}")
                returned_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                returned_label.setStyleSheet("color: #E74C3C; background: #FDEDEC; padding: 5px 10px; border-radius: 4px;")
                details_layout.addWidget(returned_label)

            details_layout.addStretch()
            info_layout.addWidget(details_widget)

            item_layout.addLayout(info_layout, 1)

            # Price section
            price_section = QVBoxLayout()
            price_section.setAlignment(Qt.AlignmentFlag.AlignCenter)
            price_section.setSpacing(4)

            price_title = QLabel("UNIT PRICE")
            price_title.setFont(QFont("Segoe UI", 8))
            price_title.setStyleSheet("color: #95A5A6;")
            price_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            price_section.addWidget(price_title)

            price_value = QLabel(f"Rs. {item['price']:.2f}")
            price_value.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
            price_value.setStyleSheet("color: #16A085;")
            price_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
            price_section.addWidget(price_value)

            item_layout.addLayout(price_section)

            # Vertical separator
            sep1 = QFrame()
            sep1.setFixedWidth(1)
            sep1.setStyleSheet("background-color: #E8E8E8;")
            item_layout.addWidget(sep1)

            # Quantity selector section
            qty_section = QVBoxLayout()
            qty_section.setAlignment(Qt.AlignmentFlag.AlignCenter)
            qty_section.setSpacing(6)

            qty_title = QLabel("RETURN QTY")
            qty_title.setFont(QFont("Segoe UI", 8))
            qty_title.setStyleSheet("color: #95A5A6;")
            qty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            qty_section.addWidget(qty_title)

            if max_return > 0:
                qty_selector = QuantitySelector(0, max_return, 0)
                qty_selector.set_callback(self.update_refund_estimate)
                qty_section.addWidget(qty_selector)
                self.quantity_selectors.append((qty_selector, item))

                # Show max returnable with validation message
                max_info = QLabel(f"Max: {max_return} of {purchased_qty}")
                max_info.setFont(QFont("Segoe UI", 9))
                max_info.setStyleSheet("color: #27AE60; background: #EAFAF1; padding: 3px 8px; border-radius: 3px;")
                max_info.setAlignment(Qt.AlignmentFlag.AlignCenter)
                qty_section.addWidget(max_info)
            else:
                no_return_label = QLabel("✗ All Returned")
                no_return_label.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                no_return_label.setStyleSheet("color: #E74C3C; background: #FDEDEC; padding: 10px 15px; border-radius: 6px;")
                no_return_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                qty_section.addWidget(no_return_label)
                self.quantity_selectors.append((None, item))

            item_layout.addLayout(qty_section)

            # Vertical separator
            sep2 = QFrame()
            sep2.setFixedWidth(1)
            sep2.setStyleSheet("background-color: #E8E8E8;")
            item_layout.addWidget(sep2)

            # Reason dropdown section
            reason_section = QVBoxLayout()
            reason_section.setSpacing(6)

            reason_title = QLabel("RETURN REASON")
            reason_title.setFont(QFont("Segoe UI", 8))
            reason_title.setStyleSheet("color: #95A5A6;")
            reason_section.addWidget(reason_title)

            reason_combo = QComboBox()
            reason_combo.setFixedWidth(200)
            reason_combo.setFixedHeight(40)
            reason_combo.setEditable(True)
            reason_combo.addItems([
                "Select reason...",
                "Damaged product",
                "Wrong medicine",
                "Expired product",
                "Customer changed mind",
                "Allergic reaction",
                "Doctor's advice",
                "Defective packaging",
                "Other"
            ])
            reason_combo.setFont(QFont("Segoe UI", 10))
            reason_combo.setStyleSheet("""
                QComboBox {
                    border: 2px solid #E0E0E0;
                    border-radius: 8px;
                    padding: 8px 12px;
                    background: white;
                }
                QComboBox:focus {
                    border-color: #16A085;
                }
                QComboBox::drop-down {
                    border: none;
                    width: 30px;
                }
                QComboBox QAbstractItemView {
                    border: 1px solid #E0E0E0;
                    selection-background-color: #16A085;
                    selection-color: white;
                }
            """)
            reason_section.addWidget(reason_combo)
            self.reason_inputs.append(reason_combo)

            item_layout.addLayout(reason_section)

            self.items_container.addWidget(item_card)

    def update_refund_estimate(self) -> None:
        """Update the estimated refund amount."""
        total = 0
        for selector, item in self.quantity_selectors:
            if selector is not None:
                qty = selector.get_value()
                if qty > 0:
                    total += qty * item['price']

        self.refund_label.setText(f"Refund: Rs. {total:.2f}")

    def save_returns(self) -> None:
        """Save returns for selected items with validation."""
        # Check policy and admin/superuser bypass
        if not self.is_within_policy:
            # Only SUPERUSER and ADMIN can bypass the 10-day policy
            if self.user_role not in ["SUPERUSER", "ADMIN", "Admin"]:
                QMessageBox.critical(self, "Access Denied",
                    f"Return period has expired ({self.days_passed} days).\n\n"
                    f"Only ADMIN or SUPERUSER can process returns beyond the {self.returns_service.RETURN_POLICY_DAYS}-day policy period.\n\n"
                    "Please contact an administrator.")
                return
            elif self.admin_bypass and not self.admin_bypass.isChecked():
                QMessageBox.warning(self, "Admin Approval Required",
                    "Please check the Admin Override box to proceed.\n\nThis confirms your approval for this expired return.")
                return

        # Collect and validate returns
        returns_to_process = []
        for i, (selector, item) in enumerate(self.quantity_selectors):
            if selector is not None:
                qty = selector.get_value()
                if qty > 0:
                    # Double-check validation (should already be enforced by QuantitySelector)
                    purchased_qty = item['quantity']
                    returned_qtys = self.returns_service.get_returned_quantities(self.invoice['id'])
                    already_returned = returned_qtys.get(item['medicine_id'], 0)
                    max_allowed = purchased_qty - already_returned

                    if qty > max_allowed:
                        QMessageBox.critical(self, "Validation Error",
                            f"Cannot return {qty} units of {item['medicine_name']}.\n\n"
                            f"Purchased: {purchased_qty}\n"
                            f"Already Returned: {already_returned}\n"
                            f"Maximum Allowed: {max_allowed}")
                        return

                    reason = self.reason_inputs[i].currentText()
                    if reason == "Select reason..." or not reason.strip():
                        reason = "No reason provided"

                    # Ensure batch_number is never None
                    batch_number = item.get('batch_number')
                    if batch_number is None or batch_number == '':
                        batch_number = 'N/A'

                    return_data = {
                        'invoice_id': self.invoice['id'],
                        'medicine_id': item['medicine_id'],
                        'medicine_name': item['medicine_name'],
                        'batch_number': batch_number,
                        'quantity': qty,
                        'return_price': item['price'],
                        'return_reason': reason,
                        'return_date': datetime.now().strftime('%Y-%m-%d')
                    }
                    returns_to_process.append(return_data)

        if not returns_to_process:
            QMessageBox.warning(self, "No Items Selected",
                "Please select at least one item to return.\n\nUse the + button to set the return quantity.")
            return

        # Confirm before processing
        total_amount = sum(r['quantity'] * r['return_price'] for r in returns_to_process)
        total_items = sum(r['quantity'] for r in returns_to_process)

        confirm = QMessageBox.question(self, "Confirm Return",
            f"Process return for {len(returns_to_process)} item(s)?\n\n"
            f"Total items: {total_items}\n"
            f"Total refund: Rs. {total_amount:.2f}\n\n"
            "This will update the inventory automatically.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No)

        if confirm != QMessageBox.StandardButton.Yes:
            return

        # Process all returns
        success_count = 0
        for return_data in returns_to_process:
            if self.returns_service.add_return(return_data):
                success_count += 1

        if success_count == len(returns_to_process):
            msg = QMessageBox(self)
            msg.setWindowTitle("Return Processed")
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setText("✅ Return processed successfully!")
            msg.setInformativeText(
                f"Items returned: {len(returns_to_process)}\n"
                f"Total refund: Rs. {total_amount:.2f}\n"
                f"Inventory updated automatically."
                + (f"\n\n⚠️ Admin override used" if not self.is_within_policy else "")
            )
            msg.exec()
            self.accept()
        else:
            QMessageBox.critical(self, "Partial Failure",
                f"Some returns failed.\n\nProcessed: {success_count}/{len(returns_to_process)}")
