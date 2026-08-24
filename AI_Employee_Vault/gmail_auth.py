#!/usr/bin/env python3
"""
Gmail OAuth2 Authentication Script

Run this script to authenticate with Gmail API and generate a token file.
The token will be saved to token.json in the vault directory.

Usage:
    uv run python gmail_auth.py

Requirements:
    1. Download credentials.json from Google Cloud Console
    2. Place it in the parent directory or specify path
    3. Run this script
    4. Follow the authorization URL
    5. Paste the authorization code
"""
import os
import pickle
import json
from pathlib import Path
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.compose',
    'https://www.googleapis.com/auth/gmail.modify'
]


def authenticate(credentials_path: str = None, vault_path: str = None):
    """
    Authenticate with Gmail API and save token.

    Args:
        credentials_path: Path to credentials.json
        vault_path: Path to vault directory (for token.json)
    """
    # Set default paths
    if vault_path is None:
        vault_path = Path(__file__).parent
    else:
        vault_path = Path(vault_path)

    if credentials_path is None:
        credentials_path = vault_path.parent / 'credentials.json'
    else:
        credentials_path = Path(credentials_path)

    token_path = vault_path / 'token.json'

    print("=" * 60)
    print("GMAIL OAUTH2 AUTHENTICATION")
    print("=" * 60)
    print()

    # Check credentials file
    if not credentials_path.exists():
        print(f"❌ Error: credentials.json not found at {credentials_path}")
        print()
        print("Please download it from Google Cloud Console:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail API")
        print("4. Create OAuth 2.0 credentials (Desktop app)")
        print("5. Download the credentials.json file")
        print(f"6. Place it at: {credentials_path}")
        return False

    print(f"✅ Found credentials.json")
    print(f"📂 Vault path: {vault_path}")
    print(f"📂 Token will be saved to: {token_path}")
    print()

    creds = None

    # Try to load existing token
    if token_path.exists():
        print("📄 Found existing token.json")
        try:
            with open(token_path, 'r') as f:
                token_data = json.load(f)
                creds = Credentials(
                    token=token_data.get('token'),
                    refresh_token=token_data.get('refresh_token'),
                    token_uri=token_data.get('token_uri'),
                    client_id=token_data.get('client_id'),
                    client_secret=token_data.get('client_secret'),
                    scopes=SCOPES
                )
        except Exception as e:
            print(f"⚠️  Error loading token: {e}")
            token_path.unlink()
            creds = None

    # Refresh or create new credentials
    if creds and creds.valid:
        print("✅ Existing token is valid!")
        return True

    if creds and creds.expired and creds.refresh_token:
        print("🔄 Refreshing expired token...")
        try:
            creds.refresh(Request())
            print("✅ Token refreshed successfully!")

            # Save updated token
            with open(token_path, 'w') as f:
                json.dump({
                    'token': creds.token,
                    'refresh_token': creds.refresh_token,
                    'token_uri': creds.token_uri,
                    'client_id': creds.client_id,
                    'client_secret': creds.client_secret,
                    'scopes': creds.scopes
                }, f, indent=2)

            print(f"💾 Token saved to: {token_path}")
            return True

        except Exception as e:
            print(f"❌ Token refresh failed: {e}")
            creds = None

    # Start OAuth2 flow
    print("🌐 Starting OAuth2 authorization flow...")
    print()

    flow = InstalledAppFlow.from_client_secrets_file(
        credentials_path, SCOPES
    )

    print("📋 Authorization URL will open in your browser")
    print("If browser doesn't open, copy the URL from the console")
    print()

    try:
        # Run local server for OAuth2 callback
        creds = flow.run_local_server(
            port=0,
            open_browser=True,
            authorization_prompt_message=(
                '\n🔗 Open this URL in your browser:\n{url}\n'
                '\nAfter authorization, you will be redirected to localhost.'
            )
        )

        print()
        print("✅ Authentication successful!")

        # Save token
        with open(token_path, 'w') as f:
            json.dump({
                'token': creds.token,
                'refresh_token': creds.refresh_token,
                'token_uri': creds.token_uri,
                'client_id': creds.client_id,
                'client_secret': creds.client_secret,
                'scopes': creds.scopes
            }, f, indent=2)

        print(f"💾 Token saved to: {token_path}")
        print()
        print("=" * 60)
        print("AUTHENTICATION COMPLETE!")
        print("=" * 60)
        print()
        print("Next steps:")
        print("1. Update .env file with your Gmail address")
        print("2. Run: uv run python gmail_watcher.py")
        print()

        return True

    except Exception as e:
        print(f"❌ Authentication error: {e}")
        print()
        print("Manual authorization:")
        print(f"1. Visit: {flow.authorization_url()}")
        print("2. Authorize the application")
        print("3. Copy the authorization code")
        print("4. Run the script again and enter the code")
        return False


if __name__ == '__main__':
    import sys

    creds_path = sys.argv[1] if len(sys.argv) > 1 else None
    vault_path = sys.argv[2] if len(sys.argv) > 2 else None

    success = authenticate(creds_path, vault_path)

    if not success:
        sys.exit(1)
