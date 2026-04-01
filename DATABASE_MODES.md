# Database Modes - Quick Reference

## Overview

Your KK Pharmacy Management System now supports **3 database modes**:

```
┌─────────────────────────────────────────────────────────┐
│                    Your App                              │
│                                                          │
│   ┌─────────────┐              ┌─────────────────────┐  │
│   │ Local Mode  │              │    Cloud Mode       │  │
│   │ pharmacy.db │◄────SYNC────►│ Turso (pharmacy)    │  │
│   │ (offline)   │              │ (access anywhere)   │  │
│   └─────────────┘              └─────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Quick Start

### Option 1: Local Only (No Setup Required)

Just use it as before - no changes needed!

```python
from database.db_manager import DatabaseManager

db = DatabaseManager()  # Defaults to local mode
```

### Option 2: Enable Cloud Sync

1. Install dependencies:
   ```bash
   pip install libsql-experimental python-dotenv
   ```

2. Set up Turso (one-time):
   ```bash
   # Install Turso CLI
   curl -sSfL https://get.tur.so/install.sh | bash

   # Sign up
   turso auth signup

   # Create database
   turso db create pharmacy

   # Get your URL and token
   turso db show pharmacy --url
   turso db tokens create pharmacy
   ```

3. Create `.env` file:
   ```env
   TURSO_DATABASE_URL=libsql://pharmacy-yourname.turso.io
   TURSO_AUTH_TOKEN=your-token-here
   DB_MODE=sync
   ```

4. Update your app:
   ```python
   import os
   from dotenv import load_dotenv
   from database.db_manager import DatabaseManager

   load_dotenv()
   db = DatabaseManager(mode=os.getenv('DB_MODE', 'local'))
   ```

## Mode Comparison

| Feature | Local | Cloud | Sync |
|---------|-------|-------|------|
| **Works Offline** | ✅ | ❌ | ✅ |
| **Access Anywhere** | ❌ | ✅ | ✅ |
| **Fast Performance** | ✅ | ⚠️ | ✅ |
| **Auto Backup** | ❌ | ✅ | ✅ |
| **Multi-Device** | ❌ | ✅ | ✅ |
| **Setup Required** | None | Turso | Turso |
| **Internet Required** | No | Yes | No* |

\* Works offline, syncs when online

## Mode Details

### 1. Local Mode (Default)

**Best for:** Single computer, no internet, simple setup

```python
db = DatabaseManager(mode="local")
```

- ✅ No setup required
- ✅ Works 100% offline
- ✅ Fast (local file)
- ❌ Single device only
- ❌ No cloud backup

### 2. Cloud Mode

**Best for:** Always-online environments, multiple devices

```python
db = DatabaseManager(mode="cloud")
```

- ✅ Access from anywhere
- ✅ Automatic cloud backup
- ✅ Multi-device access
- ❌ Requires internet
- ❌ Slightly slower (network latency)

### 3. Sync Mode (Recommended)

**Best for:** Most use cases - best of both worlds

```python
db = DatabaseManager(mode="sync")
```

- ✅ Fast local access
- ✅ Works offline
- ✅ Auto-syncs to cloud when online
- ✅ Multi-device (with manual sync)
- ✅ Cloud backup
- ⚠️ Requires Turso setup

## Usage Examples

### Basic Usage (Unchanged)

Your existing code works without modifications:

```python
from database.db_manager import DatabaseManager

# Initialize
db = DatabaseManager()

# Query
medicines = db.execute_query("SELECT * FROM medicines")

# Insert
db.execute_update(
    "INSERT INTO medicines (...) VALUES (...)",
    (values...)
)

# Close
db.close()
```

### With Environment Config

```python
import os
from dotenv import load_dotenv
from database.db_manager import DatabaseManager

# Load .env file
load_dotenv()

# Get mode from environment (local/cloud/sync)
mode = os.getenv('DB_MODE', 'local')

# Initialize with mode
db = DatabaseManager(mode=mode)

# Use normally
medicines = db.execute_query("SELECT * FROM medicines")

db.close()
```

### Manual Cloud Sync

```python
db = DatabaseManager(mode="sync")

# Push all local data to cloud
db.sync_to_cloud_full()

# Pull all cloud data to local
db.sync_from_cloud()

db.close()
```

## Configuration

### Environment Variables

Create a `.env` file:

```env
# Turso credentials
TURSO_DATABASE_URL=libsql://pharmacy-yourname.turso.io
TURSO_AUTH_TOKEN=eyJhbGc...your-token

# Mode: local, cloud, or sync
DB_MODE=sync

# Optional: Custom database path
DB_PATH=pharmacy.db
```

### Without .env File

```python
# Set in code (not recommended for production)
db = DatabaseManager(
    db_path="pharmacy.db",
    mode="sync"
)
```

## Migration Guide

### From Local to Sync

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set up Turso (see TURSO_SETUP.md)

3. Create `.env` file with credentials

4. Update app initialization:
   ```python
   # OLD
   db = DatabaseManager()

   # NEW
   load_dotenv()
   db = DatabaseManager(mode=os.getenv('DB_MODE', 'local'))
   ```

5. First run - push existing data to cloud:
   ```python
   db = DatabaseManager(mode="sync")
   db.sync_to_cloud_full()  # One-time sync
   ```

6. Done! Future writes auto-sync

## Troubleshooting

### "Cloud connection failed"

- Check `TURSO_DATABASE_URL` in `.env`
- Verify `TURSO_AUTH_TOKEN` is valid
- Test internet connection
- Create new token: `turso db tokens create pharmacy`

### Works locally but not syncing

- Check `DB_MODE=sync` in `.env`
- Verify Turso credentials are correct
- Check logs for sync errors

### Need to force full sync

```python
# Push all local to cloud
db.sync_to_cloud_full()

# OR pull all cloud to local
db.sync_from_cloud()
```

## Best Practices

1. **Development**: Use `local` mode
2. **Production (single PC)**: Use `local` mode
3. **Production (multi-device)**: Use `sync` mode
4. **Always online app**: Use `cloud` mode

## Security

- ✅ `.env` is in `.gitignore` (don't commit credentials!)
- ✅ Use `.env.example` for templates
- ✅ Rotate tokens regularly
- ✅ Keep auth tokens secure

## Support

- Full setup guide: See `TURSO_SETUP.md`
- Example code: See `example_usage.py`
- Issues: Check database connection and credentials

## Summary

**No changes needed to use local mode** - your app works as before.

**Want cloud sync?**
1. Set up Turso (5 minutes)
2. Add `.env` file
3. Change one line of code
4. Done!

Choose the mode that fits your needs. Start with `local`, upgrade to `sync` when ready.