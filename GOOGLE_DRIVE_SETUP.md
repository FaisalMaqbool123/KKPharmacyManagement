# Google Drive Backup Setup Guide

## The Problem
Service accounts cannot upload to regular Google Drive folders. They can only upload to **Shared Drives** (formerly called Team Drives).

## Solution: Create a Shared Drive

### Step 1: Create a Shared Drive
1. Go to [Google Drive](https://drive.google.com)
2. On the left sidebar, click **"Shared drives"**
3. Click **"+ New"** at the top
4. Name it **"Pharmacy Backups"** (or any name you prefer)
5. Click **"Create"**

### Step 2: Add Your Service Account as a Member
1. Open the Shared Drive you just created
2. Click the **settings icon** (⚙️) at the top right
3. Click **"Manage members"**
4. Click **"Add members"**
5. Paste this email address:
   ```
   backup-manager@avid-reference-490607-g7.iam.gserviceaccount.com
   ```
6. Set the role to **"Content Manager"** or **"Manager"**
7. **UNCHECK** "Notify people" (service accounts don't need notifications)
8. Click **"Send"** or **"Done"**

### Step 3: Create a Folder Inside the Shared Drive
1. Inside the Shared Drive, click **"+ New"** → **"Folder"**
2. Name it **"Database Backups"**
3. Click **"Create"**

### Step 4: Get the Folder ID
1. Open the folder you just created
2. Look at the URL in your browser. It will look like:
   ```
   https://drive.google.com/drive/folders/1ABcDeFgHiJkLmNoPqRsTuVwXyZ
   ```
3. Copy the part after `/folders/` - that's your folder ID
   Example: `1ABcDeFgHiJkLmNoPqRsTuVwXyZ`

### Step 5: Update Your Code
Open the file: `ui/pages/settings_page.py`

Find line 738 and replace the folder ID:
```python
DRIVE_FOLDER_ID = "YOUR_NEW_FOLDER_ID_HERE"
```

Example:
```python
DRIVE_FOLDER_ID = "1ABcDeFgHiJkLmNoPqRsTuVwXyZ"
```

### Step 6: Test the Backup
1. Run your application: `python main.py`
2. Go to **Settings** page
3. Click **"Create Backup"**
4. You should see: "✅ Backup completed successfully!"

---

## Alternative: Use OAuth Instead of Service Account

If you cannot create a Shared Drive (requires Google Workspace), you can switch to OAuth authentication instead. This would require the user to log in with their Google account when backing up.

Let me know if you need help implementing OAuth instead!

---

## Troubleshooting

### Error: "Service Accounts do not have storage quota"
- This means you're still using a regular folder, not a Shared Drive folder
- Make sure the folder is **inside** a Shared Drive
- Verify the service account email has access to the Shared Drive

### Error: "Insufficient permissions"
- Make sure the service account has "Content Manager" or "Manager" role
- Check that you shared the Shared Drive itself, not just the folder

### Error: "File not found"
- The folder ID might be wrong
- Make sure you're copying the ID from a folder **inside** the Shared Drive
- Don't use the Shared Drive ID itself - use a folder inside it