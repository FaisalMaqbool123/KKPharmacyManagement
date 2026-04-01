# Deployment Guide - KK Pharmacy Management System

## Pre-Deployment Checklist

### ✅ Prerequisites
- [ ] Python 3.10+ installed
- [ ] All dependencies installed (`pip install -r requirements.txt`)
- [ ] Application tested in development mode
- [ ] Database schema validated
- [ ] All features tested and working
- [ ] Windows 10/11 test machine available

### ✅ Files Ready
- [ ] All source code files present
- [ ] `requirements.txt` complete
- [ ] Build scripts functional
- [ ] Documentation files ready
- [ ] License generator working

---

## Step-by-Step Deployment

### Step 1: Final Testing in Development

```bash
# Activate virtual environment
venv\Scripts\activate

# Run application
python main.py

# Test with developer key
License: KKP-2026-DEV-MASTER-OVERRIDE
```

**Test all features**:
- [ ] Dashboard displays correctly
- [ ] Add/Edit/Delete medicines works
- [ ] Search and filters function
- [ ] Expiry color coding shows (red/yellow)
- [ ] POS cart operations work
- [ ] Discount calculations correct
- [ ] Invoice PDF generates and opens
- [ ] Reports generate correctly
- [ ] Settings save properly
- [ ] Backup creates file
- [ ] Restore works from backup
- [ ] License activation window appears on first run

### Step 2: Generate License Keys

```bash
python generate_license.py
```

**Generate keys for your clients**:
- For 1-year licenses: Select option 1
- For lifetime licenses: Select option 2
- For bulk generation: Select option 3

**Save keys securely**:
- Store in password-protected file
- Maintain client-key registry
- Keep developer override key confidential

**Example keys**:
```
KKP-2026-A1B2-1YR          # 1 year
KKP-2026-X9Y8-LIFETIME     # Lifetime
KKP-2026-DEV-MASTER-OVERRIDE  # Developer (DO NOT DISTRIBUTE)
```

### Step 3: Build Production Executable

#### Option A: Secure Build (Recommended) ⭐

```bash
python build_secure.py
```

**This will**:
1. Obfuscate code with PyArmor
2. Build single-file executable
3. Output: `dist_final/KKPharmacy.exe`

**Advantages**:
- ✅ Source code protected
- ✅ Cannot be decompiled
- ✅ Commercial-grade security
- ✅ Ready for client distribution

#### Option B: Simple Build (Development/Testing)

```bash
python build_simple.py
```

**This will**:
1. Build single-file executable
2. Output: `dist/KKPharmacy.exe`

**Note**: Source code can be extracted from simple build.

### Step 4: Test Executable on Clean Machine

**Requirements**:
- Fresh Windows 10/11 installation
- No Python installed
- No development tools

**Testing procedure**:
1. Copy `KKPharmacy.exe` to test machine
2. Double-click to run
3. License activation window should appear
4. Enter a generated license key
5. Test all features:
   - [ ] Dashboard loads
   - [ ] Add sample medicine
   - [ ] Create test invoice
   - [ ] Generate PDF (verify it opens)
   - [ ] Create backup
   - [ ] View reports
   - [ ] Update settings

**Common issues**:
- **PDF doesn't open**: Check default PDF viewer
- **Database error**: Check write permissions
- **License fails**: Verify system date/time

### Step 5: Package for Distribution

#### Create distribution folder:

```
KKPharmacy_v1.0/
├── KKPharmacy.exe          # The executable
├── QUICKSTART.md           # User guide
├── README.md               # Full documentation
└── LICENSE.txt             # License agreement (create if needed)
```

#### Create ZIP archive:
```bash
# On Windows
Compress-Archive -Path KKPharmacy_v1.0 -DestinationPath KKPharmacy_v1.0.zip

# Or use 7-Zip, WinRAR, etc.
```

### Step 6: Client Onboarding Process

#### 6.1 Pre-Installation Communication

**Email template**:
```
Subject: KK Pharmacy Management System - Installation

Dear [Client],

Thank you for choosing KK Pharmacy Management System.

Installation Steps:
1. Extract the attached ZIP file
2. Run KKPharmacy.exe
3. When prompted, note your Machine ID
4. Reply to this email with your Machine ID
5. We will provide your license key within 24 hours

System Requirements:
- Windows 10 or 11
- 4 GB RAM minimum
- 500 MB free space

For support: support@kkpharmacy.com

Best regards,
KK Solutions Team
```

#### 6.2 Collect Machine ID

When client runs application for first time:
- License window displays their **Machine ID**
- Client shares this ID with you
- You generate license bound to that machine

#### 6.3 Generate Client-Specific License

```bash
python generate_license.py

# Select duration (1YR or LIFETIME)
# Note: Each key is unique, record which client gets which key
```

**Maintain registry**:
```
Client Name | Machine ID | License Key | Issue Date | Expiry
-----------------------------------------------------------------------
ABC Pharmacy | 1A2B3C4D5E6F | KKP-2026-AB12-1YR | 2026-03-05 | 2027-03-05
XYZ Medical  | 9Z8Y7X6W5V4U | KKP-2026-XY34-LIFETIME | 2026-03-05 | Lifetime
```

#### 6.4 Provide License Key to Client

**Email template**:
```
Subject: Your KK Pharmacy License Key

Dear [Client],

Your license key is ready:

License Key: KKP-2026-XXXX-1YR
Valid Until: March 5, 2027

Activation Instructions:
1. Open KKPharmacy application
2. Enter the license key above
3. Click "Activate License"
4. Start managing your pharmacy!

Important Notes:
- This license is bound to your specific computer
- Keep this key secure
- Contact us for hardware changes or re-activation

Support: support@kkpharmacy.com

Best regards,
KK Solutions Team
```

