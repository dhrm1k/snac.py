# OAuth Troubleshooting Guide

## Problem: "server disconnected without sending me response"

This error means the Snac2 backend didn't respond to an OAuth request. Here's how to diagnose and fix it.

---

## Step 1: Verify Snac2 is Running

```bash
# Check if the process is running
ps aux | grep snac

# Check if it's listening on port 8001
netstat -tulpn | grep 8001

# Or use lsof
lsof -i :8001
```

**Expected:** You should see snac2 process running and listening on port 8001.

---

## Step 2: Test the Backend Directly

### Test without proxy (direct to backend):

```bash
# Test if backend responds
curl http://localhost:8001/

# Test app registration endpoint
curl -X POST http://localhost:8001/api/v1/apps \
  -d "client_name=Test" \
  -d "redirect_uris=http://localhost:8080/callback" \
  -d "scopes=read write follow"
```

**Expected:** You should get JSON responses, not connection errors.

---

## Step 3: Test Through the Proxy

### Test with your domain (through nginx/Apache):

```bash
# Test instance is reachable
curl https://your-instance.com/

# Test API endpoint
curl https://your-instance.com/api/v1/apps
```

**Expected:** Should return the same responses as Step 2.

**If it fails:** Your web server proxy configuration is wrong.

---

## Step 4: Check Web Server Logs

### For Nginx:
```bash
tail -f /var/log/nginx/error.log
tail -f /var/log/nginx/access.log
```

### For Apache:
```bash
tail -f /var/log/apache2/error.log
tail -f /var/log/apache2/access.log
```

**Look for:**
- 502 Bad Gateway (backend not responding)
- 504 Gateway Timeout (backend too slow)
- 404 Not Found (proxy path wrong)

---

## Step 5: Check Snac2 Server Logs

```bash
# Snac2 typically logs to its data directory
tail -f ~/snac2-data/server.log

# Or wherever you configured logging
tail -f /var/log/snac2/server.log
```

**Look for:**
- Crash messages
- Database errors
- Permission errors
- OAuth-specific errors

---

## Step 6: Verify Proxy Configuration

Your nginx config should have these locations:

```nginx
# REQUIRED for OAuth
location /api/v1/ {
    proxy_pass http://localhost:8001;
    proxy_set_header Host $http_host;
    proxy_set_header X-Forwarded-For $remote_addr;
}

location /oauth {
    proxy_pass http://localhost:8001;
    proxy_set_header Host $http_host;
    proxy_set_header X-Forwarded-For $remote_addr;
}
```

After changing config:
```bash
# Test nginx config
sudo nginx -t

# Reload nginx
sudo systemctl reload nginx
```

---

## Step 7: Run the Debug Script

```bash
cd /workspaces/snac.py
python debug_oauth.py https://your-instance.com
```

This will test all OAuth endpoints and show exactly what's failing.

---

## Step 8: Test OAuth Flow Manually

### 1. Register an app manually:

```bash
curl -X POST https://your-instance.com/api/v1/apps \
  -d "client_name=Manual Test" \
  -d "redirect_uris=http://localhost:8080/callback" \
  -d "scopes=read write follow"
```

**Save the `client_id` and `client_secret` from the response.**

### 2. Build authorization URL:

```
https://your-instance.com/oauth/authorize?client_id=YOUR_CLIENT_ID&redirect_uri=urn:ietf:wg:oauth:2.0:oob&response_type=code&scope=read+write+follow
```

### 3. Open in browser:
- You should see a login/authorization page
- After authorizing, you'll see a page with an authorization code
- Copy the entire code displayed on the page

### 4. Exchange code for token:

```bash
curl -X POST https://your-instance.com/oauth/token \
  -d "client_id=YOUR_CLIENT_ID" \
  -d "client_secret=YOUR_CLIENT_SECRET" \
  -d "grant_type=authorization_code" \
  -d "code=YOUR_AUTH_CODE" \
  -d "redirect_uri=urn:ietf:wg:oauth:2.0:oob"
```

**Expected:** JSON response with `access_token`.

