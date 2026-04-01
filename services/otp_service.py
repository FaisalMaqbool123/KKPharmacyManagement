"""
OTP Service Module
Handles OTP generation and verification for secure operations (backup/restore).
Supports both Email OTP and TOTP (Google Authenticator).
"""

import smtplib
import random
import pyotp
from email.message import EmailMessage
from typing import Optional, Tuple


class OTPService:
    """Manages OTP generation and verification."""

    def __init__(self):
        """Initialize OTP service."""
        # Email OTP storage
        self.current_email_otp: Optional[str] = None

        # TOTP Secret Key (store this securely in database/config)
        # Generated using: pyotp.random_base32()
        self.totp_secret = "YQXY33MJCAHBKVVXXIB5FKPHFAEGR6MP"  # Your unique secret

        # Email configuration (update with your Gmail credentials)
        self.smtp_email = "muhammadfaisal4054@gmail.com"
        self.smtp_password = "your-16-char-app-password-here"  # REPLACE with Google App Password (without spaces)

    # ============== EMAIL OTP Methods ==============

    def send_email_otp(self, receiver_email: str) -> Tuple[bool, str]:
        """
        Send OTP via email.

        Args:
            receiver_email: Recipient email address

        Returns:
            Tuple[bool, str]: (Success status, Error message if failed)
        """
        try:
            # Generate 6-digit OTP
            self.current_email_otp = str(random.randint(100000, 999999))

            # Create email message
            msg = EmailMessage()
            msg.set_content(
                f"Your KK Pharmacy Management System Security Code is:\n\n"
                f"{self.current_email_otp}\n\n"
                f"This code is valid for 5 minutes.\n"
                f"If you didn't request this, please ignore this email."
            )
            msg['Subject'] = "🔐 Security Code for Backup/Restore Operation"
            msg['From'] = self.smtp_email
            msg['To'] = receiver_email

            # Send email via Gmail SMTP
            with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                smtp.login(self.smtp_email, self.smtp_password)
                smtp.send_message(msg)

            print(f"✅ OTP sent to {receiver_email}")
            return True, ""

        except smtplib.SMTPAuthenticationError:
            error_msg = "Email authentication failed. Check your email/password configuration."
            print(f"❌ {error_msg}")
            return False, error_msg

        except Exception as e:
            error_msg = f"Failed to send email: {str(e)}"
            print(f"❌ {error_msg}")
            return False, error_msg

    def verify_email_otp(self, user_input: str) -> bool:
        """
        Verify email OTP entered by user.

        Args:
            user_input: OTP code entered by user

        Returns:
            bool: True if OTP is valid, False otherwise
        """
        if not self.current_email_otp:
            return False

        is_valid = user_input.strip() == self.current_email_otp

        # Clear OTP after verification (one-time use)
        if is_valid:
            self.current_email_otp = None

        return is_valid

    # ============== TOTP (Google Authenticator) Methods ==============

    def get_totp_secret(self) -> str:
        """
        Get the TOTP secret key.

        Returns:
            str: TOTP secret key
        """
        return self.totp_secret

    def get_totp_provisioning_uri(self, account_name: str = "admin@pharmacy") -> str:
        """
        Get provisioning URI for QR code generation.
        Use this to generate QR code for Google Authenticator setup.

        Args:
            account_name: Account identifier

        Returns:
            str: Provisioning URI for QR code
        """
        totp = pyotp.TOTP(self.totp_secret)
        return totp.provisioning_uri(
            name=account_name,
            issuer_name="KK Pharmacy System"
        )

    def get_current_totp(self) -> str:
        """
        Get current valid TOTP code (for testing/debugging).

        Returns:
            str: Current 6-digit TOTP code
        """
        totp = pyotp.TOTP(self.totp_secret)
        return totp.now()

    def verify_totp(self, user_code: str) -> bool:
        """
        Verify TOTP code from Google Authenticator.

        Args:
            user_code: 6-digit code from authenticator app

        Returns:
            bool: True if code is valid, False otherwise
        """
        totp = pyotp.TOTP(self.totp_secret)
        # verify() with valid_window=0 means ONLY the current 30-second window is valid
        # This is strict but secure - user must enter the code currently shown
        # If time sync is an issue, user should sync their phone's time
        return totp.verify(user_code.strip(), valid_window=0)

    # ============== Configuration Methods ==============

    def configure_email(self, smtp_email: str, smtp_password: str) -> None:
        """
        Configure email credentials.

        Args:
            smtp_email: Gmail address
            smtp_password: Gmail app password
        """
        self.smtp_email = smtp_email
        self.smtp_password = smtp_password

    def configure_totp_secret(self, secret: str) -> None:
        """
        Configure TOTP secret key.

        Args:
            secret: TOTP secret key (base32 encoded)
        """
        self.totp_secret = secret

    @staticmethod
    def generate_new_totp_secret() -> str:
        """
        Generate a new TOTP secret key.
        Use this once during setup and save it securely.

        Returns:
            str: New TOTP secret key
        """
        return pyotp.random_base32()