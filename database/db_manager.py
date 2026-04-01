"""
Database Manager Module
Handles SQLite database initialization, connection, and schema management.

Local-only version (SQLite).
"""

import sqlite3
from pathlib import Path
from typing import Optional, List, Dict, Any


class DatabaseManager:
    """Manages local SQLite database connections and operations."""

    def __init__(self, db_path: str = "pharmacy.db", mode: str = "local"):
        """
        Initialize database manager.

        Args:
            db_path: Path to SQLite database file
            mode: Kept for backward compatibility; only 'local' is supported.
        """
        self.db_path = db_path
        self.mode = "local"  # force local-only
        self.local_connection: Optional[sqlite3.Connection] = None

        # Log database path for debugging
        print(f"Database Manager initializing with path: {self.db_path}")
        print(f"Absolute path: {Path(self.db_path).absolute()}")
        
        self._initialize_database()

    def _get_local_connection(self) -> sqlite3.Connection:
        """Get or create local SQLite database connection."""
        if self.local_connection is None:
            self.local_connection = sqlite3.connect(self.db_path, check_same_thread=False)
            self.local_connection.row_factory = sqlite3.Row
        return self.local_connection

    def _get_connection(self) -> sqlite3.Connection:
        """Get the SQLite connection (local-only)."""
        return self._get_local_connection()

    def _initialize_database(self) -> None:
        """Create database tables if they don't exist."""
        conn = self._get_local_connection()
        cursor = conn.cursor()
        self._create_tables(cursor)
        conn.commit()

    def _create_tables(self, cursor: sqlite3.Cursor) -> None:
        """Create database tables."""

        # Users table - for role-based access control
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                role TEXT NOT NULL CHECK(role IN ('SUPERUSER', 'ADMIN', 'USER')),
                is_active INTEGER NOT NULL DEFAULT 1,
                created_by INTEGER,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                last_login TEXT,
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
            """
        )

        # Audit logs table - for tracking user actions
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                action TEXT NOT NULL,
                details TEXT,
                ip_address TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
            """
        )

        # Medicines table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS medicines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                company_name TEXT NOT NULL,
                medicine_type TEXT NOT NULL,
                batch_number TEXT NOT NULL UNIQUE,
                purchase_price REAL NOT NULL,
                sale_price REAL NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 0,
                purchase_date TEXT NOT NULL,
                expiry_date TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Invoices table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT NOT NULL UNIQUE,
                invoice_date TEXT NOT NULL,
                subtotal REAL NOT NULL,
                discount_type TEXT NOT NULL,
                discount_value REAL NOT NULL DEFAULT 0,
                discount_amount REAL NOT NULL DEFAULT 0,
                grand_total REAL NOT NULL,
                created_by INTEGER,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
            """
        )

        # Invoice items table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS invoice_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER NOT NULL,
                medicine_id INTEGER NOT NULL,
                medicine_name TEXT NOT NULL,
                medicine_type TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL,
                total REAL NOT NULL,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE,
                FOREIGN KEY (medicine_id) REFERENCES medicines(id)
            )
            """
        )

        # Returns table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS medicine_returns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id INTEGER,
                medicine_id INTEGER NOT NULL,
                medicine_name TEXT NOT NULL,
                batch_number TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                return_price REAL NOT NULL,
                total_amount REAL NOT NULL,
                return_reason TEXT,
                return_date TEXT NOT NULL,
                created_by INTEGER,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (invoice_id) REFERENCES invoices(id),
                FOREIGN KEY (medicine_id) REFERENCES medicines(id),
                FOREIGN KEY (created_by) REFERENCES users(id)
            )
            """
        )

        # Settings table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pharmacy_name TEXT NOT NULL DEFAULT 'KK Pharmacy',
                phone TEXT NOT NULL DEFAULT '0300-1234567',
                address TEXT NOT NULL DEFAULT 'Main Street, City',
                low_stock_threshold INTEGER NOT NULL DEFAULT 10,
                admin_password TEXT NOT NULL DEFAULT 'admin123',
                user_password TEXT NOT NULL DEFAULT 'user123',
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Ensure password columns exist (for older DBs)
        cursor.execute("PRAGMA table_info(settings)")
        pragma_result = cursor.fetchall()
        columns = [col[1] for col in pragma_result]
        if "admin_password" not in columns:
            cursor.execute(
                'ALTER TABLE settings ADD COLUMN admin_password TEXT NOT NULL DEFAULT "admin123"'
            )
        if "user_password" not in columns:
            cursor.execute(
                'ALTER TABLE settings ADD COLUMN user_password TEXT NOT NULL DEFAULT "user123"'
            )

        # Ensure created_by column exists in invoices table (for older DBs)
        cursor.execute("PRAGMA table_info(invoices)")
        invoice_columns = cursor.fetchall()
        invoice_column_names = [col[1] for col in invoice_columns]
        if "created_by" not in invoice_column_names:
            cursor.execute('ALTER TABLE invoices ADD COLUMN created_by INTEGER')

        # Insert default settings if not exists
        cursor.execute("SELECT COUNT(*) FROM settings")
        count = cursor.fetchone()[0]
        if count == 0:
            cursor.execute(
                """
                INSERT INTO settings (pharmacy_name, phone, address, low_stock_threshold, admin_password, user_password)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ("KK Pharmacy", "0300-1234567", "Main Street, City", 10, "admin123", "user123"),
            )

        # Create default SUPERUSER if no users exist
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]
        if user_count == 0:
            import hashlib
            # Create default superuser with password 'super123'
            password_hash = hashlib.sha256('super123'.encode()).hexdigest()
            cursor.execute(
                """
                INSERT INTO users (username, password, full_name, email, role, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                ('superuser', password_hash, 'Super Administrator', 'admin@kkpharmacy.com', 'SUPERUSER', 1)
            )
            # Create default admin with password 'admin123'
            admin_password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
            cursor.execute(
                """
                INSERT INTO users (username, password, full_name, email, role, is_active, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                ('admin', admin_password_hash, 'Pharmacy Admin', 'pharmacyadmin@kkpharmacy.com', 'ADMIN', 1, 1)
            )
            # Create default user with password 'user123'
            user_password_hash = hashlib.sha256('user123'.encode()).hexdigest()
            cursor.execute(
                """
                INSERT INTO users (username, password, full_name, email, role, is_active, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                ('staff', user_password_hash, 'Staff Member', 'staff@kkpharmacy.com', 'USER', 1, 2)
            )

    def execute_query(self, query: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """Execute SELECT query and return results as list of dicts."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(query, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows] if rows else []

    def execute_update(self, query: str, params: tuple = ()) -> int:
        """Execute INSERT, UPDATE, or DELETE query."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return cursor.lastrowid if query.strip().upper().startswith("INSERT") else cursor.rowcount
        except sqlite3.Error as e:
            print(f"Database error in execute_update: {e}")
            print(f"Query: {query}")
            print(f"Params: {params}")
            raise

    def execute_many(self, query: str, params_list: List[tuple]) -> None:
        """Execute query with multiple parameter sets."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.executemany(query, params_list)
        conn.commit()

    # Backward-compatible no-op cloud methods
    def sync_from_cloud(self) -> bool:
        return False

    def sync_to_cloud_full(self) -> bool:
        return False

    def backup_database(self, backup_path: str) -> bool:
        """Create database backup."""
        try:
            conn = self._get_connection()
            backup_conn = sqlite3.connect(backup_path)
            conn.backup(backup_conn)
            backup_conn.close()
            return True
        except Exception as e:
            print(f"Backup failed: {e}")
            return False

    def restore_database(self, backup_path: str) -> bool:
        """Restore database from backup."""
        try:
            if not Path(backup_path).exists():
                return False

            if self.local_connection:
                self.local_connection.close()
                self.local_connection = None

            backup_conn = sqlite3.connect(backup_path)
            conn = sqlite3.connect(self.db_path)
            backup_conn.backup(conn)
            backup_conn.close()
            conn.close()
            return True
        except Exception as e:
            print(f"Restore failed: {e}")
            return False

    def close(self) -> None:
        """Close database connection."""
        if self.local_connection:
            self.local_connection.close()
            self.local_connection = None
