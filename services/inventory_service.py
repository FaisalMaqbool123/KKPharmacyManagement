"""
Inventory Service Module
Handles medicine inventory operations.
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from database.db_manager import DatabaseManager


class InventoryService:
    """Service for managing medicine inventory."""

    def __init__(self, db_manager: DatabaseManager):
        """
        Initialize inventory service.

        Args:
            db_manager: Database manager instance
        """
        self.db = db_manager

    def add_medicine(self, medicine_data: Dict[str, Any]) -> bool:
        """
        Add new medicine to inventory.

        Args:
            medicine_data: Dictionary containing medicine details

        Returns:
            True if successful, False otherwise
        """
        try:
            query = '''
                INSERT INTO medicines (name, company_name, medicine_type, batch_number,
                                     purchase_price, sale_price, quantity, purchase_date, expiry_date)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            '''
            params = (
                medicine_data['name'],
                medicine_data['company_name'],
                medicine_data['medicine_type'],
                medicine_data['batch_number'],
                medicine_data['purchase_price'],
                medicine_data['sale_price'],
                medicine_data['quantity'],
                medicine_data['purchase_date'],
                medicine_data['expiry_date']
            )
            self.db.execute_update(query, params)
            return True
        except Exception as e:
            print(f"Error adding medicine: {e}")
            return False

    def update_medicine(self, medicine_id: int, medicine_data: Dict[str, Any]) -> bool:
        """
        Update existing medicine.

        Args:
            medicine_id: Medicine ID
            medicine_data: Dictionary containing updated medicine details

        Returns:
            True if successful, False otherwise
        """
        try:
            query = '''
                UPDATE medicines
                SET name = ?, company_name = ?, medicine_type = ?, batch_number = ?,
                    purchase_price = ?, sale_price = ?, quantity = ?,
                    purchase_date = ?, expiry_date = ?
                WHERE id = ?
            '''
            params = (
                medicine_data['name'],
                medicine_data['company_name'],
                medicine_data['medicine_type'],
                medicine_data['batch_number'],
                medicine_data['purchase_price'],
                medicine_data['sale_price'],
                medicine_data['quantity'],
                medicine_data['purchase_date'],
                medicine_data['expiry_date'],
                medicine_id
            )
            self.db.execute_update(query, params)
            return True
        except Exception as e:
            print(f"Error updating medicine: {e}")
            return False

    def delete_medicine(self, medicine_id: int) -> bool:
        """
        Delete medicine from inventory.

        Args:
            medicine_id: Medicine ID

        Returns:
            True if successful, False otherwise
        """
        try:
            query = 'DELETE FROM medicines WHERE id = ?'
            self.db.execute_update(query, (medicine_id,))
            return True
        except Exception as e:
            print(f"Error deleting medicine: {e}")
            return False

    def get_medicine_by_id(self, medicine_id: int) -> Optional[Dict[str, Any]]:
        """
        Get medicine by ID.

        Args:
            medicine_id: Medicine ID

        Returns:
            Medicine dictionary or None
        """
        query = 'SELECT * FROM medicines WHERE id = ?'
        results = self.db.execute_query(query, (medicine_id,))
        return results[0] if results else None

    def get_all_medicines(self) -> List[Dict[str, Any]]:
        """
        Get all medicines.

        Returns:
            List of medicine dictionaries
        """
        query = 'SELECT * FROM medicines ORDER BY created_at DESC'
        return self.db.execute_query(query)

    def get_all_medicines_alphabetically(self, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get all medicines sorted alphabetically by name.
        Only returns medicines with stock > 0.

        Args:
            limit: Maximum number of medicines to return (default: 50)

        Returns:
            List of medicine dictionaries sorted by name
        """
        query = '''
            SELECT * FROM medicines 
            WHERE quantity > 0 
            ORDER BY name ASC 
            LIMIT ?
        '''
        return self.db.execute_query(query, (limit,))

    def search_medicines(self, search_term: str, company: str = "", medicine_type: str = "") -> List[Dict[str, Any]]:
        """
        Search medicines with filters.

        Args:
            search_term: Search term for name, batch, or company
            company: Filter by company name
            medicine_type: Filter by medicine type

        Returns:
            List of matching medicines
        """
        query = '''
            SELECT * FROM medicines
            WHERE (name LIKE ? OR batch_number LIKE ? OR company_name LIKE ? OR medicine_type LIKE ?)
        '''
        params = [f'%{search_term}%'] * 4

        if company:
            query += ' AND company_name = ?'
            params.append(company)

        if medicine_type:
            query += ' AND medicine_type = ?'
            params.append(medicine_type)

        query += ' ORDER BY name ASC'
        return self.db.execute_query(query, tuple(params))

    def get_low_stock_medicines(self, threshold: int) -> List[Dict[str, Any]]:
        """
        Get medicines below stock threshold.

        Args:
            threshold: Stock threshold value

        Returns:
            List of low stock medicines
        """
        query = 'SELECT * FROM medicines WHERE quantity < ? ORDER BY quantity ASC'
        return self.db.execute_query(query, (threshold,))

    def get_expiring_medicines(self, days: int = 30) -> List[Dict[str, Any]]:
        """
        Get medicines expiring within specified days.

        Args:
            days: Number of days to check

        Returns:
            List of expiring medicines
        """
        threshold_date = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')
        current_date = datetime.now().strftime('%Y-%m-%d')

        query = '''
            SELECT * FROM medicines
            WHERE expiry_date <= ? AND expiry_date >= ?
            ORDER BY expiry_date ASC
        '''
        return self.db.execute_query(query, (threshold_date, current_date))

    def get_expired_medicines(self) -> List[Dict[str, Any]]:
        """
        Get expired medicines.

        Returns:
            List of expired medicines
        """
        current_date = datetime.now().strftime('%Y-%m-%d')
        query = 'SELECT * FROM medicines WHERE expiry_date < ? ORDER BY expiry_date DESC'
        return self.db.execute_query(query, (current_date,))

    def update_stock(self, medicine_id: int, quantity_change: int) -> bool:
        """
        Update medicine stock quantity.

        Args:
            medicine_id: Medicine ID
            quantity_change: Quantity to add (positive) or remove (negative)

        Returns:
            True if successful, False otherwise
        """
        try:
            query = 'UPDATE medicines SET quantity = quantity + ? WHERE id = ?'
            self.db.execute_update(query, (quantity_change, medicine_id))
            return True
        except Exception as e:
            print(f"Error updating stock: {e}")
            return False

    def check_stock_availability(self, medicine_id: int, required_quantity: int) -> bool:
        """
        Check if sufficient stock is available.

        Args:
            medicine_id: Medicine ID
            required_quantity: Required quantity

        Returns:
            True if available, False otherwise
        """
        medicine = self.get_medicine_by_id(medicine_id)
        if medicine:
            return medicine['quantity'] >= required_quantity
        return False

    def get_companies(self) -> List[str]:
        """
        Get list of unique company names.

        Returns:
            List of company names
        """
        query = 'SELECT DISTINCT company_name FROM medicines ORDER BY company_name ASC'
        results = self.db.execute_query(query)
        return [row['company_name'] for row in results]

    def get_medicine_types(self) -> List[str]:
        """
        Get list of medicine types used in inventory.

        Returns:
            List of medicine types
        """
        query = 'SELECT DISTINCT medicine_type FROM medicines ORDER BY medicine_type ASC'
        results = self.db.execute_query(query)
        return [row['medicine_type'] for row in results]

    def get_total_medicines_count(self) -> int:
        """
        Get total count of medicines in inventory.

        Returns:
            Total medicine count
        """
        query = 'SELECT COUNT(*) as count FROM medicines'
        result = self.db.execute_query(query)
        return result[0]['count'] if result else 0