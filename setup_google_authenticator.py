#!/usr/bin/env python3
"""
Setup Google Authenticator for OTP
Run this once to get the QR code or manual entry code
"""

from services.otp_service import OTPService
import pyotp

# Initialize OTP service
otp_service = OTPService()

print("\n" + "="*60)
print("Google Authenticator Setup - KK Pharmacy System")
print("="*60 + "\n")

# Get TOTP secret
secret = otp_service.get_totp_secret()
print(f"📱 TOTP Secret Key: {secret}")
print(f"   (Save this securely - you'll need it if you lose your phone)\n")

# Get provisioning URI
uri = otp_service.get_totp_provisioning_uri("admin@kkpharmacy")
print(f"🔗 Provisioning URI:")
print(f"   {uri}\n")

# Manual entry instructions
print("📲 To set up Google Authenticator:\n")
print("Option 1 - QR Code (Recommended):")
print("   1. Install 'qrcode' library: pip install qrcode[pil]")
print("   2. Run: python3 -c \"import qrcode; qrcode.make('{}').save('qr_code.png')\"".format(uri))
print("   3. Open qr_code.png and scan with Google Authenticator\n")

print("Option 2 - Manual Entry:")
print("   1. Open Google Authenticator app")
print("   2. Click '+' → 'Enter a setup key'")
print("   3. Account name: KK Pharmacy Admin")
print(f"   4. Your key: {secret}")
print("   5. Time based: ON\n")

# Test current code
current_code = otp_service.get_current_totp()
print(f"🔢 Current 6-Digit Code (for testing): {current_code}")
print("   This code changes every 30 seconds\n")

print("="*60)
print("✅ Setup complete! You can now use Google Authenticator")
print("="*60 + "\n")