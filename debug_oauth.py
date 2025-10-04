#!/usr/bin/env python3
"""
Debug script for testing Snac2 OAuth endpoints directly.
Run this to diagnose OAuth issues without the full TUI.
"""

import asyncio
import httpx
import sys

async def test_endpoints(host):
    """Test various Snac2 endpoints."""
    print(f"\n{'='*60}")
    print(f"Testing Snac2 instance: {host}")
    print(f"{'='*60}\n")
    
    # Ensure https
    if not host.startswith("http://") and not host.startswith("https://"):
        host = f"https://{host}"
    
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        # Test 1: Check if instance is reachable
        print("1. Testing instance reachability...")
        try:
            response = await client.get(f"{host}")
            print(f"   ✅ Instance reachable (Status: {response.status_code})")
        except Exception as e:
            print(f"   ❌ Instance not reachable: {e}")
            return
        
        # Test 2: Check /api/v1/apps endpoint
        print("\n2. Testing /api/v1/apps endpoint...")
        try:
            data = {
                "client_name": "snac.py Debug Test",
                "redirect_uris": "urn:ietf:wg:oauth:2.0:oob",
                "scopes": "read write follow",
                "website": "https://github.com/dhrm1k/snac.py"
            }
            response = await client.post(f"{host}/api/v1/apps", data=data)
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:300]}")
            
            if response.status_code == 200:
                app_data = response.json()
                print(f"   ✅ App registration successful!")
                print(f"   Client ID: {app_data.get('client_id', 'MISSING')[:30]}...")
                print(f"   Client Secret: {app_data.get('client_secret', 'MISSING')[:30]}...")
                return app_data
            else:
                print(f"   ❌ App registration failed")
                return None
        except Exception as e:
            print(f"   ❌ Error: {e}")
            return None
        
        # Test 3: Check /oauth/authorize endpoint exists
        print("\n3. Testing /oauth/authorize endpoint...")
        try:
            response = await client.get(f"{host}/oauth/authorize")
            print(f"   Status: {response.status_code}")
            if response.status_code in [200, 302, 400]:  # 400 is OK (missing params)
                print(f"   ✅ OAuth authorize endpoint exists")
            else:
                print(f"   ⚠️  Unexpected status")
        except Exception as e:
            print(f"   ❌ Error: {e}")
        
        # Test 4: Check /oauth/token endpoint
        print("\n4. Testing /oauth/token endpoint...")
        try:
            # This will fail (no valid code) but tells us if endpoint exists
            response = await client.post(f"{host}/oauth/token", data={
                "grant_type": "authorization_code",
                "code": "test",
                "client_id": "test",
                "client_secret": "test",
                "redirect_uri": "urn:ietf:wg:oauth:2.0:oob"
            })
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
            if response.status_code in [400, 401]:  # Expected (invalid creds)
                print(f"   ✅ OAuth token endpoint exists")
            else:
                print(f"   ⚠️  Unexpected status")
        except Exception as e:
            print(f"   ❌ Error: {e}")

async def main():
    print("Snac2 OAuth Debug Tool")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        host = sys.argv[1]
    else:
        host = input("Enter your Snac2 instance URL: ").strip()
    
    if not host:
        print("No host provided!")
        return
    
    await test_endpoints(host)
    
    print(f"\n{'='*60}")
    print("Debug complete!")
    print("=" * 60)
    print("\nIf all tests pass, the OAuth endpoints are working.")
    print("If app registration fails, check your Snac2 server logs.")
    print("\nTo see detailed OAuth flow, run: python snac_client.py")
    print("(It will show [DEBUG] messages in the terminal)")

if __name__ == "__main__":
    asyncio.run(main())
