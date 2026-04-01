# Installation & Setup Guide

## Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Internet connection (for cloud features only)

## Installation Steps

### 1. Install Required Packages

```bash
pip install -r requirements.txt
```

This installs:
- PyQt6 (GUI framework)
- reportlab (PDF generation)
- cryptography (security)
- libsql-experimental (Turso cloud database)
- python-dotenv (environment configuration)

### 2. Choose Your Database Mode

You have **3 options**:

#### Option A: Local Only (Simplest)

**No additional setup needed!** Just run the application:

```bash
python main.py
```

Your data is stored in `pharmacy.db` (local SQLite file).

#### Option B: Cloud Only

1. Set up Turso account (see below)
2. Create `.env` file:
   ```env
   TURSO_DATABASE_URL=libsql://pharmacy-yourname.turso.io
   TURSO_AUTH_TOKEN=your-token-here
   DB_MODE=cloud
   ```
3. Run application

All data stored in cloud only.

#### Option C: Sync Mode (Recommended)

1. Set up Turso account (see below)
2. Create `.env` file:
   ```env
   TURSO_DATABASE_URL=libsql://pharmacy-yourname.turso.io
   TURSO_AUTH_TOKEN=your-token-here
   DB_MODE=sync
   ```
3. Run application

Data stored locally AND synced to cloud automatically.

## Turso Cloud Setup (Optional)

### Why Use Turso?

- ✅ Access your pharmacy data from anywhere
- ✅ Automatic cloud backup
- ✅ Multi-device support
- ✅ Free tier: 500 DBs, 9GB storage
- ✅ Works offline (sync mode)

### Setup Steps (5 minutes)

#### Step 1: Install Turso CLI

**Linux/Mac:**
```bash
curl -sSfL https://get.tur.so/install.sh | bash
```

**Windows (PowerShell):**
```powershell
irm get.tur.so/install.ps1 | iex
```

#### Step 2: Create Account

```bash
turso auth signup
```

This opens your browser for signup. Follow the prompts.

#### Step 3: Create Database

```bash
# Create database named 'pharmacy'
turso db create pharmacy

# Verify it was created
turso db list
```

#### Step 4: Get Credentials

```bash
# Get your database URL
turso db show pharmacy --url

# Create authentication token
turso db tokens create pharmacy
```

**Save these values!** You'll need them for the `.env` file.

#### Step 5: Configure Application

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your credentials:
   ```env
   TURSO_DATABASE_URL=libsql://pharmacy-yourname.turso.io
   TURSO_AUTH_TOKEN=eyJhbGc...your-token-here
   DB_MODE=sync
   ```

3. Save the file

### Step 6: Test Connection

Run the example script:

```bash
python example_usage.py
```

You should see:
```
✓ Cloud connection active
Application started in SYNC mode
```

## Application Usage

### First Time Setup

1. **Local Mode**: Just run `python main.py`

2. **Cloud/Sync Mode**:
   - Set up Turso (above)
   - Create `.env` file
   - Run `python main.py`

### Migrating Existing Data to Cloud

If you already have data in `pharmacy.db`:

```python
from database.db_manager import DatabaseManager
from dotenv import load_dotenv

load_dotenv()
db = DatabaseManager(mode="sync")

# Push existing local data to cloud
db.sync_to_cloud_full()
print("Data synced to cloud!")

db.close()
```

## Verification

### Test Local Database

```bash
python -c "from database.db_manager import DatabaseManager; db = DatabaseManager(mode='local'); print('Local DB OK'); db.close()"
```

### Test Cloud Connection

```bash
python -c "from database.db_manager import DatabaseManager; from dotenv import load_dotenv; load_dotenv(); db = DatabaseManager(mode='cloud'); print('Cloud DB OK'); db.close()"
```

### Test Sync Mode

```bash
python -c "from database.db_manager import DatabaseManager; from dotenv import load_dotenv; load_dotenv(); db = DatabaseManager(mode='sync'); print('Sync Mode OK'); db.close()"
```

## File Structure

After installation, you should have:

```
pharmacy_management/
├── database/
│   └── db_manager.py          # Database manager (updated)
├── .env                        # Your credentials (create this)
├── .env.example                # Template for .env
├── requirements.txt            # Python dependencies (updated)
├── TURSO_SETUP.md             # Detailed Turso guide
├── DATABASE_MODES.md          # Mode comparison & usage
├── INSTALLATION.md            # This file
├── example_usage.py           # Example code
├── main.py                    # Application entry point
└── pharmacy.db                # Local database (auto-created)
```

## Environment Variables

### Required for Cloud/Sync Mode

```env
TURSO_DATABASE_URL=libsql://pharmacy-yourname.turso.io
TURSO_AUTH_TOKEN=your-auth-token-here
DB_MODE=sync
```

### Optional

```env
DB_PATH=pharmacy.db            # Custom database path
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'libsql_experimental'"

```bash
pip install libsql-experimental
```

### "ModuleNotFoundError: No module named 'dotenv'"

```bash
pip install python-dotenv
```

### "Cloud connection failed"

1. Verify `.env` file exists and has correct values
2. Check internet connection
3. Test Turso CLI: `turso db shell pharmacy`
4. Regenerate token: `turso db tokens create pharmacy`

### "turso: command not found"

Re-install Turso CLI:
```bash
curl -sSfL https://get.tur.so/install.sh | bash
```

Then restart your terminal.

### App works locally but won't sync

1. Check `DB_MODE=sync` in `.env`
2. Verify Turso credentials are correct
3. Check network connection
4. Look for error messages in console

## Security Best Practices

1. **Never commit `.env` file to git**
   - Already in `.gitignore`
   - Contains sensitive credentials

2. **Protect your auth token**
   - Treat it like a password
   - Don't share it
   - Rotate regularly

3. **Token rotation** (every 30 days):
   ```bash
   turso db tokens create pharmacy --expiration 30d
   ```

## Upgrading

### From Old Version (Local Only)

1. Install new dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Your app still works in local mode (no changes needed)

3. To enable cloud sync:
   - Set up Turso
   - Create `.env` file
   - Sync existing data: `db.sync_to_cloud_full()`

## Next Steps

1. ✅ Install dependencies: `pip install -r requirements.txt`
2. ✅ Choose mode (local/cloud/sync)
3. ✅ Set up Turso (if using cloud/sync)
4. ✅ Create `.env` file (if using cloud/sync)
5. ✅ Run application: `python main.py`
6. ✅ Test functionality
7. ✅ Read `DATABASE_MODES.md` for usage examples

## Support & Documentation

- **Setup Guide**: `TURSO_SETUP.md`
- **Mode Guide**: `DATABASE_MODES.md`
- **Examples**: `example_usage.py`
- **Turso Docs**: https://docs.turso.tech
- **Turso Dashboard**: https://turso.tech/app

## Quick Reference

### Local Mode (No Setup)
```python
db = DatabaseManager()  # That's it!
```

### Cloud Mode
```python
load_dotenv()
db = DatabaseManager(mode="cloud")
```

### Sync Mode (Recommended)
```python
load_dotenv()
db = DatabaseManager(mode="sync")
```

Choose what works for you. Start simple with local mode, upgrade when ready!