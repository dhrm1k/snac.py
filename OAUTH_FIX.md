# OAuth Fix: Switched to Out-of-Band Flow

## Problem
The original implementation used `http://localhost:8080/callback` as the redirect URI and tried to run a local HTTP server to capture the authorization code. This caused "server disconnected without sending me response" errors because:

1. Snac2's OAuth implementation may not properly support localhost redirects
2. Port 8080 conflicts were common
3. The local callback server added unnecessary complexity
4. This approach didn't match how successful clients like `toot` work

## Solution
Switched to **out-of-band (OOB) OAuth flow** using `urn:ietf:wg:oauth:2.0:oob` as the redirect URI, exactly like the `toot` client does.

## What Changed

### 1. Redirect URI
**Before:** `http://localhost:8080/callback`
**After:** `urn:ietf:wg:oauth:2.0:oob`

### 2. No More Local Server
**Removed:**
- `OAuthCallbackHandler` class
- `HTTPServer` setup
- Port 8080 binding
- Threading for server
- Callback waiting logic

### 3. User Experience
**Before:**
1. Enter instance URL
2. Click "Login with Browser"
3. Authorize in browser
4. Wait for automatic redirect to localhost
5. App automatically captures code

**After:**
1. Enter instance URL
2. Click "Login with Browser"
3. Authorize in browser
4. **Browser shows authorization code**
5. **Copy code from browser**
6. **Paste code into terminal**
7. Click "Submit Code"

## Benefits

✅ **More Reliable:** No localhost callback means fewer connection issues
✅ **No Port Conflicts:** No need for port 8080
✅ **Simpler Code:** Removed HTTP server complexity
✅ **Proven Pattern:** Same approach as `toot` (which works with Snac2)
✅ **Better Compatibility:** Works with more server configurations
✅ **No Network Issues:** No localhost routing problems

## Code Changes

### snac_client.py

1. Changed `REDIRECT_URI` constant
2. Removed `OAuthCallbackHandler` class
3. Removed HTTP server imports
4. Updated `LoginScreen` to include code input field
5. Simplified `start_oauth_flow()` - just opens browser
6. Added `submit_auth_code()` - handles pasted code
7. Removed all callback server logic

### Documentation

1. Updated README.md with new login steps
2. Updated OAUTH_IMPLEMENTATION.md
3. Updated TROUBLESHOOTING.md (removed port 8080 issues)
4. Updated debug scripts

## Testing

To test the fix:

```bash
# Run the client
python snac_client.py

# 1. Enter your instance URL
# 2. Click "Login with Browser"
# 3. Authorize in the browser
# 4. Copy the authorization code shown
# 5. Paste it into the terminal
# 6. Click "Submit Code"
```

## Why This Works

The `toot` client (https://github.com/ihabunek/toot) successfully works with Snac2 and uses this exact pattern:

```python
# From toot/api.py
def get_browser_login_url(app: App) -> str:
    """Returns the URL for manual log in via browser"""
    return "{}/oauth/authorize/?{}".format(app.base_url, urlencode({
        "response_type": "code",
        "redirect_uri": "urn:ietf:wg:oauth:2.0:oob",  # <-- Key difference!
        "scope": SCOPES,
        "client_id": app.client_id,
    }))
```

The out-of-band flow is part of the OAuth 2.0 spec and is specifically designed for clients that can't receive HTTP redirects (like CLI apps).

## Backward Compatibility

- Still loads credentials from `~/.config/snac-py/credentials.json`
- Still supports `.env` file with `SNAC_HOST` and `API_TOKEN`
- No breaking changes to existing functionality
- Credentials saved in the same format

## Next Steps

1. Test with various Snac2 instances
2. Gather user feedback
3. Consider adding option to display QR code for mobile auth
4. Add better error messages for common issues

## References

- OAuth 2.0 RFC: https://tools.ietf.org/html/rfc6749#section-4.1
- Out-of-Band flow: Used by many CLI OAuth clients
- toot implementation: https://github.com/ihabunek/toot/blob/main/toot/api.py#L185-L192
