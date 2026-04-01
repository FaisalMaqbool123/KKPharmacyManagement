"""
Billing Service Module
Handles invoice and billing operations.
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
from database.db_manager import DatabaseManager


class BillingService:
    """Service for managing billing and invoices."""

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize billing service.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager

    def generate_invoice_number(self) -> str:
        """
        Generate unique invoice number.

        Returns:
            Invoice number in format INV-YYYYMMDD-XXXX
        """
        today = datetime.now().strftime('%Y%m%d')
        query = "SELECT COUNT(*) as count FROM invoices WHERE invoice_date LIKE ?"
        result = self.db.execute_query(query, (f'{datetime.now().strftime("%Y-%m-%d")}%',))
        count = result[0]['count'] if result else 0
        return f"INV-{today}-{count + 1:04d}"

    def calculate_totals(self, items: List[Dict[str, Any]], discount_type: str, discount_value: float) -> Dict[str, float]:
        """
        Calculate invoice totals.

        Args:
            items: List of invoice items
            discount_type: 'percentage' or 'fixed'
            discount_value: Discount value

        Returns:
            Dictionary with subtotal, discount_amount, and grand_total
        """
        subtotal = sum(item['total'] for item in items)

        if discount_type == 'percentage':
            discount_amount = (subtotal * discount_value) / 100
        else:  # fixed
            discount_amount = discount_value

        # Ensure discount doesn't exceed subtotal
        discount_amount = min(discount_amount, subtotal)

        grand_total = subtotal - discount_amount

        return {
            'subtotal': round(subtotal, 2),
            'discount_amount': round(discount_amount, 2),
            'grand_total': round(grand_total, 2)
        }

    def create_invoice(self, items: List[Dict[str, Any]], discount_type: str = 'fixed',
                       discount_value: float = 0.0, created_by: int = None) -> Tuple[bool, Optional[int], str]:
        """
        Create new invoice and update stock.

        Args:
            items: List of items with medicine_id, quantity, price, total
            discount_type: 'percentage' or 'fixed'
            discount_value: Discount value
            created_by: User ID of the salesperson who created the invoice

        Returns:
            Tuple of (success, invoice_id, message)
        """
        try:
            # Calculate totals
            totals = self.calculate_totals(items, discount_type, discount_value)

            # Generate invoice number
            invoice_number = self.generate_invoice_number()
            invoice_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            # Create invoice
            invoice_query = '''
                INSERT INTO invoices (invoice_number, invoice_date, subtotal, discount_type,
                                    discount_value, discount_amount, grand_total, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            '''
            invoice_params = (
                invoice_number,
                invoice_date,
                totals['subtotal'],
                discount_type,
                discount_value,
                totals['discount_amount'],
                totals['grand_total'],
                created_by
            )
            invoice_id = self.db.execute_update(invoice_query, invoice_params)

            # Insert invoice items and update stock
            item_query = '''
                INSERT INTO invoice_items (invoice_id, medicine_id, medicine_name,
                                          medicine_type, quantity, price, total)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            '''
            stock_query = 'UPDATE medicines SET quantity = quantity - ? WHERE id = ?'

            for item in items:
                # Insert item
                item_params = (
                    invoice_id,
                    item['medicine_id'],
                    item['medicine_name'],
                    item['medicine_type'],
                    item['quantity'],
                    item['price'],
                    item['total']
                )
                self.db.execute_update(item_query, item_params)

                # Update stock
                self.db.execute_update(stock_query, (item['quantity'], item['medicine_id']))

            return True, invoice_id, f"Invoice {invoice_number} created successfully"

        except Exception as e:
            return False, None, f"Failed to create invoice: {str(e)}"

    def get_invoice_by_id(self, invoice_id: int) -> Optional[Dict[str, Any]]:
        """
        Get invoice by ID.

        Args:
            invoice_id: Invoice ID

        Returns:
            Invoice dictionary or None
        """
        query = 'SELECT * FROM invoices WHERE id = ?'
        results = self.db.execute_query(query, (invoice_id,))
        return results[0] if results else None

    def get_invoice_items(self, invoice_id: int) -> List[Dict[str, Any]]:
        """
        Get items for an invoice.

        Args:
            invoice_id: Invoice ID

        Returns:
            List of invoice items
        """
        query = 'SELECT * FROM invoice_items WHERE invoice_id = ?'
        return self.db.execute_query(query, (invoice_id,))

    def get_all_invoices(self) -> List[Dict[str, Any]]:
        """
        Get all invoices.

        Returns:
            List of invoices
        """
        query = 'SELECT * FROM invoices ORDER BY created_at DESC'
        return self.db.execute_query(query)

    def get_daily_sales(self, date: str) -> List[Dict[str, Any]]:
        """
        Get sales for a specific date.

        Args:
            date: Date in YYYY-MM-DD format

        Returns:
            List of invoices for that date
        """
        query = "SELECT * FROM invoices WHERE DATE(invoice_date) = ? ORDER BY invoice_date DESC"
        return self.db.execute_query(query, (date,))

    def get_monthly_sales(self, year: int, month: int) -> List[Dict[str, Any]]:
        """
        Get sales for a specific month.

        Args:
            year: Year
            month: Month (1-12)

        Returns:
            List of invoices for that month
        """
        start_date = f"{year}-{month:02d}-01"
        if month == 12:
            end_date = f"{year + 1}-01-01"
        else:
            end_date = f"{year}-{month + 1:02d}-01"

        query = '''
            SELECT * FROM invoices
            WHERE invoice_date >= ? AND invoice_date < ?
            ORDER BY invoice_date DESC
        '''
        return self.db.execute_query(query, (start_date, end_date))

    def get_sales_summary(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """
        Get sales summary for date range.

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)

        Returns:
            Summary dictionary with total_sales, total_invoices, average_sale
        """
        query = '''
            SELECT
                COUNT(*) as total_invoices,
                COALESCE(SUM(grand_total), 0) as total_sales,
                COALESCE(AVG(grand_total), 0) as average_sale
            FROM invoices
            WHERE DATE(invoice_date) BETWEEN ? AND ?
        '''
        result = self.db.execute_query(query, (start_date, end_date))
        return result[0] if result else {'total_invoices': 0, 'total_sales': 0, 'average_sale': 0}

    def get_sales_by_medicine_type(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        Get sales grouped by medicine type.

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)

        Returns:
            List of dictionaries with medicine_type, quantity_sold, total_sales
        """
        query = '''
            SELECT
                ii.medicine_type,
                SUM(ii.quantity) as quantity_sold,
                SUM(ii.total) as total_sales,
                COUNT(DISTINCT ii.invoice_id) as invoice_count
            FROM invoice_items ii
            JOIN invoices i ON ii.invoice_id = i.id
            WHERE DATE(i.invoice_date) BETWEEN ? AND ?
            GROUP BY ii.medicine_type
            ORDER BY total_sales DESC
        '''
        return self.db.execute_query(query, (start_date, end_date))

    def get_top_selling_medicines(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get top selling medicines.

        Args:
            limit: Number of results to return

        Returns:
            List of top selling medicines
        """
        query = '''
            SELECT
                medicine_name,
                medicine_type,
                SUM(quantity) as total_quantity,
                SUM(total) as total_revenue,
                COUNT(DISTINCT invoice_id) as sale_count
            FROM invoice_items
            GROUP BY medicine_name, medicine_type
            ORDER BY total_quantity DESC
            LIMIT ?
        '''
        return self.db.execute_query(query, (limit,))