**If any step fails, that's where the problem is!**

---

## Common Problems and Solutions

### Problem: HTTP 404 on /api/v1/apps

**Cause:** Mastodon API not enabled or Snac2 version too old.

**Solution:**
1. Check Snac2 version: `snac2 --version`
2. Upgrade to latest: API support is relatively new
3. Check if Mastodon API is enabled in config

### Problem: HTTP 502 Bad Gateway

**Cause:** Snac2 backend not running or not reachable.

**Solution:**
1. Check if snac2 is running: `ps aux | grep snac`
2. Check if it's listening: `netstat -tulpn | grep 8001`
3. Restart snac2
4. Check firewall rules

### Problem: HTTP 500 Internal Server Error

**Cause:** Snac2 backend crashed or has an error.

**Solution:**
1. Check Snac2 logs for error messages
2. Check database connectivity
3. Check disk space: `df -h`
4. Check file permissions in Snac2 data directory

### Problem: "Please enter the authorization code"

**Cause:** The out-of-band OAuth flow requires manual code entry.

**Solution:**
1. After authorizing in the browser, look for the authorization code displayed
2. Copy the entire code (usually a long string of characters)
3. Paste it into the "Authorization Code" field in the terminal
4. Click "Submit Code" or press Enter

### Problem: Browser Opens but Shows "Invalid Client"

**Cause:** App registration succeeded but client_id is wrong in authorize URL.

**Solution:**
1. Check the [DEBUG] output for the client_id
2. Verify it's being passed correctly to /oauth/authorize
3. Try manual registration (Step 8 above)

### Problem: Callback Never Happens

**Cause:** User didn't authorize, or redirect failed.

**Solution:**
1. Make sure you click "Authorize" in the browser
2. Check if redirect goes to localhost:8080
3. Check browser console for errors
4. Try manually copying the callback URL

---

## Debug Mode

The updated `snac_client.py` includes detailed debug output. Run it and watch the terminal:

```bash
python snac_client.py
```

You'll see messages like:
```
[DEBUG] Registering app at: https://...
[DEBUG] Registration response status: 200
[DEBUG] Got client_id: abc123...
[INFO] Starting callback server on localhost:8080
[INFO] Authorization URL: https://...
[INFO] Waiting for callback...
[DEBUG] Auth code: xyz789...
[DEBUG] Exchanging token at: https://...
[DEBUG] Token response status: 200
[DEBUG] Got access token: token123...
```

**Find where it fails and that's your problem!**

---

## Still Not Working?

1. **Check Snac2 documentation:** OAuth support might have specific requirements
2. **Test with another Mastodon client:** Like Tusky or toot.py to verify OAuth works
3. **Check Snac2 GitHub issues:** Someone might have reported the same problem
4. **Enable verbose logging in Snac2:** If supported
5. **Try manual token setup:** Create a token manually and use .env file instead

---

## Manual Token Setup (Fallback)

If OAuth doesn't work, you can still use environment variables:

1. Log into your Snac2 instance web interface
2. Go to Settings → Development → Applications
3. Create a new application manually
4. Copy the access token
5. Create `.env` file:
   ```
   SNAC_HOST=https://your-instance.com
   API_TOKEN=your_token_here
   ```
6. Run: `python snac_client.py`

---

## Getting Help

If you're still stuck:

1. Run `debug_oauth.py` and save the output
2. Check Snac2 logs and save relevant errors
3. Note your Snac2 version
4. Open an issue on GitHub with all this info
5. Contact @dharmik@linuxusers.in on the Fediverse

---

## Success Checklist

✅ Snac2 is running on port 8001
✅ Web server proxy is configured correctly
✅ `/api/v1/apps` endpoint returns 200
✅ `/oauth/authorize` endpoint exists
✅ `/oauth/token` endpoint exists
✅ Port 8080 is available
✅ No errors in web server logs
✅ Out-of-band OAuth flow is supported (shows auth code in browser)
✅ Manual OAuth flow works (Step 8)

If all these pass, `snac_client.py` OAuth login should work!
