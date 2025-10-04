# snac.py

if you are someone who wishes to use mastodon from terminal, you will be better with [toot.py](https://github.com/fireshadow/toot.py).

this is made with specifically keeping snac2 in mind which is currently incompatible with toot.py.

the project is currently in development and my main goal right now is to make things work individually and then combine it together in tui. i am open to any feedback or suggestions. you may personally reach me out in mail. on fediverse i am at @dharmik@linuxusers.in or you can just make a new issue.

- Features to make work
	- [X] Currently working project in ```snac_client.py```
	- [X] Make posting work
	- [X] Timeline work
	- [X] OAuth login workflow with browser authentication
	- [ ] Notif work
	- [ ] Fix css

## Usage

### First Time Setup
1. Run `python snac_client.py`
2. Enter your Snac2 instance URL (e.g., https://linuxusers.in)
3. Click "Login with Browser" - your default browser will open
4. Authorize the application on your Snac2 instance
5. **Copy the authorization code** shown on the authorization page
6. **Paste the code** into the terminal and click "Submit Code"
7. You're logged in!

Your credentials are securely saved in `~/.config/snac-py/credentials.json` and will be automatically loaded next time.

### Alternative: Environment Variables
You can still use environment variables by creating a `.env` file:
```
SNAC_HOST=https://your-instance.com
API_TOKEN=your_api_token
```

## Installation

```bash
# Clone the repository
git clone https://github.com/dhrm1k/snac.py.git
cd snac.py

# Install dependencies
pip install -r requirements.txt

# Run the client
python snac_client.py
```

## Features

- ✅ OAuth browser-based login (no manual token setup required!)
- ✅ View home timeline
- ✅ Post toots
- ✅ View post details
- ✅ Favorite and bookmark posts
- ✅ Open posts in browser
- ✅ Persistent credential storage
- 🔄 Notifications (in progress)
- 🔄 Reply to posts (in progress)

## Keyboard Shortcuts

- `n` - New toot
- `Escape` - Close current screen
- `Ctrl+C` - Quit application

## Troubleshooting OAuth Login

If you see "server disconnected without sending me response":

### 1. Check Your Snac2 Server
```bash
# Check if Snac2 is running
curl https://your-instance.com/api/v1/apps

# Check Snac2 logs for errors
tail -f /path/to/snac2/data/server.log
```

### 2. Run the Debug Script
```bash
python debug_oauth.py https://your-instance.com
```

This will test:
- Instance reachability
- `/api/v1/apps` endpoint
- `/oauth/authorize` endpoint
- `/oauth/token` endpoint

### 3. Manual Code Entry
The app uses "out-of-band" OAuth (like the `toot` client). After authorizing:
- The browser shows an authorization code
- Copy and paste it into the terminal
- No need for localhost callback server

### 4. View Debug Output
When you run `python snac_client.py`, you'll see detailed `[DEBUG]` messages in the terminal showing:
- Registration requests/responses
- Authorization URLs
- Token exchange details
- Any errors

### 5. Check Your Web Server Config
Make sure your nginx/Apache config includes:
- `/api/v1/` endpoints
- `/oauth` endpoints
- Proper `proxy_pass` to your Snac2 backend

### Common Issues

**"Please enter the authorization code"**
- After authorizing in the browser, copy the code shown
- Paste it into the "Authorization Code" field in the terminal
- Click "Submit Code"

**"HTTP 404" on /api/v1/apps**
- Your Snac2 instance doesn't support Mastodon API
- Check Snac2 version (API support added in recent versions)
- Verify web server proxy configuration

**"HTTP 500" during OAuth**
- Check Snac2 server logs for backend errors
- Verify database permissions
- Check disk space

**Browser opens but shows error**
- Invalid client_id (check registration response)
- Redirect URI mismatch
- OAuth not enabled in Snac2

I am open to any PRs/features you might like to add.
