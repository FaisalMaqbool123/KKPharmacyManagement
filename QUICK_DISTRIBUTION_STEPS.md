# QUICK STEPS TO DISTRIBUTE TO CLIENT

## What You Need to Do (Summary)

### On YOUR Windows Computer:

1. **Copy the `pharmacy_management` folder** to your Windows PC

2. **Install Prerequisites** (one-time setup):
   - Python 3.10+: https://www.python.org/downloads/windows/
     - ⚠️ CHECK "Add Python to PATH" during installation!
   - Inno Setup 6: https://jrsoftware.org/isdl.php

3. **Build the Application**:
   ```
   Double-click: BUILD_WINDOWS_RELEASE.bat
   ```
   Wait 5-10 minutes for completion.

4. **Find Your Installer**:
   ```
   pharmacy_management\installer_output\KKPharmacy_Setup_v1.0.0.exe
   ```

5. **Generate License Key for Client**:
   ```
   Double-click: generate_license.py
   ```
   Or use these pre-made keys:
   - 1-Year: `KKP-2026-ABCD-1YR`
   - Lifetime: `KKP-2026-MNOP-LIFETIME`
   - Developer: `KKP-2026-DEV-MASTER-OVERRIDE`

---

## Sharing with Client via WhatsApp:

1. **Upload installer to cloud**:
   - Google Drive: https://drive.google.com
   - OneDrive: https://onedrive.live.com
   - Dropbox: https://dropbox.com

2. **Get shareable link** (set to "Anyone with link can view")

3. **Send via WhatsApp**:
   ```
   KK Pharmacy Management System
   
   Download: [paste link here]
   
   License Key: KKP-2026-XXXX-LIFETIME
   
   Admin Password: admin123
   User Password: user123
   
   Installation: Right-click → Run as Administrator
   ```

---

## Files to Share with Client:

| File | Purpose |
|------|---------|
| `KKPharmacy_Setup_v1.0.0.exe` | Main installer (~50-80 MB) |
| `CLIENT_INSTALLATION_GUIDE.txt` | Instructions for client |

---

## Client's Steps:

1. Download installer from your shared link
2. Right-click → "Run as administrator"
3. Install (follow wizard)
4. Launch from Desktop
5. Enter license key
6. Login with password

---

## Default Passwords:

| Role | Password | Access |
|------|----------|--------|
| Admin | `admin123` | Full access (Dashboard, Inventory, Billing, Returns, Reports, Settings) |
| User | `user123` | Limited access (Billing/POS and Returns only) |

---

## Troubleshooting:

**"Windows protected your PC"**
→ Click "More info" → "Run anyway"

**Application won't start**
→ Install: https://aka.ms/vs/17/release/vc_redist.x64.exe

**License error**
→ Check system date is correct
→ Use developer key: `KKP-2026-DEV-MASTER-OVERRIDE`
