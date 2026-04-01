#!/bin/bash

clear

echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║                                                                      ║"
echo "║         KK PHARMACY MANAGEMENT SYSTEM - LOCAL TESTING               ║"
echo "║                                                                      ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment not found!"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

echo "✅ Virtual environment activated"
echo ""

# Check if database exists
if [ ! -f "pharmacy.db" ]; then
    echo "📦 No database found. Creating fresh database with test data..."
    python3 populate_test_data.py
    echo ""
fi

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "🔑 DEVELOPER LICENSE KEY (for testing):"
echo "   KKP-2026-DEV-MASTER-OVERRIDE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "📋 Testing Checklist:"
echo "  1. License activation (use key above)"
echo "  2. Dashboard statistics"
echo "  3. Inventory management (add/edit/delete)"
echo "  4. POS billing with cart and discount"
echo "  5. PDF invoice generation"
echo "  6. Reports (sales, low stock, expiry)"
echo "  7. Settings (pharmacy info, backup/restore)"
echo ""
echo "📖 For detailed testing steps, see: TESTING_GUIDE.md"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🚀 Starting application..."
echo ""

# Check for display
if [ -z "$DISPLAY" ]; then
    echo "⚠️  Warning: No DISPLAY environment variable found."
    echo "   This is a GUI application and requires a display server (X11)."
    echo "   If you're on a remote server, try:"
    echo "   - Enable X11 forwarding: ssh -X user@server"
    echo "   - Or use VNC/remote desktop"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Run application
python3 main.py

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "Application closed. Thank you for testing!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"