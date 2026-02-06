#!/usr/bin/env python3
"""
Inbox Monitor - Mail.tm API Client
Monitors temporary email inbox and logs messages
"""

import json
import os
import urllib.request
import ssl
from datetime import datetime

# Paths (relative to workspace)
CREDS_PATH = "accounts/temp_email.json"
EXPORT_PATH = "exports/inbox_log.json"
API_ENDPOINT = "https://api.mail.tm/messages"

def load_credentials():
    """Load credentials from JSON file"""
    try:
        with open(CREDS_PATH, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"❌ Credentials file not found: {CREDS_PATH}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ Invalid JSON in credentials file: {e}")
        return None

def fetch_inbox(token):
    """Fetch messages from mail.tm API"""
    # Create SSL context that ignores certificate verification (for testing)
    ssl_context = ssl.create_default_context()
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE
    
    headers = {
        'Authorization': f'Bearer {token}',
        'Accept': 'application/json'
    }
    
    req = urllib.request.Request(API_ENDPOINT, headers=headers, method='GET')
    
    try:
        with urllib.request.urlopen(req, context=ssl_context, timeout=30) as response:
            data = json.loads(response.read().decode('utf-8'))
            return data
    except urllib.error.HTTPError as e:
        print(f"❌ HTTP Error {e.code}: {e.reason}")
        try:
            error_body = e.read().decode('utf-8')
            print(f"   Response: {error_body}")
        except:
            pass
        return None
    except Exception as e:
        print(f"❌ Error fetching inbox: {e}")
        return None

def save_inbox_log(data, account_info):
    """Save inbox data to JSON file with metadata"""
    # Handle both list response and dict with hydra:member
    if isinstance(data, list):
        messages = data
    elif isinstance(data, dict):
        messages = data.get("hydra:member", [])
    else:
        messages = []
    
    log_entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "account": {
            "address": account_info.get("address", "unknown"),
            "id": account_info.get("id", "unknown")
        },
        "api_endpoint": API_ENDPOINT,
        "message_count": len(messages),
        "messages": messages,
        "raw_response": data
    }
    
    # Ensure exports directory exists
    os.makedirs(os.path.dirname(EXPORT_PATH), exist_ok=True)
    
    with open(EXPORT_PATH, 'w') as f:
        json.dump(log_entry, f, indent=2)
    
    print(f"✅ Inbox log saved to: {EXPORT_PATH}")
    print(f"📧 Account: {log_entry['account']['address']}")
    print(f"📨 Messages found: {log_entry['message_count']}")

def main():
    print("=" * 50)
    print("📬 Inbox Monitor - Mail.tm API")
    print("=" * 50)
    
    # Load credentials
    creds = load_credentials()
    if not creds:
        print("\n⚠️  No valid credentials found.")
        print("   Expected file: accounts/temp_email.json")
        print("   Format: {\"token\": {\"jwt\": \"...\"}, \"account\": {...}}")
        return
    
    # Extract token
    token = creds.get("token", {}).get("jwt")
    if not token:
        print("\n⚠️  No JWT token found in credentials.")
        print("   Expected path: token.jwt")
        return
    
    account_info = creds.get("account", {})
    print(f"\n🔑 Token loaded for: {account_info.get('address', 'unknown')}")
    
    # Fetch inbox
    print(f"\n🌐 Fetching from: {API_ENDPOINT}")
    inbox_data = fetch_inbox(token)
    
    if inbox_data is not None:
        save_inbox_log(inbox_data, account_info)
        print("\n✅ Inbox monitoring complete!")
    else:
        print("\n❌ Failed to fetch inbox data")

if __name__ == "__main__":
    main()
