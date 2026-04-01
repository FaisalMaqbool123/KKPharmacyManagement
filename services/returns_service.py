"""
Returns Service Module
Handles medicine return operations with 10-day return policy.
Admin can bypass the policy for returns beyond 10 days.
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
from database.db_manager import DatabaseManager


class ReturnsService:
    """Service for handling medicine returns with 10-day policy."""

    RETURN_POLICY_DAYS = 10  # 10-day return policy (Admin can bypass)

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize returns service.

        Args:
            db_manager: DatabaseManager instance
        """
        self.db = db_manager

    def validate_return_policy(self, invoice_date: str) -> Tuple[bool, int]:
        """
        Validate if return is within policy period.

        Args:
            invoice_date: Invoice date string (YYYY-MM-DD or YYYY-MM-DD HH:MM:SS)

        Returns:
            Tuple of (is_valid, days_since_purchase)
        """
        try:
            # Handle different date formats - extract just the date part
            date_str = invoice_date.split(' ')[0] if ' ' in invoice_date else invoice_date
            invoice_dt = datetime.strptime(date_str, '%Y-%m-%d')
            today = datetime.now()
            days_passed = (today - invoice_dt).days

            is_valid = days_passed <= self.RETURN_POLICY_DAYS
            return (is_valid, days_passed)
        except Exception as e:
            print(f"Error validating return policy: {e}")
            return (False, 999)

    def add_return(self, return_data: Dict[str, Any]) -> bool:
        """
        Add a medicine return and update inventory.

        Args:
            return_data: Dictionary containing:
                - invoice_id (optional): Related invoice ID
                - medicine_id: Medicine ID
                - medicine_name: Medicine name
                - batch_number: Batch number
                - quantity: Quantity returned
                - return_price: Price per unit
                - return_reason: Reason for return
                - return_date: Date of return

        Returns:
            True if successful, False otherwise
        """
        try:
            # Calculate total amount
            total_amount = return_data['quantity'] * return_data['return_price']

            # Insert return record
            query = '''
                INSERT INTO medicine_returns
                (invoice_id, medicine_id, medicine_name, batch_number,
                 quantity, return_price, total_amount, return_reason, return_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            self.db.execute_update(query, (
                return_data.get('invoice_id'),
                return_data['medicine_id'],
                return_data['medicine_name'],
                return_data['batch_number'],
                return_data['quantity'],
                return_data['return_price'],
                total_amount,
                return_data.get('return_reason', ''),
                return_data['return_date']
            ))

            # Update medicine inventory (add back the returned quantity)
            update_query = '''
                UPDATE medicines
                SET quantity = quantity + ?
                WHERE id = ?
            '''
            self.db.execute_update(update_query, (
                return_data['quantity'],
                return_data['medicine_id']
            ))

            return True
        except Exception as e:
            print(f"Error adding return: {e}")
            return False

    def get_all_returns(self) -> List[Dict[str, Any]]:
        """
        Get all medicine returns.

        Returns:
            List of return dictionaries
        """
        query = '''
            SELECT * FROM medicine_returns
            ORDER BY return_date DESC, created_at DESC
        '''
        return self.db.execute_query(query)

    def get_returns_by_date_range(self, start_date: str, end_date: str) -> List[Dict[str, Any]]:
        """
        Get returns within a date range.

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)

        Returns:
            List of return dictionaries
        """
        query = '''
            SELECT * FROM medicine_returns
            WHERE return_date BETWEEN ? AND ?
            ORDER BY return_date DESC
        '''
        return self.db.execute_query(query, (start_date, end_date))

    def get_returns_by_medicine(self, medicine_id: int) -> List[Dict[str, Any]]:
        """
        Get all returns for a specific medicine.

        Args:
            medicine_id: Medicine ID

        Returns:
            List of return dictionaries
        """
        query = '''
            SELECT * FROM medicine_returns
            WHERE medicine_id = ?
            ORDER BY return_date DESC
        '''
        return self.db.execute_query(query, (medicine_id,))

    def get_return_by_id(self, return_id: int) -> Optional[Dict[str, Any]]:
        """
        Get return by ID.

        Args:
            return_id: Return ID

        Returns:
            Return dictionary or None
        """
        query = 'SELECT * FROM medicine_returns WHERE id = ?'
        results = self.db.execute_query(query, (return_id,))
        return results[0] if results else None

    def delete_return(self, return_id: int) -> bool:
        """
        Delete a return record and adjust inventory.

        Args:
            return_id: Return ID

        Returns:
            True if successful, False otherwise
        """
        try:
            # Get return details first
            return_data = self.get_return_by_id(return_id)
            if not return_data:
                return False

            # Subtract the returned quantity from inventory
            update_query = '''
                UPDATE medicines
                SET quantity = quantity - ?
                WHERE id = ?
            '''
            self.db.execute_update(update_query, (
                return_data['quantity'],
                return_data['medicine_id']
            ))

            # Delete the return record
            delete_query = 'DELETE FROM medicine_returns WHERE id = ?'
            self.db.execute_update(delete_query, (return_id,))

            return True
        except Exception as e:
            print(f"Error deleting return: {e}")
            return False

    def get_returns_summary(self, start_date: str, end_date: str) -> Dict[str, Any]:
        """
        Get returns summary for a date range.

        Args:
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)

        Returns:
            Dictionary with summary statistics
        """
        query = '''
            SELECT
                COUNT(*) as total_returns,
                SUM(quantity) as total_quantity,
                SUM(total_amount) as total_amount
            FROM medicine_returns
            WHERE return_date BETWEEN ? AND ?
        '''
        results = self.db.execute_query(query, (start_date, end_date))

        if results and results[0]['total_returns']:
            return results[0]
        else:
            return {
                'total_returns': 0,
                'total_quantity': 0,
                'total_amount': 0.0
            }

    def search_returns(self, search_term: str) -> List[Dict[str, Any]]:
        """
        Search returns by medicine name or batch number.

        Args:
            search_term: Search term

        Returns:
            List of matching returns
        """
        query = '''
            SELECT * FROM medicine_returns
            WHERE medicine_name LIKE ? OR batch_number LIKE ?
            ORDER BY return_date DESC
        '''
        search_pattern = f'%{search_term}%'
        return self.db.execute_query(query, (search_pattern, search_pattern))

    def get_invoice_by_number(self, invoice_number: str) -> Optional[Dict[str, Any]]:
        """
        Get invoice details by invoice number.

        Args:
            invoice_number: Invoice number

        Returns:
            Invoice dictionary or None
        """
        query = 'SELECT * FROM invoices WHERE invoice_number = ?'
        results = self.db.execute_query(query, (invoice_number,))
        return results[0] if results else None

    def search_invoices_by_partial(self, search_term: str) -> List[Dict[str, Any]]:
        """
        Search invoices by partial invoice number (e.g., last 3-4 digits).

        Args:
            search_term: Partial invoice number or search term

        Returns:
            List of matching invoices
        """
        # Search by ending digits or anywhere in the invoice number
        query = '''
            SELECT * FROM invoices 
            WHERE invoice_number LIKE ?
            ORDER BY invoice_date DESC, created_at DESC
            LIMIT 20
        '''
        search_pattern = f'%{search_term}%'
        return self.db.execute_query(query, (search_pattern,))

    def get_invoice_items(self, invoice_id: int) -> List[Dict[str, Any]]:
        """
        Get all items from an invoice.

        Args:
            invoice_id: Invoice ID

        Returns:
            List of invoice items
        """
        query = '''
            SELECT
                ii.*,
                m.batch_number,
                m.quantity as current_stock
            FROM invoice_items ii
            LEFT JOIN medicines m ON ii.medicine_id = m.id
            WHERE ii.invoice_id = ?
        '''
        return self.db.execute_query(query, (invoice_id,))

    def get_returned_quantities(self, invoice_id: int) -> Dict[int, int]:
        """
        Get already returned quantities for an invoice.

        Args:
            invoice_id: Invoice ID

        Returns:
            Dictionary mapping medicine_id to returned quantity
        """
        query = '''
            SELECT medicine_id, SUM(quantity) as total_returned
            FROM medicine_returns
            WHERE invoice_id = ?
            GROUP BY medicine_id
        '''
        results = self.db.execute_query(query, (invoice_id,))
        return {row['medicine_id']: row['total_returned'] for row in results}