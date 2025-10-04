import re
import os
import webbrowser
import httpx
import json
from pathlib import Path
from dotenv import load_dotenv
from textual.app import App, ComposeResult
from textual.containers import ScrollableContainer, Horizontal, Vertical
from textual.widgets import Header, Footer, Static, Input, Button, Label
from textual.screen import Screen, ModalScreen
from html import unescape
from typing import ClassVar, Optional

# Load environment variables
load_dotenv()
SNAC_HOST = os.getenv("SNAC_HOST")
API_TOKEN = os.getenv("API_TOKEN")

# Configuration file path
CONFIG_DIR = Path.home() / ".config" / "snac-py"
CONFIG_FILE = CONFIG_DIR / "credentials.json"

# OAuth configuration
REDIRECT_URI = "urn:ietf:wg:oauth:2.0:oob"  # Out-of-band: user copies code manually
SCOPES = "read write follow"

def save_credentials(host: str, token: str, client_id: str = "", client_secret: str = ""):
    """Save credentials to config file."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    credentials = {
        "host": host,
        "token": token,
        "client_id": client_id,
        "client_secret": client_secret
    }
    with open(CONFIG_FILE, "w") as f:
        json.dump(credentials, f, indent=2)

def load_credentials() -> Optional[dict]:
    """Load credentials from config file."""
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return None

async def register_application(host: str) -> tuple[str, str]:
    """Register the application with the Snac2 instance."""
    url = f"{host}/api/v1/apps"
    data = {
        "client_name": "snac.py Terminal Client",
        "redirect_uris": REDIRECT_URI,
        "scopes": SCOPES,
        "website": "https://github.com/dhrm1k/snac.py"
    }
    
    print(f"\n[DEBUG] Registering app at: {url}")
    print(f"[DEBUG] Data: {data}")
    
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        try:
            # Try form-encoded first (Snac2 preference)
            response = await client.post(url, data=data)
            print(f"[DEBUG] Registration response status: {response.status_code}")
            print(f"[DEBUG] Registration response: {response.text[:200]}")
            response.raise_for_status()
            app_data = response.json()
            print(f"[DEBUG] Got client_id: {app_data.get('client_id', 'MISSING')[:20]}...")
            return app_data["client_id"], app_data["client_secret"]
        except Exception as e:
            print(f"[ERROR] Registration failed: {e}")
            raise

async def get_access_token(host: str, client_id: str, client_secret: str, auth_code: str) -> str:
    """Exchange authorization code for access token."""
    url = f"{host}/oauth/token"
    data = {
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": REDIRECT_URI,
        "grant_type": "authorization_code",
        "code": auth_code,
        "scope": SCOPES
    }
    
    print(f"\n[DEBUG] Exchanging token at: {url}")
    print(f"[DEBUG] Auth code: {auth_code[:20]}...")
    
    async with httpx.AsyncClient(timeout=30, follow_redirects=True) as client:
        try:
            # Try form-encoded first (standard OAuth)
            response = await client.post(url, data=data)
            print(f"[DEBUG] Token response status: {response.status_code}")
            print(f"[DEBUG] Token response: {response.text[:200]}")
            response.raise_for_status()
            token_data = response.json()
            print(f"[DEBUG] Got access token: {token_data.get('access_token', 'MISSING')[:20]}...")
            return token_data["access_token"]
        except httpx.HTTPStatusError as e:
            print(f"[ERROR] Token exchange failed: {e}")
            print(f"[ERROR] Response body: {e.response.text}")
            raise
        except Exception as e:
            print(f"[ERROR] Token exchange error: {e}")
            raise

class LoginScreen(Screen):
    """Screen for logging in with OAuth."""
    def compose(self) -> ComposeResult:
        yield Static("Welcome to snac.py Terminal Client", classes="login-title")
        yield Static("Enter your Snac2 instance URL:", classes="login-label")
        self.host_input = Input(placeholder="https://your-instance.com", id="host-input")
        yield self.host_input
        yield Button("Login with Browser", id="login-button", classes="action-button")
        yield Static("", id="login-status", classes="login-status")
        yield Static("Authorization Code:", id="code-label", classes="login-label")
        self.code_input = Input(placeholder="Paste authorization code here", id="code-input")
        yield self.code_input
        yield Button("Submit Code", id="submit-code", classes="action-button")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "login-button":
            await self.start_oauth_flow()
        elif event.button.id == "submit-code":
            await self.submit_auth_code()

    async def start_oauth_flow(self):
        """Start the OAuth authentication flow."""
        host = self.host_input.value.strip().rstrip("/")
        if not host:
            self.query_one("#login-status", Static).update("[red]Please enter a valid instance URL[/red]")
            return
        
        # Ensure https if not specified
        if not host.startswith("http://") and not host.startswith("https://"):
            host = f"https://{host}"
        
        status_widget = self.query_one("#login-status", Static)
        status_widget.update("[yellow]Registering application...[/yellow]")
        
        print(f"\n[INFO] Starting OAuth flow for: {host}")
        
        try:
            # Register application
            client_id, client_secret = await register_application(host)
            print(f"[INFO] App registered successfully")
            
            # Store for later use when submitting code
            self.oauth_host = host
            self.oauth_client_id = client_id
            self.oauth_client_secret = client_secret
            
            # Build authorization URL with proper encoding
            from urllib.parse import urlencode
            params = {
                "client_id": client_id,
                "redirect_uri": REDIRECT_URI,
                "response_type": "code",
                "scope": SCOPES
            }
            auth_url = f"{host}/oauth/authorize?{urlencode(params)}"
            print(f"[INFO] Authorization URL: {auth_url}")
            
            status_widget.update("[green]Opening browser...[/green]")
            status_widget.update(f"[yellow]Browser opened. After authorizing, paste the code below.[/yellow]")
            print(f"[INFO] Opening browser...")
            webbrowser.open(auth_url)
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP {e.response.status_code}: {e.response.text[:100]}"
            status_widget.update(f"[red]Error: {error_msg}[/red]")
            print(f"[ERROR] HTTP error: {e}")
            print(f"[ERROR] Response: {e.response.text}")
        except Exception as e:
            status_widget.update(f"[red]Error: {str(e)}[/red]")
            print(f"[ERROR] OAuth flow failed: {e}")
            import traceback
            traceback.print_exc()
    
    async def submit_auth_code(self):
        """Submit the authorization code to get access token."""
        auth_code = self.code_input.value.strip()
        if not auth_code:
            self.query_one("#login-status", Static).update("[red]Please enter the authorization code[/red]")
            return
        
        if not hasattr(self, 'oauth_host'):
            self.query_one("#login-status", Static).update("[red]Please click 'Login with Browser' first[/red]")
            return
        
        status_widget = self.query_one("#login-status", Static)
        status_widget.update("[yellow]Exchanging code for token...[/yellow]")
        
        try:
            print(f"[INFO] Submitting auth code: {auth_code[:20]}...")
            token = await get_access_token(self.oauth_host, self.oauth_client_id, self.oauth_client_secret, auth_code)
            
            # Save credentials
            save_credentials(self.oauth_host, token, self.oauth_client_id, self.oauth_client_secret)
            print(f"[INFO] Credentials saved to {CONFIG_FILE}")
            
            status_widget.update("[green]Login successful![/green]")
            
            # Update global variables
            global SNAC_HOST, API_TOKEN
            SNAC_HOST = self.oauth_host
            API_TOKEN = token
            
            # Give user time to see success message
            import asyncio
            await asyncio.sleep(1)
            
            # Close login screen and continue to main app
            self.app.pop_screen()
            await self.app.fetch_timeline()
            
        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP {e.response.status_code}: {e.response.text[:100]}"
            status_widget.update(f"[red]Error: {error_msg}[/red]")
            print(f"[ERROR] HTTP error: {e}")
            print(f"[ERROR] Response: {e.response.text}")
        except Exception as e:
            status_widget.update(f"[red]Error: {str(e)}[/red]")
            print(f"[ERROR] Token exchange failed: {e}")
            import traceback
            traceback.print_exc()

class PostScreen(Screen):
    """Screen for composing a new post."""
    def compose(self) -> ComposeResult:
        yield Static("Write your post:", classes="post-label")
        self.input_field = Input(placeholder="Type your post here...", id="post-input")
        yield self.input_field
        yield Button("Submit", id="submit-post", classes="action-button")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "submit-post":
            content = self.input_field.value.strip()
            if content:
                await self.post_status(content)
                self.app.pop_screen()
                await self.app.fetch_timeline()

    async def post_status(self, content: str):
        url = f"{SNAC_HOST}/api/v1/statuses"
        headers = {"Authorization": f"Bearer {API_TOKEN}"}
        data = {"status": content}
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(url, headers=headers, json=data)
                response.raise_for_status()
                self.app.notify("Toot posted successfully!", severity="success")
        except httpx.HTTPError as e:
            self.app.notify(f"Failed to post toot: {e}", severity="error")

    async def on_key(self, event):
        """Handle key presses."""
        if event.key == "escape":
            self.app.pop_screen()

class PostDetailScreen(ModalScreen):
    """Screen for displaying post details."""
    def __init__(self, post):
        super().__init__()
        self.post = post

    def compose(self) -> ComposeResult:
        username = f"[bold green]@[/][bright_green]{self.post['account']['display_name']}[/bright_green]"
        raw_content = self.post['content']
        content = unescape(re.sub(r"<.*?>", "", raw_content)).strip()
        yield Static(f"{username}\n\n[green]{content}[/green]", classes="post-detail")
        yield Button("Open in Browser", id="open-browser", classes="action-button")
        yield Button("Reply", id="reply", classes="action-button")
        yield Button("Favorite", id="favorite", classes="action-button")
        yield Button("Bookmark", id="bookmark", classes="action-button")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "open-browser":
            webbrowser.open(self.post['url'])
        elif event.button.id == "reply":
            await self.app.reply_to_post(self.post)
        elif event.button.id == "favorite":
            await self.app.favorite_post(self.post)
        elif event.button.id == "bookmark":
            await self.app.bookmark_post(self.post)

    async def on_key(self, event):
        """Handle key presses."""
        if event.key == "escape":
            self.app.pop_screen()

class SnacClient(App):
    TITLE = "Welcome to linuxusers.in"
#    CSS_PATH = "snac.tcss"
    BINDINGS = [("n", "new_toot", "New Toot")]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(self.TITLE, id="title")
        self.timeline = ScrollableContainer(id="timeline")
        yield self.timeline
        with Horizontal(id="navbar"):
            yield Button("Post", id="post-button", classes="navbar-item")
            yield Button("Notifications", id="notifications-button", classes="navbar-item")
        yield Footer()

    async def on_mount(self) -> None:
        # Check if we have credentials
        global SNAC_HOST, API_TOKEN
        
        if not SNAC_HOST or not API_TOKEN:
            # Try to load from config file
            credentials = load_credentials()
            if credentials:
                SNAC_HOST = credentials["host"]
                API_TOKEN = credentials["token"]
            else:
                # Show login screen
                await self.push_screen(LoginScreen())
                return
        
        await self.fetch_timeline()

    async def fetch_timeline(self):
        """Fetch the home timeline and display posts."""
        url = f"{SNAC_HOST}/api/v1/timelines/home"
        headers = {"Authorization": f"Bearer {API_TOKEN}"}
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                posts = response.json()
                self.timeline.remove_children()
                for post in posts:
                    username = f"[bold green]@[/][bright_green]{post['account']['display_name']}[/bright_green]"
                    raw_content = post['content']
                    content = unescape(re.sub(r"<.*?>", "", raw_content)).strip()
                    post_widget = Static(f"{username}\n\n[green]{content}[/green]", classes="post")
                    post_widget.post_data = post  # Attach post data to the widget
                    post_widget.on_click = lambda: self.show_post(post_widget.post_data)
                    self.timeline.mount(post_widget)
        except httpx.HTTPError as e:
            self.timeline.mount(Static(f"[red]ERROR: {e}[/red]", classes="error"))

    def show_post(self, post):
        """Display the selected post in a modal screen."""
        self.push_screen(PostDetailScreen(post))

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses in the navbar."""
        if event.button.id == "post-button":
            self.push_screen(PostScreen())
        elif event.button.id == "notifications-button":
            await self.fetch_notifications()

    async def reply_to_post(self, post):
        """Reply to the selected post."""
        reply_input = Input(placeholder="Type your reply...", id="reply-input")
        send_button = Button("Send Reply", id="send-reply", classes="action-button")
        self.push_screen(ModalScreen(reply_input, send_button))

    async def favorite_post(self, post):
        """Favorite the selected post."""
        url = f"{SNAC_HOST}/api/v1/statuses/{post['id']}/favourite"
        headers = {"Authorization": f"Bearer {API_TOKEN}"}
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(url, headers=headers)
                response.raise_for_status()
                self.notify("Post favorited!", severity="success")
        except httpx.HTTPError as e:
            self.notify(f"Failed to favorite post: {e}", severity="error")

    async def bookmark_post(self, post):
        """Bookmark the selected post."""
        url = f"{SNAC_HOST}/api/v1/statuses/{post['id']}/bookmark"
        headers = {"Authorization": f"Bearer {API_TOKEN}"}
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.post(url, headers=headers)
                response.raise_for_status()
                self.notify("Post bookmarked!", severity="success")
        except httpx.HTTPError as e:
            self.notify(f"Failed to bookmark post: {e}", severity="error")

    async def fetch_notifications(self):
        """Fetch and display notifications."""
        url = f"{SNAC_HOST}/api/v1/notifications"
        headers = {"Authorization": f"Bearer {API_TOKEN}"}
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                response = await client.get(url, headers=headers)
                response.raise_for_status()
                notifications = response.json()
                if notifications:
                    self.timeline.mount(Static(f"[yellow]Notifications:[/yellow]\n" + "\n".join([n['type'] for n in notifications]), classes="notification-box"))
                else:
                    self.timeline.mount(Static("[yellow]No new notifications.[/yellow]", classes="notification-box"))
        except httpx.HTTPError as e:
            self.timeline.mount(Static(f"[red]ERROR: {e}[/red]", classes="error"))

    def action_new_toot(self):
        """Action for posting a new toot."""
        self.push_screen(PostScreen())
    
    async def logout(self):
        """Logout and remove saved credentials."""
        if CONFIG_FILE.exists():
            CONFIG_FILE.unlink()
        global SNAC_HOST, API_TOKEN
        SNAC_HOST = None
        API_TOKEN = None
        self.notify("Logged out successfully", severity="success")
        await self.push_screen(LoginScreen())

if __name__ == "__main__":
    SnacClient().run()
