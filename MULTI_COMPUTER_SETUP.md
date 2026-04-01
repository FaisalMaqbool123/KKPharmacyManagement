# 🖥️ Multi-Computer Setup Guide

## Using Your Pharmacy App on Multiple Computers

Since you already have a `.exe` file and want to use it on another Windows computer with Turso cloud sync, here are your options:

---

## 📋 Quick Summary

**You have 3 options:**

1. **Cloud-Only Mode** - No local database, everything from cloud (simplest)
2. **Sync Mode** - Local database + cloud sync (best performance)
3. **Shared Local + Cloud** - Share database file over network

---

## ✅ Option 1: Cloud-Only Mode (RECOMMENDED for .exe)

**Best for**: Multiple computers, simple setup, always online

### On Computer 1 (Current - already setup):
No changes needed! Your data is already in the cloud.

### On Computer 2 (New Windows computer):

**Step 1:** Copy your `.exe` file to the new computer

**Step 2:** Create a `.env` file in the same folder as your `.exe`:

```plaintext
Right-click in the folder → New → Text Document
Rename it to: .env (not .env.txt!)
```

**Step 3:** Edit the `.env` file and add:

```env
TURSO_DATABASE_URL=libsql://pharmacy-faisal6184.aws-ap-northeast-1.turso.io
TURSO_AUTH_TOKEN=eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzM3MzE2NjMsImlkIjoiMDE5Y2ZhYTQtY2UwMS03NGQ5LWFjM2QtMWJhYTFhMjUyMDI1IiwicmlkIjoiMGJkOGU4ODctMGY4OC00NDI4LWE5YzItODMxZDA0ZTdiOGVhIn0.weC7RzJYXEUxhOpocR4Y49Iixgby9q4bJ7AmRHn381HN2eKh4_2KwYMH1EVACEvhZkOetmhF_Fl4MgWKtawSAA
DB_MODE=cloud
```

**Step 4:** Run your `.exe` file

✅ **Done!** The app now reads/writes directly to cloud. All computers see the same data instantly!

---

## ✅ Option 2: Sync Mode (Best Performance)

**Best for**: Offline capability, faster performance

### On Computer 1:
Change your `.env` to:
```env
DB_MODE=sync
```

### On Computer 2:

**Step 1:** Copy `.exe` file

**Step 2:** Create `.env` file with:
```env
TURSO_DATABASE_URL=libsql://pharmacy-faisal6184.aws-ap-northeast-1.turso.io
TURSO_AUTH_TOKEN=eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzM3MzE2NjMsImlkIjoiMDE5Y2ZhYTQtY2UwMS03NGQ5LWFjM2QtMWJhYTFhMjUyMDI1IiwicmlkIjoiMGJkOGU4ODctMGY4OC00NDI4LWE5YzItODMxZDA0ZTdiOGVhIn0.weC7RzJYXEUxhOpocR4Y49Iixgby9q4bJ7AmRHn381HN2eKh4_2KwYMH1EVACEvhZkOetmhF_Fl4MgWKtawSAA
DB_MODE=sync
```

**Step 3:** First run will create local `pharmacy.db` and pull data from cloud

**Step 4:** Use normally - changes sync automatically!

⚠️ **Note**: First computer must sync to cloud, then second computer pulls changes.

---

## ✅ Option 3: Local Mode Only (No Cloud)

**Best for**: Single computer, offline only, no internet

Keep using as before - no `.env` file needed!

---

## 🔧 Detailed Setup Instructions

### Creating .env File on Windows

**Method 1: Notepad**
```
1. Open Notepad
2. Copy the content above
3. Save As → File name: .env → Save as type: All Files (*)
4. Save in the same folder as your .exe
```

**Method 2: Command Prompt**
```cmd
cd path\to\your\exe\folder
echo TURSO_DATABASE_URL=libsql://pharmacy-faisal6184.aws-ap-northeast-1.turso.io > .env
echo TURSO_AUTH_TOKEN=eyJhbG... >> .env
echo DB_MODE=cloud >> .env
```

### Folder Structure

```
📁 YourAppFolder/
  ├── pharmacy_app.exe          ← Your executable
  ├── .env                       ← Configuration file (create this)
  └── pharmacy.db               ← Local database (auto-created in sync mode)
```

---

## 🔄 How Each Mode Works

### Cloud Mode (`DB_MODE=cloud`)
```
Computer 1 → Turso Cloud ← Computer 2
           (all data here)

✓ Real-time sync
✓ Simple setup
✓ No local database
✗ Requires internet
```

### Sync Mode (`DB_MODE=sync`)
```
Computer 1              Computer 2
  Local DB                Local DB
     ↕                      ↕
    Turso Cloud (syncs both)

✓ Fast (local access)
✓ Works offline
✓ Auto-sync when online
⚠️ Manual sync needed between computers
```

### Local Mode (`DB_MODE=local` or no .env)
```
Computer 1: pharmacy.db (separate)
Computer 2: pharmacy.db (separate)

✓ Fully offline
✗ No sync between computers
```

---

## 📝 Step-by-Step for .exe on Computer 2

### Quick Setup (5 minutes):

1. **Copy files to Computer 2:**
   ```
   - pharmacy_app.exe
   ```

