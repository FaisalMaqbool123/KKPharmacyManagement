#!/bin/bash

echo ""
echo "============================================================"
echo "🧪 OTP Testing Walkthrough"
echo "============================================================"
echo ""

# Get current code
echo "Step 1: Getting current valid TOTP code..."
echo ""
CURRENT_CODE=$(python3 -c "from services.otp_service import OTPService; print(OTPService().get_current_totp())")

echo "✅ Current Valid Code: $CURRENT_CODE"
echo "   (Valid for 30 seconds)"
echo ""

echo "============================================================"
echo "Step 2: Now test in your app:"
echo "============================================================"
echo ""
echo "  1. Run: python main.py"
echo "  2. Login as Admin"
echo "  3. Go to Settings page"
echo "  4. Click 'Create Backup' button"
echo "  5. When OTP dialog appears, enter: $CURRENT_CODE"
echo "  6. Click 'Verify & Proceed'"
echo "  7. Backup should proceed successfully!"
echo ""

echo "============================================================"
echo "Alternative: Get a fresh code anytime with:"
echo "============================================================"
echo ""
echo "  python3 -c \"from services.otp_service import OTPService; print(OTPService().get_current_totp())\""
echo ""
echo "============================================================"
echo ""