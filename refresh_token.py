"""
Token Refresh Utility for KK Pharmacy Backup System

This script helps refresh or regenerate the OAuth token for Google Drive backups.
Run this script when you encounter token expiration errors.

Usage:
    python refresh_token.py

This will:
1. Try to refresh the existing token
2. If refresh fails, open browser for re-authentication
3. Save the new token in JSON format (more portable)
"""

import os
import sys
import json
import pickle
from pathlib import Path

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ['https://www.googleapis.com/auth/drive.file']
CREDENTIALS_FILE = 'oauth_credentials.json'
TOKEN_FILE = 'token.json'


def load_existing_token():
    """Load existing token from file (supports both pickle and JSON formats)."""
    if not os.path.exists(TOKEN_FILE):
        return None
    
    # Try JSON format first
    try:
        with open(TOKEN_FILE, 'r') as f:
            token_data = json.load(f)
            return Credentials.from_authorized_user_info(token_data, SCOPES)
    except (json.JSONDecodeError, ValueError):
        pass
    
    # Try pickle format
    try:
        with open(TOKEN_FILE, 'rb') as f:
            return pickle.load(f)
    except Exception as e:
        print(f"Could not load existing token: {e}")
    
    return None


def save_token_as_json(creds):
    """Save credentials to token file in JSON format."""
    token_data = {
        'token': creds.token,
        'refresh_token': creds.refresh_token,
        'token_uri': creds.token_uri,
        'client_id': creds.client_id,
        'client_secret': creds.client_secret,
        'scopes': list(creds.scopes) if creds.scopes else SCOPES
    }
    
    with open(TOKEN_FILE, 'w') as f:
        json.dump(token_data, f, indent=2)
    
    print(f"✅ Token saved to {TOKEN_FILE}")


def refresh_or_authenticate():
    """Refresh existing token or perform new authentication."""
    creds = load_existing_token()
    
    if creds:
        print(f"Found existing token")
        print(f"  Token valid: {creds.valid}")
        print(f"  Token expired: {creds.expired}")
        print(f"  Has refresh token: {creds.refresh_token is not None}")
        
        if creds.valid:
            print("\n✅ Token is still valid!")
            # Convert to JSON format if needed
            save_token_as_json(creds)
            return creds
        
        if creds.expired and creds.refresh_token:
            print("\nAttempting to refresh token...")
            try:
                creds.refresh(Request())
                print("✅ Token refreshed successfully!")
                save_token_as_json(creds)
                return creds
            except Exception as e:
                print(f"❌ Token refresh failed: {e}")
                print("\nWill need to re-authenticate via browser...")
    
    # Need to authenticate via browser
    if not os.path.exists(CREDENTIALS_FILE):
        print(f"\n❌ Error: {CREDENTIALS_FILE} not found!")
        print("   Please ensure oauth_credentials.json is in the current directory.")
        return None
    
    print("\n🌐 Opening browser for Google authentication...")
    print("   Please sign in and grant access to Google Drive.")
    
    try:
        flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
        creds = flow.run_local_server(port=0)
        print("\n✅ Authentication successful!")
        save_token_as_json(creds)
        return creds
    except Exception as e:
        print(f"\n❌ Authentication failed: {e}")
        return None


def test_drive_access(creds):
    """Test that we can access Google Drive."""
    print("\n🔍 Testing Google Drive access...")
    try:
        service = build('drive', 'v3', credentials=creds)
        results = service.files().list(pageSize=1, fields="files(id, name)").execute()
        print("✅ Google Drive access confirmed!")
        return True
    except Exception as e:
        print(f"❌ Drive access test failed: {e}")
        return False


def main():
    print("="*60)
    print("KK Pharmacy - Google Drive Token Refresh Utility")
    print("="*60)
    print()
    
    creds = refresh_or_authenticate()
    
    if creds:
        test_drive_access(creds)
        print("\n" + "="*60)
        print("Token refresh complete!")
        print(f"Token file: {os.path.abspath(TOKEN_FILE)}")
        print("\nYou can now run the main application.")
        print("="*60)
    else:
        print("\n" + "="*60)
        print("Token refresh failed!")
        print("Please check your internet connection and try again.")
        print("="*60)
        sys.exit(1)


if __name__ == "__main__":
    main()