2. **In the same folder, create `.env` file:**
   - Right-click → New → Text Document
   - Rename to `.env` (delete .txt extension)
   - Edit and paste:
   ```env
   TURSO_DATABASE_URL=libsql://pharmacy-faisal6184.aws-ap-northeast-1.turso.io
   TURSO_AUTH_TOKEN=eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzM3MzE2NjMsImlkIjoiMDE5Y2ZhYTQtY2UwMS03NGQ5LWFjM2QtMWJhYTFhMjUyMDI1IiwicmlkIjoiMGJkOGU4ODctMGY4OC00NDI4LWE5YzItODMxZDA0ZTdiOGVhIn0.weC7RzJYXEUxhOpocR4Y49Iixgby9q4bJ7AmRHn381HN2eKh4_2KwYMH1EVACEvhZkOetmhF_Fl4MgWKtawSAA
   DB_MODE=cloud
   ```

3. **Run pharmacy_app.exe**

4. **Done!** Both computers now share the same database via cloud.

---

## 🔍 Troubleshooting

### ".env file not found" error

**Solution**: Make sure `.env` is in the **same folder** as the .exe file

```
✓ Correct:
  C:\MyApp\pharmacy_app.exe
  C:\MyApp\.env

✗ Wrong:
  C:\MyApp\pharmacy_app.exe
  C:\MyApp\config\.env
```

### "Can't connect to cloud" error

**Solution**: Check internet connection and verify credentials in `.env`

### "No data appears" on Computer 2

**Solution**: Make sure Computer 1 has synced data to cloud first:
```python
# On Computer 1, sync data:
python -c "from database.db_manager import DatabaseManager; from dotenv import load_dotenv; load_dotenv(); db = DatabaseManager(mode='sync'); db.sync_to_cloud_full(); db.close()"
```

### Changes on Computer 1 not showing on Computer 2

**Cloud Mode**: Should be instant (refresh the app)

**Sync Mode**:
- Computer 1: Changes auto-sync to cloud
- Computer 2: Pull from cloud:
  ```python
  db.sync_from_cloud()
  ```

---

## 💡 Best Practices

### For 2 Computers (Office + Home)

**Recommended**: Cloud Mode (`DB_MODE=cloud`)
- Always see latest data
- No manual sync needed
- Simple setup

### For Offline Use

**Recommended**: Sync Mode (`DB_MODE=sync`)
- Works offline
- Syncs when online
- Best performance

### For Demo/Backup Computer

**Recommended**: Cloud Mode (read-only if possible)
- Always up-to-date
- No local storage needed

---

## 🔐 Security Notes

1. **Keep .env file secure** - It contains your database credentials
2. **Don't share .env publicly** - Only on trusted computers
3. **Rotate tokens regularly**:
   ```bash
   turso db tokens create pharmacy --expiration 30d
   ```

---

## 📊 Comparison Table

| Feature | Cloud Mode | Sync Mode | Local Mode |
|---------|-----------|-----------|------------|
| **Internet Required** | Yes | No* | No |
| **Setup Complexity** | Easy | Medium | Easiest |
| **Performance** | Good | Excellent | Excellent |
| **Multi-Computer** | ✅ Auto | ⚠️ Manual | ❌ No |
| **Offline Capable** | ❌ | ✅ | ✅ |
| **Cloud Backup** | ✅ | ✅ | ❌ |

\* Works offline, syncs when online

---

## 🎯 Recommended Setup

### If you have good internet on both computers:
```env
DB_MODE=cloud
```
✅ Simplest, always in sync, no manual work

### If internet is unreliable:
```env
DB_MODE=sync
```
✅ Works offline, syncs automatically when online

### If no internet:
```env
# No .env file needed
```
✅ Works completely offline (no cloud)

---

## 🚀 Quick Start Commands

### Copy this .env template:

```env
# Turso Cloud Configuration for KK Pharmacy
TURSO_DATABASE_URL=libsql://pharmacy-faisal6184.aws-ap-northeast-1.turso.io
TURSO_AUTH_TOKEN=eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzM3MzE2NjMsImlkIjoiMDE5Y2ZhYTQtY2UwMS03NGQ5LWFjM2QtMWJhYTFhMjUyMDI1IiwicmlkIjoiMGJkOGU4ODctMGY4OC00NDI4LWE5YzItODMxZDA0ZTdiOGVhIn0.weC7RzJYXEUxhOpocR4Y49Iixgby9q4bJ7AmRHn381HN2eKh4_2KwYMH1EVACEvhZkOetmhF_Fl4MgWKtawSAA

# Choose one mode:
DB_MODE=cloud    # Recommended for multiple computers
# DB_MODE=sync   # Use this if you want offline capability
# DB_MODE=local  # Use this for offline only (no cloud)
```

---

## ✅ Summary

**What you need on Computer 2:**
1. Copy `pharmacy_app.exe`
2. Create `.env` file with your Turso credentials
3. Set `DB_MODE=cloud` (or `sync`)
4. Run the app!

**That's it!** Both computers now share the same pharmacy database. 🎉

---

*For more details, see:*
- `SETUP_COMPLETE.md` - Full setup guide
- `VIEW_CLOUD_DATA.md` - How to view cloud data
- `DATABASE_MODES.md` - Detailed mode comparison
