"""
License Manager Module
Handles license validation, machine fingerprinting, and encryption.
"""

import hashlib
import uuid
import platform
import subprocess
import re
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Tuple
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend
import base64


class LicenseManager:
    """Manages software licensing and activation."""

    LICENSE_DIR = Path("C:/ProgramData/KKPharmacy")
    LICENSE_FILE = LICENSE_DIR / "license.dat"
    DEVELOPER_KEY = "KKP-2026-DEV-MASTER-OVERRIDE"

    def __init__(self):
        """Initialize license manager."""
        self._ensure_license_directory()
        self.machine_id = self._generate_machine_fingerprint()

    def _ensure_license_directory(self) -> None:
        """Create license directory if it doesn't exist."""
        try:
            self.LICENSE_DIR.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"Failed to create license directory: {e}")

    def _generate_machine_fingerprint(self) -> str:
        """
        Generate unique machine fingerprint from hardware identifiers.

        Returns:
            SHA256 hash of machine identifiers
        """
        identifiers = []

        # CPU ID
        try:
            if platform.system() == "Windows":
                output = subprocess.check_output("wmic cpu get processorid", shell=True).decode()
                cpu_id = output.split("\n")[1].strip()
                identifiers.append(cpu_id)
        except:
            pass

        # MAC Address
        try:
            mac = ':'.join(re.findall('..', '%012x' % uuid.getnode()))
            identifiers.append(mac)
        except:
            pass

        # Disk Serial (Windows)
        try:
            if platform.system() == "Windows":
                output = subprocess.check_output("wmic diskdrive get serialnumber", shell=True).decode()
                disk_serial = output.split("\n")[1].strip()
                identifiers.append(disk_serial)
        except:
            pass

        # Fallback to UUID if no hardware identifiers found
        if not identifiers:
            identifiers.append(str(uuid.uuid4()))

        # Combine and hash
        combined = "|".join(identifiers)
        return hashlib.sha256(combined.encode()).hexdigest()

    def _get_encryption_key(self) -> bytes:
        """
        Derive encryption key from machine ID.

        Returns:
            32-byte encryption key
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b'KKPharmacySecureSalt2026',
            iterations=100000,
            backend=default_backend()
        )
        return base64.urlsafe_b64encode(kdf.derive(self.machine_id.encode()))

    def _encrypt_data(self, data: str) -> bytes:
        """
        Encrypt data using AES.

        Args:
            data: Plain text to encrypt

        Returns:
            Encrypted bytes
        """
        key = self._get_encryption_key()
        fernet = Fernet(key)
        return fernet.encrypt(data.encode())

    def _decrypt_data(self, encrypted_data: bytes) -> Optional[str]:
        """
        Decrypt data using AES.

        Args:
            encrypted_data: Encrypted bytes

        Returns:
            Decrypted string or None if decryption fails
        """
        try:
            key = self._get_encryption_key()
            fernet = Fernet(key)
            return fernet.decrypt(encrypted_data).decode()
        except Exception:
            return None

    def validate_license_format(self, license_key: str) -> Tuple[bool, str]:
        """
        Validate license key format.

        Args:
            license_key: License key to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        # Developer override key
        if license_key == self.DEVELOPER_KEY:
            return True, ""

        # Format: KKP-2026-XXXX-1YR or KKP-2026-XXXX-LIFETIME
        pattern = r'^KKP-\d{4}-[A-Z0-9]{4}-(1YR|LIFETIME)$'
        if not re.match(pattern, license_key):
            return False, "Invalid license key format"

        return True, ""

    def parse_license_key(self, license_key: str) -> Optional[dict]:
        """
        Parse license key components.

        Args:
            license_key: License key to parse

        Returns:
            Dictionary with license info or None if invalid
        """
        # Developer override
        if license_key == self.DEVELOPER_KEY:
            return {
                'prefix': 'KKP',
                'year': '2026',
                'code': 'DEVMASTER',
                'duration': 'LIFETIME',
                'is_lifetime': True,
                'is_developer': True
            }

        parts = license_key.split('-')
        if len(parts) != 4:
            return None

        return {
            'prefix': parts[0],
            'year': parts[1],
            'code': parts[2],
            'duration': parts[3],
            'is_lifetime': parts[3] == 'LIFETIME',
            'is_developer': False
        }

    def activate_license(self, license_key: str) -> Tuple[bool, str]:
        """
        Activate license and save to file.

        Args:
            license_key: License key to activate

        Returns:
            Tuple of (success, message)
        """
        # Validate format
        is_valid, error = self.validate_license_format(license_key)
        if not is_valid:
            return False, error

        # Parse key
        license_info = self.parse_license_key(license_key)
        if not license_info:
            return False, "Failed to parse license key"

        # Calculate expiry date
        activation_date = datetime.now()
        if license_info['is_lifetime']:
            expiry_date = datetime(2099, 12, 31)
        else:
            expiry_date = activation_date + timedelta(days=365)

        # Create license data
        license_data = f"{license_key}|{self.machine_id}|{activation_date.isoformat()}|{expiry_date.isoformat()}"

        # Encrypt and save
        try:
            encrypted_data = self._encrypt_data(license_data)
            self.LICENSE_FILE.write_bytes(encrypted_data)
            return True, "License activated successfully"
        except Exception as e:
            return False, f"Failed to save license: {str(e)}"

    def check_license(self) -> Tuple[bool, str]:
        """
        Check if valid license exists.

        Returns:
            Tuple of (is_valid, message)
        """
        # Check if license file exists
        if not self.LICENSE_FILE.exists():
            return False, "No license found"

        # Read and decrypt license
        try:
            encrypted_data = self.LICENSE_FILE.read_bytes()
            decrypted_data = self._decrypt_data(encrypted_data)

            if not decrypted_data:
                return False, "License tampering detected"

            # Parse license data
            parts = decrypted_data.split('|')
            if len(parts) != 4:
                return False, "Invalid license data"

            license_key, stored_machine_id, activation_date_str, expiry_date_str = parts

            # Check machine binding
            if stored_machine_id != self.machine_id:
                return False, "License is bound to different machine"

            # Parse dates
            activation_date = datetime.fromisoformat(activation_date_str)
            expiry_date = datetime.fromisoformat(expiry_date_str)
            current_date = datetime.now()

            # Check date rollback
            if current_date < activation_date:
                return False, "System date tampering detected"

            # Check expiry
            if current_date > expiry_date:
                return False, "License expired"

            # Calculate remaining days
            remaining_days = (expiry_date - current_date).days
            if remaining_days > 36500:  # Lifetime license
                return True, "License valid (Lifetime)"
            else:
                return True, f"License valid ({remaining_days} days remaining)"

        except Exception as e:
            return False, f"License validation failed: {str(e)}"

    def get_machine_id(self) -> str:
        """
        Get machine fingerprint for display.

        Returns:
            Machine ID string
        """
        return self.machine_id[:16].upper()

    def revoke_license(self) -> bool:
        """
        Revoke (delete) current license.

        Returns:
            True if successful
        """
        try:
            if self.LICENSE_FILE.exists():
                self.LICENSE_FILE.unlink()
            return True
        except Exception:
            return False