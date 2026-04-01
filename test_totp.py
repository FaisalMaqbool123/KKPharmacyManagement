#!/usr/bin/env python3
"""
Test TOTP Verification
Quick test to verify Google Authenticator integration
"""

from services.otp_service import OTPService

print("\n" + "="*60)
print("Google Authenticator TOTP Test")
print("="*60 + "\n")

# Initialize OTP service
otp_service = OTPService()

# Get current code
current_code = otp_service.get_current_totp()

print(f"📱 TOTP Secret: YQXY33MJCAHBKVVXXIB5FKPHFAEGR6MP")
print(f"🔢 Current Code: {current_code}")
print(f"⏱️  Valid for: 30 seconds\n")

# Test verification with current code
print("Testing verification...")
is_valid = otp_service.verify_totp(current_code)

if is_valid:
    print("✅ TOTP Verification: SUCCESS")
    print("   Your Google Authenticator setup is working correctly!")
else:
    print("❌ TOTP Verification: FAILED")
    print("   Something went wrong!")

print("\n" + "="*60)
print("How to use:")
print("  1. Add secret to Google Authenticator app")
print("  2. Use the 6-digit code when creating backups")
print("  3. Backup will upload to Google Drive folder:")
print("     1Fbo6CzhWSLY_KcECsCfg0bzlBpteVf6S")
print("="*60 + "\n")