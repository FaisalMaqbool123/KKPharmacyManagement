#!/usr/bin/env python3
"""
Test Email OTP functionality
"""

from services.otp_service import OTPService

# Initialize OTP service
otp = OTPService()

print("\n" + "="*60)
print("Testing Email OTP")
print("="*60 + "\n")

# Send OTP to your email
print("📧 Sending OTP to muhammadfaisal4054@gmail.com...")
success, error = otp.send_email_otp('muhammadfaisal4054@gmail.com')

if success:
    print("✅ Email sent successfully! Check your inbox\n")
    print("📨 You should receive an email with a 6-digit code")
    print("="*60 + "\n")
else:
    print(f"❌ Error: {error}\n")
    print("Common fixes:")
    print("  1. Make sure you're using Google App Password (not regular password)")
    print("  2. Remove spaces from the app password")
    print("  3. Enable 2-Step Verification in Google Account")
    print("="*60 + "\n")