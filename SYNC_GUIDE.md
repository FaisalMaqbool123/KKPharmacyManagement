# 🔄 Complete Sync Guide - Multi-Computer Setup

## Understanding the Sync Modes

### Cloud Mode vs Sync Mode

```
┌─────────────────────────────────────────────────────────────┐
│                    CLOUD MODE                                │
│                                                              │
│  Computer 1          Turso Cloud          Computer 2        │
│  ┌──────────┐          ┌───┐            ┌──────────┐       │
│  │ Local DB │─────────►│ ☁ │◄───────────│ NO DB    │       │
│  │pharmacy.db│  sync   └───┘   reads    │reads     │       │
│  └──────────┘                            │cloud     │       │
│                                          └──────────┘       │
│                                                              │
│  ✓ Computer 2 has NO local database                         │
│  ✓ Always reads from cloud (requires internet)              │
│  ✓ Changes appear almost instantly                          │
│                                                              │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                    SYNC MODE                                 │
│                                                              │
│  Computer 1          Turso Cloud          Computer 2        │
│  ┌──────────┐          ┌───┐            ┌──────────┐       │
│  │ Local DB │◄────────►│ ☁ │◄──────────►│ Local DB │       │
│  │pharmacy.db│ auto-sync└───┘ auto-sync │pharmacy.db│       │
│  └──────────┘                            └──────────┘       │
│                                                              │
│  ✓ Both computers have local databases                      │
│  ✓ Auto-sync to cloud when changes made                     │
│  ✓ Works offline, syncs when online                         │
│  ⚠ Need manual sync to get changes from other computer      │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 Your Scenario: Computer 1 Has Data Already

### Current State:

```
Computer 1:
  ├── pharmacy.db (81 records)
  ├── Already synced to Turso cloud ✓
  └── Using old or new .exe

Turso Cloud:
  └── All 81 records synced ✓

Computer 2:
  └── Nothing yet (need to set up)
```

---

## 🚀 Setup Computer 2 - Detailed Steps

### **Option A: Cloud Mode (Recommended)**

**Step 1: Copy Files to Computer 2**
```
C:\KK_Pharmacy\
├── KKPharmacy_Cloud.exe
└── .env
```

**Step 2: Create .env File**
```env
TURSO_DATABASE_URL=libsql://pharmacy-faisal6184.aws-ap-northeast-1.turso.io
TURSO_AUTH_TOKEN=eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzM3MzE2NjMsImlkIjoiMDE5Y2ZhYTQtY2UwMS03NGQ5LWFjM2QtMWJhYTFhMjUyMDI1IiwicmlkIjoiMGJkOGU4ODctMGY4OC00NDI4LWE5YzItODMxZDA0ZTdiOGVhIn0.weC7RzJYXEUxhOpocR4Y49Iixgby9q4bJ7AmRHn381HN2eKh4_2KwYMH1EVACEvhZkOetmhF_Fl4MgWKtawSAA
DB_MODE=cloud
```

**Step 3: Run .exe**
```
Double-click: KKPharmacy_Cloud.exe
Wait for cloud connection...
✓ All 81 records appear!
```

**Result:**
```
Computer 2 filesystem:
C:\KK_Pharmacy\
├── KKPharmacy_Cloud.exe
├── .env
└── (no pharmacy.db - reads from cloud)
```

**Behavior:**
- Reads all data from cloud
- Add medicine on Computer 1 → Computer 2 sees it on next refresh
- Add medicine on Computer 2 → Saved to cloud → Computer 1 sees it
- ✓ Real-time sync (few seconds delay)

---

### **Option B: Sync Mode (Offline Capable)**

**Step 1: Copy Files to Computer 2**
```
C:\KK_Pharmacy\
├── KKPharmacy_Cloud.exe
└── .env
```

**Step 2: Create .env File**
```env
TURSO_DATABASE_URL=libsql://pharmacy-faisal6184.aws-ap-northeast-1.turso.io
TURSO_AUTH_TOKEN=eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3NzM3MzE2NjMsImlkIjoiMDE5Y2ZhYTQtY2UwMS03NGQ5LWFjM2QtMWJhYTFhMjUyMDI1IiwicmlkIjoiMGJkOGU4ODctMGY4OC00NDI4LWE5YzItODMxZDA0ZTdiOGVhIn0.weC7RzJYXEUxhOpocR4Y49Iixgby9q4bJ7AmRHn381HN2eKh4_2KwYMH1EVACEvhZkOetmhF_Fl4MgWKtawSAA
DB_MODE=sync
```

**Step 3: Run .exe (First Time)**
```
Double-click: KKPharmacy_Cloud.exe

