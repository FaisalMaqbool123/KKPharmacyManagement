# KK Pharmacy Management System

A modern, production-ready desktop application for pharmacy management built with Python 3.10+ and PyQt6.

## Features

### Core Functionality
- **Dashboard**: Real-time overview of sales, inventory, and alerts
- **Inventory Management**: Complete CRUD operations for medicines with:
  - Medicine types (Tablet, Capsule, Syrup, Injection, Vaccine, Cream, Drops, Inhaler, Other)
  - Batch tracking and expiry management
  - Real-time search and filtering
  - Low stock alerts
  - Expiry warnings (30 days) and expired items highlighting
- **POS Billing**: Professional point-of-sale interface with:
  - Live product search
  - Shopping cart management
  - Percentage and fixed discount support
  - Stock validation
  - Automatic invoice generation with PDF
- **Reports & Analytics**:
  - Daily and monthly sales reports
  - Low stock reports
  - Expiry reports
  - Sales by medicine type
  - Comprehensive financial summaries
- **Settings**: Pharmacy configuration and database backup/restore

### Security Features
- Machine-bound license system with hardware fingerprinting
- AES encryption for license data
- Date rollback detection
- Developer override key for administrative access
- License format: `KKP-2026-XXXX-1YR` or `KKP-2026-XXXX-LIFETIME`

### UI/UX
- Modern dark theme with Catppuccin-inspired colors
- Responsive sidebar navigation
- Smooth animations and transitions
- Professional dashboard cards
- Styled tables with hover effects
- Color-coded alerts (red for expired, yellow for expiring soon)

## Installation

### Prerequisites
- Python 3.10 or higher
- Windows OS (tested on Windows 10/11)

### Development Setup

1. **Clone or extract the project**:
```bash
cd pharmacy_management
```

2. **Create virtual environment** (recommended):
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Run the application**:
```bash
python main.py
```

## Project Structure

```
pharmacy_management/
├── database/
│   ├── __init__.py
│   └── db_manager.py          # SQLite database manager
├── services/
│   ├── __init__.py
│   ├── inventory_service.py   # Inventory business logic
│   ├── billing_service.py     # Billing and invoice logic
│   └── settings_service.py    # Settings management
├── security/
│   ├── __init__.py
│   └── license_manager.py     # License validation and encryption
├── ui/
│   ├── __init__.py
│   ├── styles.py              # Dark theme stylesheet
│   ├── main_window.py         # Main application window
│   ├── license_window.py      # License activation dialog
│   ├── pages/
│   │   ├── __init__.py
│   │   ├── dashboard_page.py  # Dashboard with statistics
│   │   ├── inventory_page.py  # Inventory management
│   │   ├── billing_page.py    # POS billing interface
│   │   ├── reports_page.py    # Reports and analytics
│   │   └── settings_page.py   # Application settings
│   └── components/
│       └── __init__.py
├── utils/
│   ├── __init__.py
│   └── pdf_generator.py       # Invoice PDF generation
├── assets/
│   ├── icons/
│   └── images/
├── invoices/                  # Generated PDF invoices
├── backups/                   # Database backups
├── main.py                    # Application entry point
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## Database Schema

### Medicines Table
- `id`: Primary key
- `name`: Medicine name
- `company_name`: Manufacturing company
- `medicine_type`: Type dropdown (Tablet, Capsule, etc.)
- `batch_number`: Unique batch identifier
- `purchase_price`: Purchase cost
- `sale_price`: Selling price
- `quantity`: Stock quantity
- `purchase_date`: Date of purchase
- `expiry_date`: Expiration date
- `created_at`: Timestamp

### Invoices Table
- `id`: Primary key
- `invoice_number`: Auto-generated (INV-YYYYMMDD-XXXX)
- `invoice_date`: Transaction date and time
- `subtotal`: Sum of all items
- `discount_type`: 'percentage' or 'fixed'
- `discount_value`: Discount amount/percentage
- `discount_amount`: Calculated discount
- `grand_total`: Final amount
- `created_at`: Timestamp

### Invoice Items Table
- Links invoices to medicines with quantity and pricing

### Settings Table
- Pharmacy name, phone, address
- Low stock threshold (default: 10)

## Building for Production

### Method 1: PyInstaller Only

Create a standalone executable:

```bash
pyinstaller --onefile --windowed --name "KKPharmacy" --icon=assets/icon.ico main.py
```

The executable will be in the `dist/` folder.

### Method 2: PyInstaller + PyArmor (Recommended)

For code obfuscation and protection:

1. **Create PyArmor build script** (`build_secure.py`):
```python
import os
import subprocess
from pathlib import Path

