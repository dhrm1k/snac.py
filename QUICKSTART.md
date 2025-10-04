# Quick Start Guide

## First Time Setup (5 minutes)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Run the Client
```bash
python snac_client.py
```

### Step 3: Login
1. You'll see a login screen
2. Enter your Snac2 instance URL (e.g., `https://linuxusers.in`)
3. Click "Login with Browser" or press Enter
4. Your browser will open to your instance
5. Log in and authorize the application
6. Return to the terminal - you're in!

### Step 4: Start Using!
- Browse your timeline
- Press `n` to create a new post
- Click on posts to see details, favorite, bookmark, or open in browser
- Press `Escape` to go back
- Press `Ctrl+C` to quit

## Your Credentials
Your login is saved securely in:
```
~/.config/snac-py/credentials.json
```

Next time you run the app, you'll be logged in automatically!

## Keyboard Shortcuts
- `n` - New toot
- `Escape` - Close current screen/dialog
- `Ctrl+C` - Quit application

## Alternative: Manual Token Setup

If you prefer to use environment variables:

1. Create a `.env` file:
```bash
cp .env.example .env
```

2. Edit `.env` and add your details:
```
SNAC_HOST=https://your-instance.com
API_TOKEN=your_api_token_here
```

3. Run the client:
```bash
python snac_client.py
```

## Troubleshooting

### "Browser didn't open"
- Copy the URL from the terminal and paste it in your browser manually
- Check your `$BROWSER` environment variable

### "Port 8080 already in use"
- Check if another app is using port 8080
- Kill the process: `lsof -ti:8080 | xargs kill`

### "Can't connect to instance"
- Verify your instance URL is correct (with https://)
- Check your internet connection
- Ensure your instance supports the Mastodon API

### "Timeline won't load"
- Check your credentials: `cat ~/.config/snac-py/credentials.json`
- Try logging out and back in
- Delete credentials and re-authenticate:
  ```bash
  rm ~/.config/snac-py/credentials.json
  python snac_client.py
  ```

## Need Help?

- Check the [README.md](README.md) for detailed documentation
- Read [OAUTH_IMPLEMENTATION.md](OAUTH_IMPLEMENTATION.md) for OAuth details
- See [DEVELOPER_GUIDE.md](DEVELOPER_GUIDE.md) for technical information
- Report issues on GitHub: https://github.com/dhrm1k/snac.py/issues
- Contact the developer: @dharmik@linuxusers.in on the Fediverse

## Testing Your Setup

Run the test script to verify OAuth:
```bash
python test_oauth.py
```

This will test:
- App registration with your instance
- Timeline access with saved credentials

Enjoy using snac.py! 🎉