What happens:
1. Creates empty pharmacy.db
2. Connects to Turso cloud
3. Auto-calls sync_from_cloud()
4. Downloads all 81 records
5. Saves to local pharmacy.db
6. ✓ Ready to use offline!
```

**Result:**
```
Computer 2 filesystem:
C:\KK_Pharmacy\
├── KKPharmacy_Cloud.exe
├── .env
└── pharmacy.db (81 records - synced from cloud)
```

**Behavior:**
- Works offline (reads from local pharmacy.db)
- Changes auto-sync TO cloud when made
- To get changes FROM cloud:
  - Restart app (auto-syncs on startup)
  - Or manual sync (see below)

---

## 🔄 How Sync Works in Each Mode

### **Cloud Mode:**

```python
# Computer 2 reads directly from cloud

# When you open app:
db = DatabaseManager(mode='cloud')
medicines = db.execute_query("SELECT * FROM medicines")
# → Queries Turso cloud directly
# → Shows all data from cloud
# → No local pharmacy.db needed

# When you add medicine:
db.execute_update("INSERT INTO medicines (...) VALUES (...)", data)
# → Saved to Turso cloud directly
# → Computer 1 sees it on next refresh
```

**Timeline:**
```
Computer 1: Add medicine at 10:00 AM
  ↓ (sync to cloud - instant)
Turso Cloud: Updated at 10:00 AM
  ↓ (Computer 2 refreshes)
Computer 2: Sees new medicine at 10:00 AM (few seconds delay)
```

---

### **Sync Mode:**

```python
# Computer 2 has local database that syncs

# When you open app (first time):
db = DatabaseManager(mode='sync')
# 1. Creates local pharmacy.db
# 2. Calls db.sync_from_cloud() automatically
# 3. Downloads all data from cloud
# 4. Saves to local DB

# When you add medicine:
db.execute_update("INSERT INTO medicines (...) VALUES (...)", data)
# → Saved to LOCAL pharmacy.db first (fast!)
# → Auto-syncs to cloud (background)
# → But Computer 1 needs to pull changes

# To get changes from Computer 1:
# Option 1: Restart app (auto-pulls on startup)
# Option 2: Manual sync
db.sync_from_cloud()
```

**Timeline:**
```
Computer 1: Add medicine at 10:00 AM
  ↓ (sync to cloud - instant)
Turso Cloud: Updated at 10:00 AM
  ↓ (Computer 2 needs to pull)
Computer 2: Restart app OR manual sync
  ↓ (pulls from cloud)
Computer 2: Sees new medicine at 10:05 AM
```

---

## 💡 Making Sync Mode Real-Time

### Add Auto-Sync Timer (Optional)

You can modify your app to auto-sync every few minutes:

```python
# In your main app code:
from PyQt6.QtCore import QTimer

class MainWindow:
    def __init__(self):
        # ... your existing code ...

        # Auto-sync every 5 minutes (in sync mode)
        if db.mode == 'sync':
            self.sync_timer = QTimer()
            self.sync_timer.timeout.connect(self.auto_sync)
            self.sync_timer.start(300000)  # 5 minutes = 300,000 ms

    def auto_sync(self):
        """Auto-sync from cloud every 5 minutes"""
        try:
            self.db.sync_from_cloud()
            print("Auto-synced from cloud ✓")
        except Exception as e:
            print(f"Auto-sync failed: {e}")
