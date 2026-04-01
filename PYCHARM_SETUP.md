# PyCharm Setup Guide - KK Pharmacy Management System

## Quick Setup for PyCharm

This is a **Desktop GUI Application** (not a web server), so we'll configure PyCharm to run it as a Python application.

---

## Method 1: Automatic Setup (Recommended)

### Step 1: Open Project in PyCharm

1. Open PyCharm
2. Click **File → Open**
3. Navigate to: `/home/enigmatix/kk/pharmacy_management`
4. Click **OK**

### Step 2: Configure Python Interpreter

1. Go to **File → Settings** (or **PyCharm → Preferences** on Mac)
2. Navigate to **Project: pharmacy_management → Python Interpreter**
3. Click the **⚙️ gear icon** → **Add**
4. Select **Existing environment**
5. Browse to: `/home/enigmatix/kk/pharmacy_management/venv/bin/python3`
6. Click **OK**

### Step 3: Install Dependencies (if needed)

PyCharm should detect `requirements.txt` automatically.

If prompted:
- Click **Install requirements**

Or manually:
1. Open Terminal in PyCharm (bottom panel)
2. Run:
```bash
pip install -r requirements.txt
```

### Step 4: Run the Application

**Option A: Right-click Run**
1. In Project view, find `main.py`
2. Right-click on `main.py`
3. Click **Run 'main'**

**Option B: Create Run Configuration**
1. Click **Run → Edit Configurations**
2. Click **+** (Add New Configuration)
3. Select **Python**
4. Configure:
   - **Name**: KK Pharmacy App
   - **Script path**: `/home/enigmatix/kk/pharmacy_management/main.py`
   - **Working directory**: `/home/enigmatix/kk/pharmacy_management`
   - **Python interpreter**: Select the venv interpreter
5. Click **OK**
6. Click **Run** (▶️ button)

### Step 5: Enter License Key

When the application launches:
1. License activation window appears
2. Enter developer key: `KKP-2026-DEV-MASTER-OVERRIDE`
3. Click **Activate License**
4. Application opens! 🎉

---

## Method 2: Run from Terminal in PyCharm

### Step 1: Open Terminal in PyCharm

- Click **View → Tool Windows → Terminal**
- Or press **Alt+F12** (Windows/Linux) or **Option+F12** (Mac)

### Step 2: Activate Virtual Environment

The terminal should automatically activate the venv. If not:
```bash
source venv/bin/activate
```

### Step 3: Run Application

```bash
python3 main.py
```

### Step 4: Enter License Key

Enter: `KKP-2026-DEV-MASTER-OVERRIDE`

---

## Method 3: Debug Mode (for Development)

### Step 1: Set Breakpoints (Optional)

- Click in the gutter (left of line numbers) to set breakpoints
- Useful files to debug:
  - `main.py` - Application entry point
  - `ui/license_window.py` - License activation
  - `services/billing_service.py` - Billing logic

### Step 2: Run in Debug Mode

1. Click **Run → Debug 'main'**
2. Or press **Shift+F9**
3. Application launches with debugger attached

---

## Project Structure in PyCharm

```
pharmacy_management/
├── 📂 database/              ← Database layer
│   ├── db_manager.py        ← Open this for DB operations
│   └── __init__.py
├── 📂 services/              ← Business logic
│   ├── inventory_service.py ← Inventory operations
│   ├── billing_service.py   ← Billing operations
│   └── settings_service.py  ← Settings management
├── 📂 security/              ← License system
│   └── license_manager.py   ← License validation
├── 📂 ui/                    ← User interface
│   ├── main_window.py       ← Main window
│   ├── license_window.py    ← License dialog
│   ├── styles.py            ← Dark theme CSS
│   └── pages/               ← Application pages
│       ├── dashboard_page.py
│       ├── inventory_page.py
│       ├── billing_page.py
│       ├── reports_page.py
│       └── settings_page.py
├── 📂 utils/                 ← Utilities
│   └── pdf_generator.py     ← PDF invoice generator
├── 📄 main.py                ← **START HERE** ⭐
├── 📄 requirements.txt       ← Dependencies
└── 📄 *.md                   ← Documentation
```

---

## PyCharm Features to Use

### 1. Code Navigation

- **Ctrl+Click** (Cmd+Click on Mac) on any function/class to jump to definition
- **Ctrl+B** - Go to declaration
- **Ctrl+Alt+Left** - Navigate back
- **Shift+Shift** - Search everywhere

### 2. Run Multiple Configurations

Create different run configs for:
- **Main App**: Run `main.py`
- **Test Data**: Run `populate_test_data.py`
- **License Generator**: Run `generate_license.py`
- **Build**: Run `build_secure.py`

### 3. Database Viewer

PyCharm Professional has a built-in database viewer:
1. Click **View → Tool Windows → Database**
2. Click **+** → **Data Source → SQLite**
3. Browse to: `pharmacy.db`
4. View/edit data directly!

### 4. Version Control

If using Git:
1. Click **VCS → Enable Version Control Integration**
2. Select **Git**
3. Use `.gitignore` already provided

---

## Common PyCharm Issues & Solutions

### Issue 1: "No Python Interpreter"

**Solution:**
1. Go to **File → Settings → Project → Python Interpreter**
2. Click **⚙️ → Add**
3. Select **Existing environment**
4. Browse to: `venv/bin/python3`

### Issue 2: "Module not found" errors

