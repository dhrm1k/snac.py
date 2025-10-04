# Developer Guide: OAuth Implementation

## Architecture Overview

The OAuth implementation follows the standard OAuth 2.0 Authorization Code flow, adapted for a terminal application.

## Key Components

### 1. OAuthCallbackHandler
**Location:** Lines 30-59 in `snac_client.py`

A simple HTTP request handler that:
- Listens on localhost:8080
- Captures the authorization code from the OAuth redirect
- Stores it in a class variable for retrieval
- Shows a success/failure page to the user

```python
class OAuthCallbackHandler(BaseHTTPRequestHandler):
    auth_code = None  # Shared class variable
```

### 2. Credential Management Functions

#### save_credentials()
Saves authentication data to a JSON file in the user's config directory.

```python
save_credentials(host, token, client_id, client_secret)
# Creates: ~/.config/snac-py/credentials.json
```

#### load_credentials()
Loads saved credentials on app startup.

```python
credentials = load_credentials()
# Returns: {"host": "...", "token": "...", ...} or None
```

### 3. OAuth Flow Functions

#### register_application()
Registers the app with the Snac2 instance to get OAuth credentials.

**Endpoint:** `POST /api/v1/apps`
**Returns:** `(client_id, client_secret)`

#### get_access_token()
Exchanges the authorization code for an access token.

**Endpoint:** `POST /oauth/token`
**Returns:** `access_token`

### 4. LoginScreen
**Location:** Lines ~85-160 in `snac_client.py`

A Textual Screen that handles the entire login flow:

```
User enters URL
    ↓
start_oauth_flow()
    ↓
register_application()
    ↓
Start local HTTP server
    ↓
Open browser with auth URL
    ↓
_wait_for_auth_code() (polls for callback)
    ↓
get_access_token()
    ↓
save_credentials()
    ↓
Update global variables
    ↓
Close login screen
```

## Flow Diagram

```
┌─────────────────┐
│   App Starts    │
└────────┬────────┘
         │
         ▼
    ┌────────────┐
    │Load creds? │──No──┐
    └─────┬──────┘      │
      Yes │             │
          │             ▼
          │    ┌─────────────────┐
          │    │  LoginScreen    │
          │    └────────┬────────┘
          │             │
          │             ▼
          │    ┌─────────────────┐
          │    │Register OAuth   │
          │    │  Application    │
          │    └────────┬────────┘
          │             │
          │             ▼
          │    ┌─────────────────┐
          │    │Start HTTP Server│
          │    │  on port 8080   │
          │    └────────┬────────┘
          │             │
          │             ▼
          │    ┌─────────────────┐
          │    │ Open Browser    │
          │    │  for Auth       │
          │    └────────┬────────┘
          │             │
          │             ▼
          │    ┌─────────────────┐
          │    │User Authorizes  │
          │    │  in Browser     │
          │    └────────┬────────┘
          │             │
          │             ▼
          │    ┌─────────────────┐
          │    │Capture Auth Code│
          │    └────────┬────────┘
          │             │
          │             ▼
          │    ┌─────────────────┐
          │    │Exchange for Token│
          │    └────────┬────────┘
          │             │
          │             ▼
          │    ┌─────────────────┐
          │    │Save Credentials │
          │    └────────┬────────┘
          │             │
          └─────────────┴────────┐
                                 │
                                 ▼
                        ┌─────────────────┐
                        │  Load Timeline  │
                        └─────────────────┘
```

## Important Variables

### Global Variables
```python
SNAC_HOST = os.getenv("SNAC_HOST")  # Can be updated by OAuth
API_TOKEN = os.getenv("API_TOKEN")  # Can be updated by OAuth
```

### Configuration
```python
CONFIG_DIR = Path.home() / ".config" / "snac-py"
CONFIG_FILE = CONFIG_DIR / "credentials.json"
REDIRECT_URI = "http://localhost:8080/callback"
SCOPES = "read write follow"
```

## Error Handling

The implementation includes error handling for:
- Invalid instance URLs
- Network failures during registration
- Authorization timeout (300 seconds)
- Token exchange failures
- HTTP server issues

## Testing

### Manual Testing
1. Delete `~/.config/snac-py/credentials.json`
2. Run `python snac_client.py`
3. Enter instance URL
4. Follow browser login
5. Verify timeline loads

### Automated Testing
Run `python test_oauth.py` to test:
- App registration
- Timeline access with saved credentials

## Security Considerations

1. **Credentials Storage**: Stored in user's home directory, not in repository
2. **OAuth Flow**: Standard OAuth 2.0, no password handling
3. **HTTPS**: All API calls use HTTPS
4. **Token Scope**: Limited to "read write follow"
5. **Local Server**: Only runs during login, single request

## Extending the Implementation

### Adding New OAuth Scopes
Update the `SCOPES` constant:
```python
SCOPES = "read write follow push"
```

### Custom Redirect Port
Change the `REDIRECT_URI`:
```python
REDIRECT_URI = "http://localhost:8888/callback"
# Also update HTTPServer port in LoginScreen
```

### Token Refresh (Future)
Snac2 may support refresh tokens. To implement:
1. Store refresh_token in credentials.json
2. Add `refresh_access_token()` function
3. Call before API requests if token expired

## Common Issues

### Port 8080 Already in Use
- Check for other services on port 8080
- Consider dynamic port allocation
- Kill existing process: `lsof -ti:8080 | xargs kill`

### Browser Doesn't Open
- Check `webbrowser` module compatibility
- Manually copy URL from terminal
- Verify $BROWSER environment variable

### Authorization Timeout
- Default timeout: 300 seconds (5 minutes)
- User must authorize within this time
- Increase timeout in `_wait_for_auth_code()` if needed

## Future Improvements

- [ ] Dynamic port allocation if 8080 is busy
- [ ] Support for refresh tokens
- [ ] Better error messages in browser callback page
- [ ] Option to manually paste authorization code
- [ ] Multi-account support