```

---

## 📊 Comparison Table

| Feature | Cloud Mode | Sync Mode |
|---------|-----------|-----------|
| **Local Database** | ✗ No | ✓ Yes |
| **Works Offline** | ✗ No | ✓ Yes |
| **Real-time Sync** | ✓ Yes (instant) | ⚠️ Manual/restart |
| **Speed** | Medium (network) | Fast (local) |
| **Setup Complexity** | Easy | Medium |
| **Internet Required** | Always | Only for sync |
| **Disk Space** | ~1 MB (app only) | ~5 MB (app + DB) |
| **Best For** | Always online | Offline capability |

---

## 🎯 Recommended Setup

### For Your Use Case:

**Computer 1 (Office - Main Computer):**
```env
DB_MODE=sync
```
Reason: Fast local access + cloud backup

**Computer 2 (Home/Secondary):**
```env
DB_MODE=cloud
```
Reason: Simple, always sees latest data

**Or both in sync mode:**
```env
DB_MODE=sync
```
Reason: Both work offline, sync when online

---

## 🔧 Manual Sync Commands

### If using Sync Mode on Computer 2:

**To get latest data from Computer 1:**
```python
# In Python:
from database.db_manager import DatabaseManager
from dotenv import load_dotenv

load_dotenv()
db = DatabaseManager(mode='sync')
db.sync_from_cloud()  # Pull changes from cloud
print("✓ Synced from cloud")
db.close()
```

**Or create a sync button in your app:**
```python
# Add to your GUI:
def on_sync_button_clicked(self):
    try:
        self.db.sync_from_cloud()
        QMessageBox.information(self, "Sync", "Data synced from cloud!")
        self.refresh_all_data()  # Refresh your UI
    except Exception as e:
        QMessageBox.warning(self, "Sync Failed", str(e))
```

---

## 🎬 Real-World Usage Examples

### Example 1: Add Medicine on Computer 1

**Cloud Mode:**
```
1. Computer 1: Add "Aspirin" → Saves to local + syncs to cloud
2. Computer 2: Restart app or click refresh
3. Computer 2: "Aspirin" appears ✓
```

**Sync Mode:**
```
1. Computer 1: Add "Aspirin" → Saves to local + syncs to cloud
2. Computer 2: Restart app (auto-pulls) OR click sync button
3. Computer 2: "Aspirin" appears in local DB ✓
```

---

### Example 2: Create Invoice on Computer 2

**Cloud Mode:**
```
1. Computer 2: Create Invoice #123 → Saves to cloud
2. Computer 1: Restart app or click refresh
3. Computer 1: Invoice #123 appears ✓
```

**Sync Mode:**
```
1. Computer 2: Create Invoice #123 → Saves to local + syncs to cloud
2. Computer 1: Restart app (auto-pulls) OR click sync button
3. Computer 1: Invoice #123 appears in local DB ✓
```

---

## ✅ Answer to Your Question

### "How will the .exe and local DB sync together?"

**Short Answer:**
They **DON'T sync directly** to each other. They sync **through Turso cloud**!

```
Computer 1 Pharmacy.db ──→ Turso Cloud ←── Computer 2 Pharmacy.db
                           (middleman)
```

**The Process:**

1. **Computer 1:** Changes saved locally → Auto-synced to Turso cloud
2. **Turso Cloud:** Stores the latest data
3. **Computer 2:**
   - **Cloud mode:** Reads directly from cloud (no local DB)
   - **Sync mode:** Pulls from cloud to update local DB

**No direct connection between Computer 1 and Computer 2!**

All sync happens through Turso cloud as the intermediary.

---

## 🚀 Quick Setup Summary

**Computer 1 (already has data):**
- Keep using current setup
- Data already in cloud ✓

**Computer 2 (new setup):**

**Option 1 - Cloud Mode (Easiest):**
```
1. Copy: KKPharmacy_Cloud.exe + .env
2. Set: DB_MODE=cloud
3. Run: .exe
4. ✓ All data appears from cloud (no local DB)
```

**Option 2 - Sync Mode (Offline):**
```
1. Copy: KKPharmacy_Cloud.exe + .env
2. Set: DB_MODE=sync
3. Run: .exe (first time pulls all data from cloud)
4. ✓ Creates local pharmacy.db with 81 records
5. ✓ Works offline, syncs when online
```

---

**Bottom line:** Computer 2 does NOT need Computer 1's pharmacy.db file. It gets data from Turso cloud automatically! 🎉