**Solution:**
```bash
# In PyCharm terminal
pip install -r requirements.txt
```

Or right-click `requirements.txt` → **Install All Requirements**

### Issue 3: GUI doesn't appear

**Solution:**
- Check if X11 display is available (Linux)
- For remote servers: Enable X11 forwarding
- Or use PyCharm's remote development feature

### Issue 4: Import errors

**Solution:**
1. Right-click project root folder
2. Click **Mark Directory as → Sources Root**

### Issue 5: Database locked

**Solution:**
```bash
# Close all running instances
# Delete database and regenerate
rm pharmacy.db
python3 populate_test_data.py
```

---

## Quick Testing in PyCharm

### Test 1: Run Application
```bash
# In PyCharm terminal
python3 main.py
```
License: `KKP-2026-DEV-MASTER-OVERRIDE`

### Test 2: Populate Test Data
```bash
python3 populate_test_data.py
```

### Test 3: Generate License Keys
```bash
python3 generate_license.py
```

### Test 4: Build Executable
```bash
python3 build_secure.py
```

---

## Debugging Tips

### 1. Debug License Activation

Set breakpoint in `security/license_manager.py`:
```python
def activate_license(self, license_key: str):
    # Set breakpoint here ←
    is_valid, error = self.validate_license_format(license_key)
```

### 2. Debug Billing Logic

Set breakpoint in `services/billing_service.py`:
```python
def create_invoice(self, items: List[Dict[str, Any]], ...):
    # Set breakpoint here ←
    totals = self.calculate_totals(items, discount_type, discount_value)
```

### 3. Debug UI Events

Set breakpoint in `ui/pages/billing_page.py`:
```python
def complete_sale(self):
    # Set breakpoint here ←
    if not self.cart_items:
        return
```

### 4. View Variables

- When paused at breakpoint
- Check **Variables** panel (bottom)
- Hover over variables to see values
- Use **Evaluate Expression** (Alt+F8)

---

## Performance Profiling

### Profile the Application

1. Click **Run → Profile 'main'**
2. Application runs with profiler
3. View results in **Profiler** tab
4. Identify slow functions

---

## PyCharm Keyboard Shortcuts

| Action | Windows/Linux | Mac |
|--------|---------------|-----|
| Run | Shift+F10 | Ctrl+R |
| Debug | Shift+F9 | Ctrl+D |
| Terminal | Alt+F12 | Option+F12 |
| Find File | Ctrl+Shift+N | Cmd+Shift+O |
| Search Everywhere | Shift+Shift | Shift+Shift |
| Go to Definition | Ctrl+B | Cmd+B |
| Refactor/Rename | Shift+F6 | Shift+F6 |
| Format Code | Ctrl+Alt+L | Cmd+Option+L |

---

## Recommended PyCharm Plugins

1. **Requirements** - Better requirements.txt support
2. **Material Theme UI** - Dark theme (matches app)
3. **.ignore** - Better .gitignore support
4. **Rainbow Brackets** - Colorful brackets
5. **Key Promoter X** - Learn shortcuts

Install via: **File → Settings → Plugins**

---

## Running Tests (if you add them)

### Create test files in `tests/` folder

```python
# tests/test_inventory.py
import pytest
from services.inventory_service import InventoryService

def test_add_medicine():
    # Your test code
    pass
```

### Run tests
1. Right-click `tests/` folder
2. Click **Run 'pytest in tests'**

---

## Environment Variables (if needed)

### Set in Run Configuration

1. **Run → Edit Configurations**
2. Select your configuration
3. **Environment variables** section
4. Add: `DISPLAY=:0` (for X11 on Linux)

---

## Remote Development

### If PyCharm is on remote server

1. **File → Settings → Build, Execution, Deployment**
2. Click **+** → **SSH Configuration**
3. Configure remote interpreter
4. PyCharm syncs files automatically

---

## Pro Tips

### 1. Live Templates

Create shortcuts for common code:
- **File → Settings → Editor → Live Templates**
- Example: Type `pdb` → `import pdb; pdb.set_trace()`

### 2. TODO Comments

Add TODO comments:
```python
# TODO: Add validation here
# FIXME: Handle edge case
```

View all: **View → Tool Windows → TODO**

### 3. Code Inspection

- PyCharm highlights issues automatically
- Click lightbulb 💡 for quick fixes
- Or press **Alt+Enter**

### 4. Multiple Cursors

- **Alt+Click** to place multiple cursors
- **Alt+J** to select next occurrence
- Edit multiple lines at once

---

## 🎯 Quick Start Checklist

- [ ] Open project in PyCharm
- [ ] Configure Python interpreter (venv)
- [ ] Install requirements.txt
- [ ] Run main.py
- [ ] Enter license key: `KKP-2026-DEV-MASTER-OVERRIDE`
- [ ] Test all features
- [ ] Check console for errors
- [ ] View generated PDFs in `invoices/`

---

## 🎉 You're Ready!

The application is now configured in PyCharm. You can:
- Run the app with **Shift+F10**
- Debug with **Shift+F9**
- View database structure
- Edit code with full IDE support
- Use version control
- Profile performance

**Happy coding!** 🚀

---

## Need Help?

- Check console output in PyCharm (bottom panel)
- Use debugger to step through code
- View logs in terminal
- Refer to documentation files in project

---

**Version**: 1.0.0
**IDE**: PyCharm 2024+
**Python**: 3.10+
**Framework**: PyQt6