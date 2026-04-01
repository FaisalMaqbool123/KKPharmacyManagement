# Google Authenticator (TOTP) Setup Guide

## ✅ Your Configuration

**TOTP Secret:** `YQXY33MJCAHBKVVXXIB5FKPHFAEGR6MP`

**Folder ID:** `1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S`

---

## 📱 Setup Google Authenticator

### Option 1: Manual Entry (Recommended)

1. **Install Google Authenticator:**
   - Android: https://play.google.com/store/apps/details?id=com.google.android.apps.authenticator2
   - iOS: https://apps.apple.com/app/google-authenticator/id388497605

2. **Add Account:**
   - Open Google Authenticator app
   - Tap `+` (Add account)
   - Select "Enter a setup key"

3. **Enter Details:**
   - **Account name:** `KK Pharmacy Admin`
   - **Your key:** `YQXY33MJCAHBKVVXXIB5FKPHFAEGR6MP`
   - **Type of key:** Time based

4. **Done!** Your app will now show a 6-digit code that changes every 30 seconds

---

### Option 2: QR Code

1. **Install qrcode library:**
   ```bash
   pip install qrcode[pil]
   ```

2. **Run setup script:**
   ```bash
   python3 setup_google_authenticator.py
   ```

3. **Scan the QR code** with Google Authenticator app

---

## 🧪 Testing

### Test Current Code:
```bash
python3 -c "from services.otp_service import OTPService; print('Current Code:', OTPService().get_current_totp())"
```

### Test Verification:
```python
from services.otp_service import OTPService

otp = OTPService()
current_code = otp.get_current_totp()
print(f"Current Code: {current_code}")

# Test verification
is_valid = otp.verify_totp(current_code)
print(f"Verification: {'✅ Success' if is_valid else '❌ Failed'}")
```

---

## 🔐 How It Works

1. **User clicks "Create Backup"** → OTP dialog appears
2. **User opens Google Authenticator app** → Gets 6-digit code
3. **User enters code** → System verifies using `pyotp.TOTP(secret).verify(code)`
4. **If valid** → Backup uploads to Google Drive folder `1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S`
5. **If invalid** → Shows "Wrong Code" error, no upload

---

## 📋 Summary

| Item | Value |
|------|-------|
| **TOTP Secret** | `YQXY33MJCAHBKVVXXIB5FKPHFAEGR6MP` |
| **Google Drive Folder** | `1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S` |
| **Code Duration** | 30 seconds (time-based) |
| **Code Length** | 6 digits |
| **Verification Method** | `pyotp.TOTP().verify()` |

---

## ⚠️ Important Notes

1. **Keep Secret Safe:** The TOTP secret (`YQXY33MJCAHBKVVXXIB5FKPHFAEGR6MP`) is like a password. Don't share it!

2. **Time Sync:** Make sure your phone and computer clocks are synchronized. TOTP codes are time-based.

3. **Backup Secret:** Save the secret in a secure location. If you lose your phone, you can re-add it to a new device.

4. **No Internet Needed:** Google Authenticator works offline! Codes are generated locally on your phone.

---

## 🎯 Ready to Use!

Your system is now protected with Google Authenticator TOTP! 🔐