"""
Gmail Watcher for AI Employee System

Monitors Gmail inbox for new unread emails and creates action files in Needs_Action folder.
Uses Gmail API with OAuth2 authentication.

Setup:
1. Enable Gmail API in Google Cloud Console
2. Download credentials.json
3. Run: uv run python gmail_auth.py to authenticate
4. Token will be saved to token.json
"""
import os
import pickle
from pathlib import Path
from datetime import datetime
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from dotenv import load_dotenv

from base_watcher import BaseWatcher

# Load environment variables
load_dotenv()

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.compose',
    'https://www.googleapis.com/auth/gmail.modify'
]


class GmailWatcher(BaseWatcher):
    """Watcher for Gmail inbox monitoring."""

    def __init__(self, vault_path: str, credentials_path: str = None):
        """
        Initialize the Gmail watcher.

        Args:
            vault_path: Path to the Obsidian vault
            credentials_path: Path to credentials.json (default: parent directory of vault)
        """
        super().__init__(vault_path, check_interval=120)  # Check every 2 minutes
        
        self.vault_path = Path(vault_path)
        
        # Set credentials path
        if credentials_path:
            self.credentials_path = Path(credentials_path)
        else:
            # Default to parent directory
            self.credentials_path = self.vault_path.parent / 'credentials.json'
        
        # Token file location
        self.token_path = self.vault_path / 'token.json'
        
        # Track processed message IDs to avoid duplicates
        self.processed_ids = set()
        
        # Load processed IDs from cache file if exists
        self.cache_file = self.vault_path / '.gmail_cache.pkl'
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'rb') as f:
                    self.processed_ids = pickle.load(f)
            except Exception as e:
                self.logger.warning(f'Could not load cache file: {e}')
        
        # Initialize Gmail service
        self.service = self._authenticate()
        
        # Email categorization keywords
        self.vip_contacts = os.getenv('VIP_CONTACTS', '').split(',')
        self.urgent_keywords = ['urgent', 'asap', 'emergency', 'immediately', 'critical']
        self.invoice_keywords = ['invoice', 'payment', 'bill', 'receipt', 'due']
        self.meeting_keywords = ['meeting', 'schedule', 'calendar', 'invite', 'zoom', 'teams']

    def _authenticate(self):
        """Authenticate with Gmail API and return service object."""
        creds = None
        
        # Load token if exists
        if self.token_path.exists():
            try:
                with open(self.token_path, 'r') as f:
                    token_data = f.read()
                    creds = Credentials.from_authorized_user_info(
                        pickle.loads(token_data.encode()) if isinstance(token_data, str) else eval(token_data),
                        SCOPES
                    )
            except Exception as e:
                self.logger.error(f'Error loading token: {e}')
                self.token_path.unlink()
        
        # Refresh or create new credentials
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    self.logger.error(f'Token refresh failed: {e}')
                    creds = None
            
            if not creds:
                self.logger.info('Starting OAuth2 flow...')
                if not self.credentials_path.exists():
                    raise FileNotFoundError(
                        f'credentials.json not found at {self.credentials_path}\n'
                        'Please download it from Google Cloud Console.'
                    )
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, SCOPES
                )
                creds = flow.run_local_server(port=0, open_browser=False)
                
                # Save token
                with open(self.token_path, 'w') as f:
                    import json
                    f.write(json.dumps({
                        'token': creds.token,
                        'refresh_token': creds.refresh_token,
                        'token_uri': creds.token_uri,
                        'client_id': creds.client_id,
                        'client_secret': creds.client_secret,
                        'scopes': creds.scopes
                    }))
                
                self.logger.info('Authentication successful! Token saved.')
        
        # Build Gmail service
        return build('gmail', 'v1', credentials=creds)

    def check_for_updates(self) -> list:
        """
        Check for new unread emails in Gmail.

        Returns:
            List of new message IDs
        """
        try:
            # Fetch unread messages
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=20
            ).execute()
            
            messages = results.get('messages', [])
            
            # Filter out already processed messages
            new_messages = [
                msg for msg in messages 
                if msg['id'] not in self.processed_ids
            ]
            
            return new_messages
            
        except Exception as e:
            self.logger.error(f'Error checking Gmail: {e}')
            return []

    def categorize_email(self, headers: dict, snippet: str) -> dict:
        """
        Categorize email based on content and sender.

        Returns:
            Dict with category, priority, and tags
        """
        category = 'general'
        priority = 'medium'
        tags = []
        
        sender = headers.get('From', '').lower()
        subject = headers.get('Subject', '').lower()
        snippet = snippet.lower()
        
        # Check for VIP contacts
        for vip in self.vip_contacts:
            if vip and vip.lower() in sender:
                priority = 'high'
                tags.append('vip')
                break
        
        # Check for urgent keywords
        for keyword in self.urgent_keywords:
            if keyword in subject or keyword in snippet:
                priority = 'high'
                tags.append('urgent')
                break
        
        # Categorize by type
        for keyword in self.invoice_keywords:
            if keyword in subject or keyword in snippet:
                category = 'invoice'
                tags.append('finance')
                break
        
        if category == 'general':
            for keyword in self.meeting_keywords:
                if keyword in subject or keyword in snippet:
                    category = 'meeting'
                    tags.append('calendar')
                    break
        
        return {
            'category': category,
            'priority': priority,
            'tags': tags
        }

    def create_action_file(self, message) -> Path:
        """
        Create a markdown action file for the email.

        Args:
            message: Gmail message dict

        Returns:
            Path to created file
        """
        try:
            # Get full message details
            msg = self.service.users().messages().get(
                userId='me', 
                id=message['id'],
                format='full'
            ).execute()
            
            # Extract headers
            headers = {}
            for header in msg['payload']['headers']:
                headers[header['name']] = header['value']
            
            # Get snippet (preview text)
            snippet = msg.get('snippet', '')
            
            # Categorize email
            categorization = self.categorize_email(headers, snippet)
            
            # Get attachments info
            attachments = []
            if 'parts' in msg['payload']:
                for part in msg['payload']['parts']:
                    if part['filename']:
                        attachments.append(part['filename'])
            
            # Create timestamp
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # Create filename
            subject_safe = headers.get('Subject', 'No Subject')[:50]
            subject_safe = ''.join(c for c in subject_safe if c.isalnum() or c in ' -_')
            filename = f'EMAIL_{timestamp}_{subject_safe}.md'
            
            # Create action file
            action_file = self.needs_action / 'Email' / filename
            action_file.parent.mkdir(exist_ok=True)
            
            # Determine suggested actions based on category
            suggested_actions = []
            if categorization['category'] == 'invoice':
                suggested_actions = [
                    'Review invoice details',
                    'Verify amount and due date',
                    'Process payment or forward to accounting',
                    'Archive after processing'
                ]
            elif categorization['category'] == 'meeting':
                suggested_actions = [
                    'Check calendar availability',
                    'Respond with availability',
                    'Add to calendar if confirmed',
                    'Archive after scheduling'
                ]
            else:
                suggested_actions = [
                    'Read email content',
                    'Draft response if needed',
                    'Take appropriate action',
                    'Archive after processing'
                ]
            
            content = f"""---
type: email
gmail_id: {message['id']}
thread_id: {msg.get('threadId', 'N/A')}
from: {headers.get('From', 'Unknown')}
to: {headers.get('To', 'Unknown')}
subject: {headers.get('Subject', 'No Subject')}
received: {headers.get('Date', datetime.now().isoformat())}
priority: {categorization['priority']}
category: {categorization['category']}
tags: {', '.join(categorization['tags']) if categorization['tags'] else 'none'}
status: unread
created: {datetime.now().isoformat()}
---

## Email Details

**From**: `{headers.get('From', 'Unknown')}`
**To**: `{headers.get('To', 'Unknown')}`
**Subject**: {headers.get('Subject', 'No Subject')}
**Date**: {headers.get('Date', 'N/A')}

---

## Email Content

{snippet}

---

## Attachments
{chr(10).join('- ' + att for att in attachments) if attachments else 'No attachments'}

---

## Suggested Actions
{chr(10).join('- [ ] ' + action for action in suggested_actions)}

---

## Response Draft

*Draft your response here...*

---

## Processing Notes

- [ ] Email categorized as **{categorization['category']}**
- [ ] Priority: **{categorization['priority']}**
- [ ] Tags: {', '.join(categorization['tags']) if categorization['tags'] else 'None'}
- [ ] Requires approval to send response

---
*Created by Gmail Watcher*
"""
            
            # Write file
            action_file.write_text(content, encoding='utf-8')
            
            # Mark as processed
            self.processed_ids.add(message['id'])
            
            # Save cache
            with open(self.cache_file, 'wb') as f:
                pickle.dump(self.processed_ids, f)
            
            self.logger.info(f'Created action file: {filename}')
            
            return action_file
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise


def run_gmail_watcher(vault_path: str, credentials_path: str = None):
    """
    Run the Gmail watcher.

    Args:
        vault_path: Path to the Obsidian vault
        credentials_path: Optional path to credentials.json
    """
    watcher = GmailWatcher(vault_path, credentials_path)
    
    print(f"Starting Gmail Watcher...")
    print(f"Monitoring inbox every 2 minutes")
    print(f"Press Ctrl+C to stop")
    
    try:
        watcher.run()
    except KeyboardInterrupt:
        print("\nGmail Watcher stopped by user")


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        vault_path = sys.argv[1]
    else:
        vault_path = Path(__file__).parent
    
    run_gmail_watcher(str(vault_path))
