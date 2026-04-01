# 🚀 Quick Start - Google Authenticator OTP

## For Testing (No Phone Needed)

### Get Current Code:
```bash
python3 -c "from services.otp_service import OTPService; print(OTPService().get_current_totp())"
```

### Test the System:
```bash
python3 test_totp.py
```

---

## For Production (With Phone)

### 1. Install Google Authenticator
- **Android:** https://play.google.com/store/apps/details?id=com.google.android.apps.authenticator2
- **iOS:** https://apps.apple.com/app/google-authenticator/id388497605

### 2. Add Account
- Open app → Tap `+` → "Enter a setup key"
- **Account:** KK Pharmacy Admin
- **Key:** `YQXY33MJCAHBKVVXXIB5FKPHFAEGR6MP`
- **Type:** Time based

### 3. Use It!
- Click "Create Backup" → OTP dialog appears
- Open Google Authenticator app
- Enter 6-digit code
- Backup proceeds! ✅

---

## Quick Facts

| Item | Value |
|------|-------|
| Secret | `YQXY33MJCAHBKVVXXIB5FKPHFAEGR6MP` |
| Drive Folder | `1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S` |
| Code Duration | 30 seconds |
| Code Length | 6 digits |

---

## Test Commands

```bash
# Current code
python3 -c "from services.otp_service import OTPService; print(OTPService().get_current_totp())"

# Full test
python3 test_totp.py

# Run app
python main.py
```

---

**That's it!** Your backup system is now protected with Google Authenticator! 🔐