def build_secure():
    print("Step 1: Obfuscating code with PyArmor...")
    subprocess.run([
        "pyarmor", "gen", "-O", "dist_obfuscated",
        "-r", "--platform", "windows.x86_64",
        "main.py"
    ])

    print("Step 2: Building executable with PyInstaller...")
    subprocess.run([
        "pyinstaller",
        "--onefile",
        "--windowed",
        "--name", "KKPharmacy",
        "--distpath", "dist_final",
        "--workpath", "build_temp",
        "dist_obfuscated/main.py"
    ])

    print("Build complete! Executable: dist_final/KKPharmacy.exe")

if __name__ == "__main__":
    build_secure()
```

2. **Run the build script**:
```bash
python build_secure.py
```

## License Activation

### First Launch
On first launch, the application will show a license activation window requiring:
- Machine ID (automatically displayed)
- Valid license key

### License Key Format
- **1 Year**: `KKP-2026-ABCD-1YR`
- **Lifetime**: `KKP-2026-ABCD-LIFETIME`
- **Developer Override**: `KKP-2026-DEV-MASTER-OVERRIDE`

### License Storage
License data is encrypted with AES and stored in:
```
C:\ProgramData\KKPharmacy\license.dat
```

### Machine Binding
Licenses are bound to:
- CPU ID
- MAC Address
- Disk Serial Number

### Security Features
- Date rollback detection
- Tampering prevention
- Machine fingerprint validation on every startup

## Usage Guide

### Adding Medicines
1. Navigate to **Inventory** page
2. Click **+ Add Medicine**
3. Fill in all required fields:
   - Name, Company, Type (dropdown)
   - Batch number (must be unique)
   - Purchase price and sale price
   - Quantity
   - Purchase date and expiry date
4. Click **Save**

### Creating Sales/Invoices
1. Navigate to **Billing / POS** page
2. Search for products using the search box
3. Select product and click **Add to Cart** (or double-click)
4. Adjust quantities using +/- buttons
5. Apply discount (percentage or fixed)
6. Click **Complete Sale**
7. Invoice PDF will be generated and opened automatically

### Viewing Reports
1. Navigate to **Reports** page
2. Select report type:
   - **Sales Reports**: Choose date range and generate
   - **Inventory Reports**: Select Low Stock, Expiring, or Expired
3. View detailed tables and summaries

### Backup & Restore
1. Navigate to **Settings** page
2. **Create Backup**: Choose location and save
3. **Restore Backup**: Select backup file (warning: replaces all data)

## Discount Calculation

### Percentage Discount
```
Discount Amount = (Subtotal × Percentage) ÷ 100
Grand Total = Subtotal - Discount Amount
```

### Fixed Discount
```
Discount Amount = Fixed Value
Grand Total = Subtotal - Discount Amount
```

## Color Coding

- **Red**: Expired medicines
- **Yellow**: Medicines expiring within 30 days
- **White**: Normal stock
- **Cards**: Color-coded statistics (blue, green, orange, etc.)

## Troubleshooting

### License Issues
- Ensure you're using the correct machine
- Check system date/time settings
- Contact administrator for new license key

### Database Issues
- Create backup before any restore operation
- Database file: `pharmacy.db` in application directory
- Check file permissions

### PDF Generation Issues
- Ensure `invoices/` folder exists
- Check write permissions
- Verify reportlab installation

## Technical Stack

- **Language**: Python 3.10+
- **GUI Framework**: PyQt6
- **Database**: SQLite3
- **PDF Generation**: ReportLab
- **Encryption**: Cryptography (AES, PBKDF2)
- **Packaging**: PyInstaller
- **Obfuscation**: PyArmor

## Architecture

- **Clean Architecture**: Separated layers (UI, Services, Database)
- **Service Layer Pattern**: Business logic isolated from UI
- **Repository Pattern**: Database abstraction
- **Type Hints**: Full Python type annotations
- **Docstrings**: Comprehensive documentation

## Support

For issues, feature requests, or questions:
- Check this README first
- Review the code documentation
- Contact: support@kkpharmacy.com

## License

Proprietary software. All rights reserved.
© 2026 KK Pharmacy Management System

---

**Version**: 1.0.0
**Last Updated**: March 2026
**Developer**: KK Solutions