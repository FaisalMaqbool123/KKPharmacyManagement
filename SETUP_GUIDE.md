# KK Pharmacy Management System - Setup Guide

## For Clients/End Users

### System Requirements
- Windows 10 or Windows 11
- 4 GB RAM minimum (8 GB recommended)
- 500 **MB** free disk space
- Display resolution: 1366x768 or higher

### Installation Steps

1. **Extract the Application**
   - Extract `KKPharmacy.exe` to a folder on your computer
   - Recommended location: `C:\Program Files\KKPharmacy\`

2. **First Launch**
   - Double-click `KKPharmacy.exe`
   - The license activation window will appear

3. **License Activation**
   - Note your **Machine ID** displayed in the activation window
   - Share this Machine ID with your software provider
   - Enter the license key provided by your vendor
   - Click "Activate License"

4. **License Key Format**
   - 1 Year: `KKP-2026-XXXX-1YR`
   - Lifetime: `KKP-2026-XXXX-LIFETIME`

5. **Start Using**
   - After successful activation, the main application will open
   - Default pharmacy settings can be changed in Settings page

### Important Notes

⚠️ **License Binding**
- Your license is bound to this specific computer
- Changing hardware may require re-activation
- Contact support for hardware changes

⚠️ **Data Backup**
- Regular backups are recommended
- Use Settings → Database Management → Create Backup
- Store backups in a safe location

⚠️ **System Date**
- Do not change system date backward
- This will trigger security warnings

---

## For Developers/Administrators

### Development Environment Setup

1. **Install Python 3.10+**
   ```bash
   python --version  # Should be 3.10 or higher
   ```

2. **Clone/Extract Project**
   ```bash
   cd pharmacy_management
   ```

3. **Create Virtual Environment** (Optional but recommended)
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   ```

4. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run in Development Mode**
   ```bash
   python main.py
   ```

### Generating License Keys

Use the provided license generator:

```bash
python generate_license.py
```

**Developer Override Key**: `KKP-2026-DEV-MASTER-OVERRIDE`
- Use this for development and testing
- Bypasses machine binding
- Never distribute to clients

### Building Executable

#### Option 1: Simple Build (No Obfuscation)
```bash
python build_simple.py
```
- Output: `dist/KKPharmacy.exe`
- Faster build time
- Source code accessible via decompilation

#### Option 2: Secure Build (With Obfuscation) ⭐ Recommended
```bash
python build_secure.py
```
- Output: `dist_final/KKPharmacy.exe`
- Code obfuscated with PyArmor
- Source code protected
- Commercial-grade security

### Distribution Checklist

Before distributing to clients:

- [ ] Build using `build_secure.py`
- [ ] Test the executable on a clean Windows machine
- [ ] Generate license keys for clients
- [ ] Prepare user documentation
- [ ] Include support contact information
- [ ] Test license activation flow
- [ ] Verify PDF invoice generation works
- [ ] Test database backup/restore
- [ ] Confirm expiry alerts are working

### Database Management

**Location**: `pharmacy.db` (same folder as executable)

**Structure**:
- `medicines` - Inventory data
- `invoices` - Sales records
- `invoice_items` - Invoice line items
- `settings` - Application configuration

**Backup Strategy**:
- Built-in backup/restore via Settings page
- Backups stored in `backups/` folder
- Format: SQLite database file (.db)

### License Data Storage

**Location**: `C:\ProgramData\KKPharmacy\license.dat`

**Security**:
- AES-256 encrypted
- Machine fingerprint bound
- Tamper-proof
- Auto-created on first activation

**Manual License Revocation**:
Delete the license file to reset activation:
```
C:\ProgramData\KKPharmacy\license.dat
```

### Customization

#### Changing Colors
Edit `ui/styles.py` - modify hex color codes:
- `#89b4fa` - Primary blue
- `#a6e3a1` - Success green
- `#f38ba8` - Danger red
- `#f9e2af` - Warning yellow

#### Adding Medicine Types
Edit `ui/pages/inventory_page.py`:
```python
MEDICINE_TYPES = ["Tablet", "Capsule", "Syrup", ...]  # Add more types
```

#### Changing Low Stock Threshold
Default is 10 units. Users can change via Settings page.

#### Invoice PDF Customization
Edit `utils/pdf_generator.py` to modify:
- Layout and styling
- Logo/header
- Footer text
- Colors and fonts

### Troubleshooting

**Build Issues**:
```bash
# Reinstall dependencies
pip install --upgrade -r requirements.txt

# Clear PyInstaller cache
pyinstaller --clean

# Clear PyArmor cache
rm -rf dist_obfuscated/
```

**License Issues**:
- Check Machine ID generation in `security/license_manager.py`
- Verify encryption key derivation
- Test with developer override key

**Database Issues**:
- Check write permissions
- Verify SQLite installation
- Test schema creation manually

**PDF Issues**:
- Verify reportlab installation
- Check `invoices/` folder permissions
- Test with sample data

### API Documentation

Key service methods:

**InventoryService**:
- `add_medicine(data)` - Add new medicine
- `update_medicine(id, data)` - Update medicine
- `get_low_stock_medicines(threshold)` - Get low stock items
- `get_expiring_medicines(days)` - Get medicines expiring soon

**BillingService**:
- `create_invoice(items, discount_type, value)` - Create sale
- `calculate_totals(items, discount_type, value)` - Calculate totals
- `get_daily_sales(date)` - Get sales for date

**SettingsService**:
- `get_settings()` - Get pharmacy settings
- `update_settings(data)` - Update settings
- `backup_database(path)` - Create backup
- `restore_database(path)` - Restore backup

### Security Best Practices

1. **Never commit license keys to version control**
2. **Keep developer override key confidential**
3. **Use secure build for client distribution**
4. **Implement proper error handling**
5. **Test on isolated machine before distribution**
6. **Maintain license key registry**
7. **Provide support for re-activation**

### Support

For technical issues:
- Check README.md for detailed documentation
- Review error logs
- Test with developer override key
- Contact: support@kkpharmacy.com

---

**Version**: 1.0.0
**Last Updated**: March 2026