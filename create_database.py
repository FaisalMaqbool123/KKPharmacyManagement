"""
Database Template Creator
Creates a fresh database template for distribution.
"""

import sqlite3
import hashlib
from datetime import datetime
import os
import sys


def create_database(db_path):
    """Create a fresh database with all tables and default data."""
    
    # Remove existing file if present
    if os.path.exists(db_path):
        os.remove(db_path)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create all tables
    cursor.executescript('''
    -- Users table
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        full_name TEXT NOT NULL,
        email TEXT,
        phone TEXT,
        role TEXT DEFAULT 'USER',
        is_active INTEGER DEFAULT 1,
        created_by INTEGER,
        created_at TEXT,
        updated_at TEXT,
        last_login TEXT
    );

    -- Medicines table
    CREATE TABLE IF NOT EXISTS medicines (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        company_name TEXT,
        medicine_type TEXT,
        batch_number TEXT,
        quantity INTEGER DEFAULT 0,
        purchase_price REAL DEFAULT 0,
        sale_price REAL DEFAULT 0,
        purchase_date TEXT,
        expiry_date TEXT,
        created_at TEXT,
        updated_at TEXT
    );

    -- Invoices table
    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_number TEXT UNIQUE NOT NULL,
        invoice_date TEXT NOT NULL,
        subtotal REAL DEFAULT 0,
        discount_type TEXT DEFAULT 'none',
        discount_value REAL DEFAULT 0,
        discount_amount REAL DEFAULT 0,
        grand_total REAL DEFAULT 0,
        payment_method TEXT DEFAULT 'cash',
        created_by INTEGER,
        created_at TEXT
    );

    -- Invoice items table
    CREATE TABLE IF NOT EXISTS invoice_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice_id INTEGER NOT NULL,
        medicine_id INTEGER NOT NULL,
        medicine_name TEXT,
        medicine_type TEXT,
        quantity INTEGER NOT NULL,
        price REAL NOT NULL,
        total REAL NOT NULL,
        FOREIGN KEY (invoice_id) REFERENCES invoices(id),
        FOREIGN KEY (medicine_id) REFERENCES medicines(id)
    );

    -- Returns table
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
        created_at TEXT,
        FOREIGN KEY (invoice_id) REFERENCES invoices(id),
        FOREIGN KEY (medicine_id) REFERENCES medicines(id)
    );

    -- Settings table
    CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        pharmacy_name TEXT DEFAULT 'KK Pharmacy',
        phone TEXT DEFAULT '0300-1234567',
        address TEXT DEFAULT 'Main Street, City',
        low_stock_threshold INTEGER DEFAULT 10,
        admin_password TEXT DEFAULT 'admin123',
        user_password TEXT DEFAULT 'user123',
        updated_at TEXT
    );

    -- Audit logs table
    CREATE TABLE IF NOT EXISTS audit_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        username TEXT,
        action TEXT NOT NULL,
        details TEXT,
        created_at TEXT
    );

    -- License table
    CREATE TABLE IF NOT EXISTS license (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        license_key TEXT UNIQUE,
        activated_at TEXT,
        expires_at TEXT,
        machine_id TEXT,
        is_active INTEGER DEFAULT 0
    );
    ''')
    
    now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    # Create default admin user (password: admin123)
    password_hash = hashlib.sha256('admin123'.encode()).hexdigest()
    cursor.execute('''
        INSERT OR IGNORE INTO users (username, password, full_name, email, role, is_active, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', ('admin', password_hash, 'Administrator', 'admin@kkpharmacy.com', 'ADMIN', 1, now, now))
    
    # Create default settings (low_stock_threshold = 2)
    cursor.execute('''
        INSERT OR IGNORE INTO settings (id, pharmacy_name, phone, address, low_stock_threshold, updated_at)
        VALUES (1, ?, ?, ?, ?, ?)
    ''', ('KK Pharmacy', '0300-1234567', 'Main Street, City', 2, now))
    
    conn.commit()
    conn.close()
    
    print(f"Database created successfully: {db_path}")
    return True


if __name__ == "__main__":
    # Get output path from command line or use default
    if len(sys.argv) > 1:
        db_path = sys.argv[1]
    else:
        db_path = "pharmacy_template.db"
    
    create_database(db_path)
