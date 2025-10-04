# OAuth Login Implementation Summary

## What Was Implemented

### 1. OAuth Flow Components

#### a. Application Registration
- Automatically registers the app with the Snac2 instance
- Endpoint: `POST /api/v1/apps`
- Returns client_id and client_secret

#### b. Authorization Flow
- Opens browser to instance's OAuth authorization page
- User logs in and authorizes the application
- Redirects back to local callback server

#### c. Out-of-Band Authorization
- Uses `urn:ietf:wg:oauth:2.0:oob` as redirect URI
- User manually copies the authorization code from browser
- No need for local callback server (simpler, more reliable)

#### d. Token Exchange
- Exchanges authorization code for access token
- Endpoint: `POST /oauth/token`
- Stores the access token securely

### 2. Credential Management

#### Storage
- Location: `~/.config/snac-py/credentials.json`
- Contains: host, token, client_id, client_secret
- Automatically created on first login

#### Loading
- Checks for saved credentials on startup
- Falls back to environment variables if no saved credentials
- Shows login screen if neither is available

### 3. New Screens

#### LoginScreen
- Input field for instance URL
- "Login with Browser" button
- Status messages during OAuth flow
- Error handling and user feedback

### 4. Code Structure

```
snac_client.py
├── OAuth Components
│   ├── OAuthCallbackHandler (HTTP handler)
│   ├── save_credentials()
│   ├── load_credentials()
│   ├── register_application()
│   └── get_access_token()
├── Screens
│   ├── LoginScreen (new!)
│   ├── PostScreen
│   └── PostDetailScreen
└── SnacClient (main app)
    ├── on_mount() - checks credentials
    └── logout() - clears credentials
```

### 5. Updated Documentation

#### README.md
- Usage instructions
- First-time setup guide
- Installation steps
- Feature list
- Keyboard shortcuts

#### approach.txt
- OAuth workflow documentation
- API endpoints for authentication
- Credential storage information

#### requirements.txt
- All necessary dependencies listed

## How It Works

1. **First Launch**
   ```
   User runs snac_client.py
   → No credentials found
   → LoginScreen appears
   → User enters instance URL
   → Clicks "Login with Browser"
   ```

2. **OAuth Flow (Out-of-Band)**
   ```
   App registers with instance
   → Browser opens to authorize
   → User logs in and authorizes
   → Browser shows authorization code
   → User copies code from browser
   → User pastes code into terminal
   → App exchanges code for token
   → Credentials saved to config file
   ```

3. **Subsequent Launches**
   ```
   User runs snac_client.py
   → Credentials loaded from config
   → Directly to timeline
   ```

## Security Features

- Credentials stored locally (not in repository)
- OAuth flow (no password handling)
- Bearer token authentication
- Secure HTTPS connections to instance

## Backward Compatibility

- Still supports .env file with SNAC_HOST and API_TOKEN
- Falls back to environment variables if config file missing
- No breaking changes to existing functionality

## Testing Checklist

- [ ] First-time login with valid instance
- [ ] Browser opens correctly
- [ ] Authorization callback works
- [ ] Token exchange succeeds
- [ ] Credentials saved properly
- [ ] Second launch loads credentials
- [ ] Timeline loads after login
- [ ] Posting works after OAuth login
- [ ] Error handling for invalid instance
- [ ] Error handling for authorization denial
- [ ] Logout functionality
