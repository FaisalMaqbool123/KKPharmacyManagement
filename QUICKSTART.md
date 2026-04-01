# Quick Start Guide

## For Users (Windows)

### 1. Run the Application
- Double-click `KKPharmacy.exe`
- Enter license key when prompted
- Start managing your pharmacy!

### 2. First-Time Setup
1. Go to **Settings** (⚙️ in sidebar)
2. Update pharmacy information:
   - Pharmacy Name
   - Phone Number
   - Address
   - Low Stock Threshold
3. Click **Save Settings**

### 3. Add Your First Medicine
1. Click **Inventory** (💊 in sidebar)
2. Click **+ Add Medicine**
3. Fill in details:
   - Name: e.g., "Paracetamol 500mg"
   - Company: e.g., "PharmaCorp"
   - Type: Select from dropdown (Tablet, Capsule, etc.)
   - Batch: e.g., "BATCH001"
   - Purchase Price: Rs. 50
   - Sale Price: Rs. 80
   - Quantity: 100
   - Purchase Date: Select date
   - Expiry Date: Select date
4. Click **Save**

### 4. Make Your First Sale
1. Click **Billing / POS** (🛒 in sidebar)
2. Type medicine name in search box
3. Click product from results or double-click
4. Product added to cart
5. Adjust quantity with +/- buttons
6. (Optional) Add discount:
   - Choose Percentage or Fixed
   - Enter discount value
7. Click **Complete Sale**
8. Invoice PDF opens automatically!

### 5. View Reports
1. Click **Reports** (📈 in sidebar)
2. **Sales Reports** tab:
   - Select date range
   - Click **Generate Report**
3. **Inventory Reports** tab:
   - Choose report type (Low Stock, Expiring, Expired)
   - View detailed tables

### 6. Create Backup
1. Click **Settings** (⚙️)
2. Under "Database Management"
3. Click **Create Backup**
4. Choose location and save

---

## For Developers

### Quick Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python main.py

# Use developer key for testing
License Key: KKP-2026-DEV-MASTER-OVERRIDE
```

### Quick Build
```bash
# Simple build
python build_simple.py

# Secure build (recommended)
python build_secure.py

# Generate license keys
python generate_license.py
```

### Project Structure
```
pharmacy_management/
├── main.py              # Entry point
├── database/            # Database layer
├── services/            # Business logic
├── security/            # License system
├── ui/                  # User interface
│   ├── pages/          # Application pages
│   └── styles.py       # Dark theme
├── utils/              # Utilities (PDF generator)
├── build_simple.py     # Basic build script
└── build_secure.py     # Secure build with obfuscation
```

### Key Features at a Glance

✅ **Inventory Management**
- Add, edit, delete medicines
- Real-time search and filtering
- Expiry tracking (red for expired, yellow for expiring soon)
- Low stock alerts

✅ **POS Billing**
- Live product search
- Shopping cart
- Percentage/fixed discount
- Auto stock deduction
- PDF invoice generation

✅ **Reports**
- Daily/monthly sales
- Low stock items
- Expiring medicines
- Sales by medicine type

✅ **Security**
- Machine-bound licenses
- AES encryption
- Hardware fingerprinting
- Date tampering detection

✅ **UI/UX**
- Modern dark theme
- Responsive design
- Smooth animations
- Professional dashboard

### Common Tasks

**Generate License Key**:
```bash
python generate_license.py
```

**Test Without License**:
Use developer override key: `KKP-2026-DEV-MASTER-OVERRIDE`

**Build for Production**:
```bash
python build_secure.py
# Output: dist_final/KKPharmacy.exe
```

**Database Location**:
- Development: `pharmacy.db` (same folder)
- Production: Same folder as .exe

**License File Location**:
```
C:\ProgramData\KKPharmacy\license.dat
```

### Tips

💡 **Search Tips**:
- Search by medicine name, company, batch, or type
- Filters update results in real-time

💡 **Discount Calculation**:
- Percentage: Applied on subtotal
- Fixed: Deducted from subtotal

💡 **Expiry Colors**:
- 🔴 Red = Expired
- 🟡 Yellow = Expiring within 30 days
- ⚪ White = Normal

💡 **Keyboard Shortcuts**:
- Enter = Confirm/Save
- Esc = Cancel/Close

### Troubleshooting

❓ **License activation fails**
- Check system date/time
- Verify license key format
- Use developer key for testing

❓ **PDF not opening**
- Check `invoices/` folder exists
- Verify write permissions
- Check default PDF viewer

❓ **Database error**
- Check file permissions
- Verify SQLite installation
- Create backup before restore

### Support

📧 Email: support@kkpharmacy.com
📖 Full docs: README.md
🔧 Setup guide: SETUP_GUIDE.md

---

**Ready to start? Run `python main.py` or double-click `KKPharmacy.exe`!**