### Step 7: Post-Deployment Support

#### Common Client Questions

**Q: Can I use this on multiple computers?**
A: Each license is bound to one machine. Purchase additional licenses for more computers.

**Q: What happens after 1 year?**
A: For 1YR licenses, purchase renewal. Lifetime licenses never expire.

**Q: I changed my hardware, now it won't activate.**
A: Contact support with your old Machine ID and new Machine ID for re-activation.

**Q: How do I backup my data?**
A: Go to Settings → Database Management → Create Backup

**Q: The application won't start.**
A: Check system date/time, verify license hasn't expired, contact support.

#### Technical Support Checklist

For client issues:
1. **Verify license status**
   - Check expiry date
   - Confirm machine ID matches
   - Test with developer key if needed

2. **Check system requirements**
   - Windows version
   - Available RAM
   - Disk space

3. **Test on your machine**
   - Reproduce the issue
   - Check error logs
   - Test with same data

4. **Remote support**
   - TeamViewer/AnyDesk
   - Screen sharing
   - Guided walkthrough

### Step 8: Updates & Maintenance

#### Releasing Updates

**Version numbering**: 1.0.0 → 1.0.1 (bug fixes) → 1.1.0 (new features) → 2.0.0 (major changes)

**Update process**:
1. Make changes to source code
2. Update version in `main.py`
3. Build new executable
4. Test thoroughly
5. Notify clients
6. Provide download link
7. Licenses remain valid (no re-activation needed for same machine)

#### Database Migration

If database schema changes:
1. Write migration script
2. Test on backup data
3. Provide clear instructions
4. Offer migration support

---

## Distribution Channels

### Option 1: Direct Distribution
- Email ZIP file directly to clients
- Personal delivery via USB drive
- Secure file sharing (Dropbox, Google Drive with password)

### Option 2: Download Portal
- Create simple website
- Provide download link after purchase
- Include license key delivery system

### Option 3: Installer Creation (Advanced)
Use tools like:
- Inno Setup
- NSIS (Nullsoft Scriptable Install System)
- Advanced Installer

Benefits:
- Professional installation wizard
- Desktop shortcuts
- Start menu entries
- Uninstaller

---

## Security Best Practices

### ✅ DO:
- Generate unique license for each client
- Maintain license registry
- Use secure build (PyArmor) for distribution
- Keep developer override key confidential
- Test on clean machine before shipping
- Provide backup instructions to clients
- Monitor for license violations

### ❌ DON'T:
- Share developer override key with clients
- Use same license for multiple clients
- Distribute source code
- Skip testing on clean machine
- Forget to maintain client records
- Ignore support requests

---

## Pricing Suggestions (Example)

| License Type | Price | Support | Best For |
|--------------|-------|---------|----------|
| 1-Year | $299 | 1 year | Small pharmacies |
| Lifetime | $899 | Lifetime | Growing businesses |
| Enterprise (5 machines) | $3,999 | Priority | Pharmacy chains |

---

## Legal Considerations

### License Agreement

Create `LICENSE.txt`:
```
KK PHARMACY MANAGEMENT SYSTEM
END USER LICENSE AGREEMENT (EULA)

1. LICENSE GRANT
   This software is licensed, not sold.

2. RESTRICTIONS
   - One license per computer
   - No reverse engineering
   - No redistribution
   - No resale

3. WARRANTY DISCLAIMER
   Software provided "AS IS"

4. LIMITATION OF LIABILITY
   [Your liability terms]

5. TERM AND TERMINATION
   License valid until expiry or termination

© 2026 KK Solutions. All rights reserved.
```

---

## Monitoring & Analytics

### Track:
- Number of licenses issued
- Active vs. expired licenses
- Support tickets
- Feature requests
- Bug reports

### Client Feedback:
- Satisfaction surveys
- Feature requests
- Usability feedback
- Performance issues

---

## Troubleshooting Guide for Clients

Provide this to all clients:

### Application won't start
1. Check system date/time is correct
2. Verify Windows version (10 or 11)
3. Run as Administrator
4. Contact support

### License activation fails
1. Double-check license key format
2. Ensure no extra spaces
3. Verify internet date/time
4. Contact support with Machine ID

### PDF doesn't generate
1. Check `invoices` folder exists
2. Verify write permissions
3. Install PDF viewer
4. Contact support

### Database errors
1. Check disk space
2. Verify file permissions
3. Restore from backup
4. Contact support

---

## Success Metrics

Track these KPIs:
- Number of installations
- Active users
- Support tickets resolved
- Client satisfaction
- Renewal rate (for 1YR licenses)
- Feature adoption

---

## Final Checklist Before Going Live

- [ ] Executable tested on 3+ different machines
- [ ] License activation tested with real keys
- [ ] All features working in executable
- [ ] PDF generation works correctly
- [ ] Backup/restore tested
- [ ] Documentation proofread
- [ ] License keys generated and secured
- [ ] Support email set up
- [ ] Client registry prepared
- [ ] Pricing decided
- [ ] Payment method ready
- [ ] License agreement prepared
- [ ] Marketing materials ready

---

## 🎉 You're Ready to Deploy!

Your KK Pharmacy Management System is production-ready and secure. Follow this guide for successful deployment and happy clients!

**For questions or support during deployment:**
- Review PROJECT_SUMMARY.md
- Check README.md for technical details
- Refer to SETUP_GUIDE.md for setup steps

**Good luck with your deployment! 🚀**

---

**Version**: 1.0.0
**Last Updated**: March 2026
**Status**: Production Ready ✅