#!/usr/bin/env python3
"""
Test OAuth implementation without running the full TUI.
Useful for debugging the OAuth flow.
"""

import asyncio
import httpx
from pathlib import Path

REDIRECT_URI = "http://localhost:8080/callback"
SCOPES = "read write follow"

async def test_app_registration(host):
    """Test if we can register an application."""
    url = f"{host}/api/v1/apps"
    data = {
        "client_name": "snac.py Terminal Client (Test)",
        "redirect_uris": REDIRECT_URI,
        "scopes": SCOPES,
        "website": "https://github.com/dhrm1k/snac.py"
    }
    
    print(f"Testing app registration at: {url}")
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(url, data=data)
            response.raise_for_status()
            app_data = response.json()
            print("✅ App registration successful!")
            print(f"   Client ID: {app_data['client_id'][:20]}...")
            print(f"   Client Secret: {app_data['client_secret'][:20]}...")
            return app_data['client_id'], app_data['client_secret']
    except Exception as e:
        print(f"❌ App registration failed: {e}")
        return None, None

async def test_timeline_access(host, token):
    """Test if we can access the timeline with the token."""
    url = f"{host}/api/v1/timelines/home"
    headers = {"Authorization": f"Bearer {token}"}
    
    print(f"\nTesting timeline access at: {url}")
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            posts = response.json()
            print(f"✅ Timeline access successful!")
            print(f"   Retrieved {len(posts)} posts")
            return True
    except Exception as e:
        print(f"❌ Timeline access failed: {e}")
        return False

async def main():
    print("=== OAuth Implementation Test ===\n")
    
    # Test with saved credentials if they exist
    config_file = Path.home() / ".config" / "snac-py" / "credentials.json"
    
    if config_file.exists():
        import json
        with open(config_file, "r") as f:
            creds = json.load(f)
        
        print(f"Found saved credentials for: {creds['host']}")
        await test_timeline_access(creds['host'], creds['token'])
    else:
        print("No saved credentials found.")
        print("Please enter your instance URL to test app registration:")
        host = input("Instance URL: ").strip().rstrip("/")
        
        if host:
            await test_app_registration(host)
            print("\n⚠️  Note: To test the full OAuth flow, run snac_client.py")

if __name__ == "__main__":
    asyncio.run(main())
