import requests
import time
import json
import os
import uuid
import secrets
import threading
import random
import re
import html
import math
import zipfile
import io
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from collections import Counter 
from concurrent.futures import ThreadPoolExecutor
from bs4 import BeautifulSoup
from datetime import datetime 
from urllib.parse import urljoin, urlparse, parse_qs

# ==========================================
# Configuration (Token & Owner ID)
# ==========================================
TOKEN = "9107434537:AAHH13WRHOut7CrdpT6gkx9xJG9PoS4QiYM"  # Set a freshly rotated token from @BotFather
BASE_URL = f"https://api.telegram.org/bot{TOKEN}"
FILE_URL = f"https://api.telegram.org/file/bot{TOKEN}/"

OWNER_ID = 6995426618
BOT_USERNAME = ""
DB_FILE = "bot_data.json"

# SecurePay BD configuration (https://pay.securepaybd.xyz).
# The API key and the public base URL are NOT set in this file.
# Admin sets them inside the bot: Admin Panel -> Deposit Management -> Api Connection.
SECUREPAY_API_KEY = ""            # leave empty (fallback only)
SECUREPAY_API_BASE = "https://pay.securepaybd.xyz"
SECUREPAY_TIMEOUT = 30
SECUREPAY_PUBLIC_BASE_URL = ""    # leave empty (fallback only)

# ==========================================
# Premium Emoji Database
# ==========================================
PEM = {
    "ok": '<tg-emoji emoji-id="5352694861990501856">✅</tg-emoji>',
    "no": '<tg-emoji emoji-id="5420130255174145507">❌</tg-emoji>',
    "warn": '<tg-emoji emoji-id="5336944168944047463">⚠️</tg-emoji>',
    "admin": '<tg-emoji emoji-id="5353032893096567467">📊</tg-emoji>',
    "user": '<tg-emoji emoji-id="5352861489541714456">👤</tg-emoji>',
    "file": '<tg-emoji emoji-id="5352721946054268944">📁</tg-emoji>',
    "rocket": '<tg-emoji emoji-id="5352597830089347330">🚀</tg-emoji>',
    "graph": '<tg-emoji emoji-id="5352877703043258544">📊</tg-emoji>',
    "money": '<tg-emoji emoji-id="5348469219761626211">💸</tg-emoji>',
    "gift": '<tg-emoji emoji-id="5420396762189831222">🎁</tg-emoji>',
    "msg": '<tg-emoji emoji-id="5337302974806922068">💬</tg-emoji>',
    "gear": '<tg-emoji emoji-id="5420155432272438703">⚙️</tg-emoji>',
    "link": '<tg-emoji emoji-id="5420517437885943844">🔗</tg-emoji>',
    "trash": '<tg-emoji emoji-id="5422557736330106570">🗑</tg-emoji>',
    "upload": '<tg-emoji emoji-id="5353001161878182134">📤</tg-emoji>',
    "world": '<tg-emoji emoji-id="5336972142066047577">🌐</tg-emoji>',
    "lock": '<tg-emoji emoji-id="5353022963132174959">🔐</tg-emoji>',
    "phone": '<tg-emoji emoji-id="5337132498965010628">📱</tg-emoji>',
    "num": '<tg-emoji emoji-id="5352862640592949843">🔢</tg-emoji>',
    "pin": '<tg-emoji emoji-id="5352922460897452503">📍</tg-emoji>',
    "star": '<tg-emoji emoji-id="5352552689983067014">✨</tg-emoji>',
    "hi": '<tg-emoji emoji-id="5353027129250453493">👋</tg-emoji>'
}

GLOBAL_BODY_EMOJIS = {
    "➖": "5870818207383686839", "🚫": "5334807341109908955", "😒": "5334763399299506604",
    "🖥": "5334880948259427772", "🌐": "5334590977837403844", "🌟": "5337102391244263212",
    "🕓": "5336983442125001376", "⌛": "5337172996211648018", "💬": "5337302974806922068",
    "🔐": "5337255927735163754", "🍏": "5337132498965010628", "❔": "5336850036145823599",
    "⚠️": "5336944168944047463", "🔥": "5337267511261960341", "💸": "5348469219761626211",
    "🥚": "5348390922507817684", "👨‍⚖": "5334763399299506604", "🐁": "5348494358205207761",
    "🧻": "5348486915026884464", "⚗": "5346311574221000149", "🛴": "5348075478634766440",
    "📊": "5353032893096567467", "🔢": "5352862640592949843", "👤": "5352861489541714456",
    "📁": "5352721946054268944", "🚀": "5352597830089347330", "💎": "5352838545826420397",
    "📍": "5352922460897452503", "👋": "5353027129250453493", "✅": "5352694861990501856",
    "1️⃣": "5352651766288652742", "2️⃣": "5355186458418257716", "3️⃣": "5352867219028091093",
    "4️⃣": "5352566657216714037", "5️⃣": "5353086880835474989", "6️⃣": "5354859211975071385",
    "7️⃣": "5352859127309707652", "8️⃣": "5352957533600389988", "9️⃣": "5353060913463204207",
    "🔤": "5352727417842606016", "📣": "5352980533150259581", "📤": "5353001161878182134",
    "✨": "5352552689983067014", "🔹": "5352638632278660622", "🎙": "5355102594886833928",
    "💴": "5352985330628730418", "📅": "5352585194295564660", "📴": "5352974971167611327",
    "✏️": "5395444784611480792", "📱": "5337132498965010628", "🔗": "5420517437885943844",
    "❌": "5420130255174145507", "⚙️": "5420155432272438703", "🫂": "5420145051336485498",
    "➕": "5420323438508155202", "🗑": "5422557736330106570", "🎁": "5420396762189831222",
    "➤": "5420618897898381296", "🏢": "5420156334215565595", "💳": "5190899075968441286",
    "📝": "5192739271886282680", "🛡": "5190447043545438788", "🤝": "5192805934073685937",
    "💰": "5190576863226933563", "👀": "5190645917711114179", "🕹": "5193100774988617665",
    "🟢": "5192812028632274956", "🧪": "5190781475468915802", "🎨": "5190751148704833975",
    "📂": "5257969839313526622", "🌍": "5780471598922337683", "📌": "5318986077455795572",
    "📢": "5789428375261023681", "🆔": "5352862640592949843", "📈": "5352877703043258544",
    "🔔": "5352980533150259581", "🏦": "5348469219761626211", "🧾": "5192739271886282680",
    "👨‍⚖️": "5334763399299506604", "🔍": "5463352748751753567",
    "🔑": "5197288647275071607",
    "🛒": "5257969839313526622", "📦": "5352838545826420397", "🏷": "5352638632278660622",
    "🔌": "5352862640592949843", "📋": "5192739271886282680", "⏳": "5337172996211648018",
    "📧": "5337302974806922068"
}

DEFAULT_CUSTOM_MESSAGES = {
    "start": {"text": "💎 Welcome to Social Service\n\n━━━━━━━━━━━━━━━━━━━━\n✅ Choose an option below\nto continue using the bot.", "buttons": []},
    "get_number": {"text": f"{PEM['pin']} Select a service:", "buttons": []},
    "new_number": {"text": "{flag} NEW NUMBER", "buttons": []},
    "select_country": {"text": f"📌 Choice a country:", "buttons": []}, 
    "search_number": {"text": "╔═══════════╗\n     🔍 <b>SEARCH NUMBER</b>\n╚═══════════╝\n✅ Enter 3 to 9 digits  \nto search for a number.\n━━━━━━━━━━━━━\n📝 Example:\n➥ 880\n➥ 9227373\n━━━━━━━━━━━━━\n🔍 Fast Number Lookup System", "buttons": []},
    "traffic": {"text": f"{PEM['graph']} <b>Traffic Overview</b>\n\n{PEM['ok']} Available Numbers: {{avail}}\n{PEM['rocket']} Assigned Numbers: {{assigned}}", "buttons": []},
    "refer": {"text": f"➖➖➖➖➖➖➖\n« {PEM['gift']} REFER & EARN »\n➖➖➖➖➖➖➖\n{PEM['link']} YOUR LINK:\n<code>{{ref_link}}</code>\n➖➖➖➖➖➖➖\n{PEM['user']} TOTAL REFERS: <b>{{total_ref}}</b>\n➖➖➖➖➖➖➖\n{PEM['money']} PER REFER: <b>{{ref_reward}} TK</b>\n➖➖➖➖➖➖➖", "buttons": []},
    "support": {"text": f"{PEM['msg']} Contact us for any help:", "buttons": []}
}

# ==========================================
# Local Persistent Database (No Firebase Required)
# ==========================================
# This replaces the old Firebase/local database dependency with a small
# JSON-backed local database. It works on Railway and other hosts
# without Firebase credentials or the firebase-admin package.

LOCAL_DB_FILE = "local_db.json"

class Increment:
    def __init__(self, amount):
        self.amount = amount

SERVER_TIMESTAMP = object()

class LocalDocumentSnapshot:
    def __init__(self, doc_id, data):
        self.id = str(doc_id)
        self._data = dict(data) if isinstance(data, dict) else {}
        self.exists = bool(data is not None)

    def to_dict(self):
        return dict(self._data)

class LocalDocumentReference:
    def __init__(self, store, collection_name, doc_id):
        self.store = store
        self.collection_name = str(collection_name)
        self.doc_id = str(doc_id)

    def get(self):
        with self.store.lock:
            data = self.store.data.setdefault("collections", {}).setdefault(
                self.collection_name, {}
            ).get(self.doc_id)
            return LocalDocumentSnapshot(self.doc_id, data)

    def set(self, values, merge=False):
        with self.store.lock:
            collection = self.store.data.setdefault("collections", {}).setdefault(
                self.collection_name, {}
            )
            old = dict(collection.get(self.doc_id, {})) if merge else {}
            collection[self.doc_id] = self.store._resolve_values(old, values)
            self.store._save_unlocked()
        return self

    def update(self, values):
        with self.store.lock:
            collection = self.store.data.setdefault("collections", {}).setdefault(
                self.collection_name, {}
            )
            if self.doc_id not in collection:
                raise KeyError(self.doc_id)
            old = dict(collection[self.doc_id])
            collection[self.doc_id] = self.store._resolve_values(old, values)
            self.store._save_unlocked()
        return self

class LocalQuery:
    def __init__(self, store, collection_name, selected_fields=None,
                 order_field=None, descending=False, limit_count=None):
        self.store = store
        self.collection_name = str(collection_name)
        self.selected_fields = selected_fields
        self.order_field = order_field
        self.descending = descending
        self.limit_count = limit_count

    def select(self, fields):
        return LocalQuery(
            self.store, self.collection_name, fields,
            self.order_field, self.descending, self.limit_count
        )

    def order_by(self, field, direction="ASCENDING"):
        return LocalQuery(
            self.store, self.collection_name, self.selected_fields,
            field, str(direction).upper() == "DESCENDING", self.limit_count
        )

    def limit(self, count):
        return LocalQuery(
            self.store, self.collection_name, self.selected_fields,
            self.order_field, self.descending, int(count)
        )

    def stream(self):
        with self.store.lock:
            collection = dict(
                self.store.data.setdefault("collections", {}).setdefault(
                    self.collection_name, {}
                )
            )

        items = list(collection.items())
        if self.order_field:
            def sort_key(item):
                value = item[1].get(self.order_field)
                if value is None:
                    return (0, "")
                return (1, value)
            try:
                items.sort(key=sort_key, reverse=self.descending)
            except TypeError:
                items.sort(key=lambda item: str(item[1].get(self.order_field, "")),
                           reverse=self.descending)

        if self.limit_count is not None:
            items = items[:self.limit_count]

        for doc_id, data in items:
            if self.selected_fields:
                selected = {k: data[k] for k in self.selected_fields if k in data}
            else:
                selected = data
            yield LocalDocumentSnapshot(doc_id, selected)

class LocalCollection:
    def __init__(self, store, collection_name):
        self.store = store
        self.collection_name = str(collection_name)

    def document(self, doc_id):
        return LocalDocumentReference(self.store, self.collection_name, doc_id)

    def select(self, fields):
        return LocalQuery(self.store, self.collection_name, selected_fields=fields)

    def order_by(self, field, direction="ASCENDING"):
        return LocalQuery(
            self.store, self.collection_name,
            order_field=field,
            descending=str(direction).upper() == "DESCENDING"
        )

class LocalStore:
    def __init__(self, filename=LOCAL_DB_FILE):
        self.filename = filename
        self.lock = threading.RLock()
        self.data = {"collections": {}}
        self._load()

    def _load(self):
        try:
            if os.path.exists(self.filename):
                with open(self.filename, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                if isinstance(loaded, dict):
                    self.data = loaded
            self.data.setdefault("collections", {})
        except Exception as e:
            print(f"⚠️ Local DB load warning: {e}")
            self.data = {"collections": {}}

    def _resolve_values(self, old, values):
        result = dict(old)
        for key, value in values.items():
            if isinstance(value, Increment):
                try:
                    current = float(result.get(key, 0) or 0)
                    new_value = current + float(value.amount)
                    if new_value.is_integer():
                        new_value = int(new_value)
                    result[key] = new_value
                except (TypeError, ValueError):
                    result[key] = value.amount
            elif value is SERVER_TIMESTAMP:
                result[key] = time.time()
            else:
                result[key] = value
        return result

    def _save_unlocked(self):
        tmp = self.filename + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.filename)

    def collection(self, collection_name):
        return LocalCollection(self, collection_name)

db = LocalStore()
print("✅ Local JSON database enabled (Firebase removed).")

bot_settings = {
    "admins": [OWNER_ID],
    "special_users": [],
    "fw_groups": [], 
    "otp_link": "https://t.me/your_otp_group",
    "otp_reward": 0.1,
    "refer_reward": 0.2,
    "refer_managers": {},
    "cooldown": 10,
    "num_req": 1,
    "num_share": 1, 
    "support_link": "https://t.me/your_support",
    "support_button_name": "Support",
    "guarante_shop_api_key": "",
    "guarante_shop_markup_percent": 0.0,
    "w_group": "",
    "traffic_window_minutes": 30,
    "paid_expiry_minutes": 720,
    "cancel_cooldown_minutes": 5,
    "console_traffic_mode": "on",
    "console_traffic": True, 
    "console_otp": False, 
    
    "fj_on": False,
    "fj_channels": [], 
    "country_prefix_map": {},
    "premium_flags": {
        "1": {"char": "🇺🇸", "iso": "US", "name": "United States", "id": "5913463998522592692"},
        "880": {"char": "🇧🇩", "iso": "BD", "name": "Bangladesh", "id": "5911365056594973179"},
        "91": {"char": "🇮🇳", "iso": "IN", "name": "India", "id": "5913754823643107921"},
        "92": {"char": "🇵🇰", "iso": "PK", "name": "Pakistan", "id": "5913705895375672082"},
        "44": {"char": "🇬🇧", "iso": "GB", "name": "United Kingdom", "id": "5913443365499703513"}
    },
    "premium_apps": {
        "FACEBOOK": {"char": "🚫", "id": "5334807341109908955", "name": "Facebook"},
        "WHATSAPP": {"char": "🚫", "id": "5334759662677957452", "name": "WhatsApp"}
    },
    "custom_messages": DEFAULT_CUSTOM_MESSAGES.copy(),
    "reply_keyboard_emojis": {
        "Get Number": "5337132498965010628",
        "Refer & Earn": "5420396762189831222",
        "My Profile": "5352861489541714456",
        "Deposit": "5190899075968441286",
        "Get API": "5197288647275071607",
        "Support": "5420145051336485498",
        "Admin Panel": "5420155432272438703"
    }
}

FS_KEYS = [
    "admins", "special_users", "fw_groups", "otp_link",
    "otp_reward", "refer_reward", "cooldown", 
    "num_req", "num_share", "support_link", "support_button_name",
    "fj_on", "fj_channels", "console_otp"
]

number_batches = {}
bulk_sales = {}  # completed store-style bulk purchases; no OTP polling
bulk_contexts = {}
used_numbers_list = []
rejected_numbers_list = []
purchase_lock = threading.RLock()   # protects stock / balance / paid sessions
callback_guard_lock = threading.RLock()
callback_seen_ids = set()
callback_action_times = {}
callback_answered_ids = set()
# Serialize updates per Telegram chat and ignore duplicate Telegram update IDs.
update_dispatch_lock = threading.RLock()
processed_update_ids = set()
chat_dispatch_locks = {}
# Prevent repeated Deposit menu taps from creating multiple prompts.
deposit_open_lock = threading.RLock()
deposit_open_times = {}
paid_sessions = {}                  # number -> paid number session (persisted)
paid_user_current = {}              # user_id -> currently active paid number
total_uploaded_stats = 0
total_assigned_stats = 0
processed_otps = set() 
recent_traffic = []
user_banned_cache = {}

# Active HTTP sessions for Auto Captcha Panels

# 🌟 sAjaxSource (AJAX/DataTable) এবং Fallback HTML Parser Helper Function

# Track active number sessions to expire them automatically
user_active_sessions = {}

assigned_number_rates = {}

def is_special_user(user_id):
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        uid = user_id
    return uid in set(bot_settings.get("special_users", [])) or str(uid) in {str(x) for x in bot_settings.get("special_users", [])}

def get_otp_reward_for_user(number, user_id):
    """Return the reward configured for this uploaded number and user type."""
    info = assigned_number_rates.get(number)
    if info is None:
        # Backward compatibility with old stock files and API numbers.
        return float(bot_settings.get("otp_reward", 0.0))
    if isinstance(info, dict):
        key = "special" if is_special_user(user_id) else "normal"
        try:
            return float(info.get(key, info.get("normal", bot_settings.get("otp_reward", 0.0))))
        except (TypeError, ValueError):
            return 0.0
    try:
        return float(info)
    except (TypeError, ValueError):
        return 0.0

def special_user_management_text():
    users = bot_settings.get("special_users", [])
    lines = "\n".join(f"• <code>{html.escape(str(uid))}</code>" for uid in users) if users else "<i>No special users set.</i>"
    return render_body_text(
        f"<b>SPECIAL USER MANAGEMENT</b>\n\n"
        f"<b>Special User IDs:</b>\n{lines}\n\n"
        f"Special users will receive the Special User OTP earning rate configured during number upload."
    )

def load_db():
    global bot_settings, number_batches, bulk_sales, used_numbers_list, rejected_numbers_list, total_uploaded_stats, total_assigned_stats, recent_traffic, processed_otps, assigned_number_rates, paid_sessions
    
    loaded_from_local = False
    
    # ১. প্রথমে Local DB লোড করবে (এটি সবচেয়ে আপডেট থাকে, তাই Key হারাবে না)
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r", encoding='utf-8') as f:
                data = json.load(f)
                saved_settings = data.get("bot_settings", {})
                for key, val in saved_settings.items():
                    if key == "custom_messages":
                        for m_key, m_val in val.items():
                            bot_settings["custom_messages"][m_key] = m_val
                    else:
                        bot_settings[key] = val
                        
                for m_key, m_val in DEFAULT_CUSTOM_MESSAGES.items():
                    if m_key not in bot_settings["custom_messages"]:
                        bot_settings["custom_messages"][m_key] = m_val
                        
                number_batches = data.get("number_batches", {})
                bulk_sales = data.get("bulk_sales", {})
                used_numbers_list = data.get("used_numbers_list", [])
                rejected_numbers_list = data.get("rejected_numbers_list", [])
                total_uploaded_stats = data.get("total_uploaded_stats", 0)
                total_assigned_stats = data.get("total_assigned_stats", 0)
                recent_traffic = data.get("recent_traffic", [])
                processed_otps = set(data.get("processed_otps", []))
                assigned_number_rates = data.get("assigned_number_rates", {})
                paid_sessions = data.get("paid_sessions", {})
                loaded_from_local = True
            print("✅ Local Stock/UI DB Loaded Successfully!")
        except Exception as e:
            print(f"❌ Error loading local DB: {e}")

    # All persistent configuration is stored locally; no external database is required.

def save_local_db():
    with purchase_lock:
        _save_local_db_inner()

def _save_local_db_inner():
    local_data = {
        "bot_settings": bot_settings,
        "number_batches": number_batches,
        "bulk_sales": bulk_sales,
        "used_numbers_list": used_numbers_list,
        "rejected_numbers_list": rejected_numbers_list,
        "total_uploaded_stats": total_uploaded_stats,
        "total_assigned_stats": total_assigned_stats,
        "recent_traffic": recent_traffic,
        "processed_otps": list(processed_otps),
        "assigned_number_rates": assigned_number_rates,
        "paid_sessions": paid_sessions,
    }
    try:
        with open(DB_FILE, "w", encoding='utf-8') as f:
            json.dump(local_data, f, indent=4)
    except Exception as e:
        pass

def save_db():
    # bot_data.json stores stock/settings state; user data is
    # persisted by LocalStore in local_db.json.
    save_local_db()


load_db()
# Migrate the previous 20-minute default to the requested 12-hour no-OTP refund window.
if int(bot_settings.get("paid_expiry_minutes", 720) or 720) == 20:
    bot_settings["paid_expiry_minutes"] = 720
bot_settings.setdefault("cancel_cooldown_minutes", 5)

# /start welcome text (set once; admins can still edit it afterwards from Menu Design).
try:
    if not bot_settings.get("start_text_v2"):
        bot_settings["custom_messages"].setdefault("start", {"buttons": []})["text"] = DEFAULT_CUSTOM_MESSAGES["start"]["text"]
        bot_settings["start_text_v2"] = True
except Exception:
    pass
# Country-selection text: "Choice a country" (migrates older saved text).
try:
    _sc = bot_settings.get("custom_messages", {}).get("select_country")
    if isinstance(_sc, dict) and "Select a country for" in str(_sc.get("text", "")):
        _sc["text"] = "📌 Choice a country:"
except Exception:
    pass
# Remove legacy deposit configuration left by older database versions.
for _obsolete_key in ("deposit_on", "min_deposit", "deposit_methods"):
    bot_settings.pop(_obsolete_key, None)

bot_settings["number_country"] = {}  # Country is always detected from each number prefix.

user_states = {}
temp_data = {}
user_cooldowns = {}



# ==========================================
# Universal Number File Parser
# ==========================================
def _normalize_uploaded_number(value):
    if value is None: return None
    digits = re.sub(r"\D", "", str(value).strip())
    if not (5 <= len(digits) <= 18): return None
    return "+" + digits

def _extract_numbers_from_text(text):
    if not text: return []
    text = str(text).replace("\x00", " ")
    found = []
    pattern = re.compile(r"(?<!\d)(?:\+\d[\d\s().-]{4,24}\d|\d[\d\s().-]{4,24}\d)(?!\d)")
    for m in pattern.finditer(text):
        n = _normalize_uploaded_number(m.group(0))
        if n: found.append(n)
    for m in re.finditer(r"(?<!\d)\d{5,18}(?!\d)", text):
        n = _normalize_uploaded_number(m.group(0))
        if n: found.append(n)
    return found

def _xlsx_text_values(raw):
    import xml.etree.ElementTree as ET
    values=[]
    with zipfile.ZipFile(io.BytesIO(raw),'r') as z:
        names=z.namelist(); shared=[]
        if 'xl/sharedStrings.xml' in names:
            root=ET.fromstring(z.read('xl/sharedStrings.xml')); ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            for si in root.findall('.//m:si',ns): shared.append(''.join(x.text or '' for x in si.findall('.//m:t',ns)))
        ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        for name in names:
            if not (name.startswith('xl/worksheets/') and name.endswith('.xml')): continue
            root=ET.fromstring(z.read(name))
            for cell in root.findall('.//m:c',ns):
                v=cell.find('m:v',ns)
                if v is None or v.text is None: continue
                val=v.text
                if cell.get('t')=='s':
                    try: val=shared[int(val)]
                    except: pass
                values.append(val)
            for inline in root.findall('.//m:is',ns):
                val=''.join(x.text or '' for x in inline.findall('.//m:t',ns))
                if val: values.append(val)
    return values

def _docx_text_values(raw):
    import xml.etree.ElementTree as ET
    values=[]
    with zipfile.ZipFile(io.BytesIO(raw),'r') as z:
        for name in z.namelist():
            if name.startswith('word/') and name.endswith('.xml'):
                try: root=ET.fromstring(z.read(name))
                except: continue
                vals=[e.text for e in root.iter() if e.tag.endswith('}t') and e.text]
                if vals: values.append(' '.join(vals))
    return values

def extract_numbers_from_uploaded_file(filename, raw):
    """Accept any Telegram document; parse common formats and scan unknown ones."""
    ext=os.path.splitext(str(filename).lower())[1]; texts=[]
    if ext in {'.xlsx','.xlsm','.xltx','.xltm'}:
        try: texts.extend(_xlsx_text_values(raw))
        except Exception as e: print(f'XLSX parser warning: {e}')
    elif ext=='.docx':
        try: texts.extend(_docx_text_values(raw))
        except Exception as e: print(f'DOCX parser warning: {e}')
    elif ext=='.pdf':
        for mod in ('pypdf','PyPDF2'):
            try:
                m=__import__(mod); reader=m.PdfReader(io.BytesIO(raw))
                for page in reader.pages: texts.append(page.extract_text() or '')
                break
            except: pass
    if not texts or ext not in {'.xlsx','.xlsm','.xltx','.xltm','.docx','.pdf'}:
        for enc in ('utf-8-sig','utf-8','utf-16','latin-1'):
            try: texts.append(raw.decode(enc)); break
            except: pass
    if not texts: texts.append(''.join(chr(b) if 32<=b<127 else ' ' for b in raw))
    nums=[]
    for value in texts: nums.extend(_extract_numbers_from_text(value))
    return list(dict.fromkeys(nums))

# ==========================================
# Telegram API & Helpers
# ==========================================
tg_session = requests.Session() # 🌟 Keep-Alive Connection (Makes bot 10x faster)

def api_call(method, payload=None):
    url = f"{BASE_URL}/{method}"
    try:
        # 🌟 Added timeout to prevent hanging!
        res = tg_session.post(url, json=payload, timeout=15)
        return res.json()
    except Exception as e:
        return {}

def _rich_button_markup(reply_markup):
    """Convert existing inline-keyboard rows to Telegram Rich Message buttons."""
    rich_rows = []
    for row in (reply_markup or {}).get("inline_keyboard", []):
        items = []
        for item in row:
            label = html.escape(str(item.get("text", "") or "Button"))
            custom_id = str(item.get("icon_custom_emoji_id", "") or "")
            if custom_id:
                emoji_char = str(item.get("icon_custom_emoji_char", "⭐") or "⭐")
                label = f'<tg-emoji emoji-id="{html.escape(custom_id, quote=True)}">{html.escape(emoji_char)}</tg-emoji> {label}'
            style = str(item.get("style", "primary") or "primary")
            style_attr = "" if style in ("normal", "default", "secondary") else f' style="{html.escape(style, quote=True)}"'
            if item.get("url"):
                items.append(f'<tg-button type="url"{style_attr} url="{html.escape(str(item["url"]), quote=True)}">{label}</tg-button>')
            elif isinstance(item.get("copy_text"), dict) and item["copy_text"].get("text") is not None:
                items.append(f'<tg-button type="copy_text"{style_attr} text="{html.escape(str(item["copy_text"]["text"]), quote=True)}">{label}</tg-button>')
            elif item.get("callback_data"):
                items.append(f'<tg-button type="callback_data"{style_attr} data="{html.escape(str(item["callback_data"]), quote=True)}">{label}</tg-button>')
        if items:
            rich_rows.append("<tg-button-row>" + "".join(items) + "</tg-button-row>")
    return "".join(rich_rows)


def send_message(chat_id, text, reply_markup=None, parse_mode="HTML"):
    if isinstance(text, str) and text.startswith("__TELEGRAM_RICH_OTP__"):
        rich_html = text[len("__TELEGRAM_RICH_OTP__"):]
        rich_html += _rich_button_markup(reply_markup)
        result = api_call("sendRichMessage", {"chat_id": chat_id, "rich_message": {"html": rich_html}})
        if result and result.get("ok"):
            return result
        # Fallback keeps the message and ordinary inline buttons available on
        # Bot API deployments that do not expose sendRichMessage.
        plain = html.unescape(re.sub(r"<[^>]+>", "", rich_html))
        payload = {"chat_id": chat_id, "text": plain, "disable_web_page_preview": True}
        if reply_markup: payload["reply_markup"] = reply_markup
        return api_call("sendMessage", payload)
    payload = {"chat_id": chat_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = reply_markup
    return api_call("sendMessage", payload)

def send_photo(chat_id, photo_url_or_file_id, caption="", reply_markup=None, parse_mode="HTML"):
    payload = {"chat_id": chat_id, "photo": photo_url_or_file_id, "caption": caption, "parse_mode": parse_mode}
    if reply_markup: payload["reply_markup"] = reply_markup
    return api_call("sendPhoto", payload)

def edit_message(chat_id, message_id, text, reply_markup=None, parse_mode="HTML"):
    # Rich (table) cards cannot be edited with editMessageText: use the rich edit / replace path.
    if isinstance(text, str) and text.startswith("__TELEGRAM_RICH_OTP__"):
        return _bulk_update_rich(chat_id, message_id, text, reply_markup)
    payload = {"chat_id": chat_id, "message_id": message_id, "text": text, "parse_mode": parse_mode, "disable_web_page_preview": True}
    if reply_markup: payload["reply_markup"] = reply_markup
    res = api_call("editMessageText", payload)
    # The target may be a rich (table) message, which a plain edit cannot change:
    # send the new text and remove the old message so menus keep working.
    if res and not res.get("ok") and message_id:
        desc = str(res.get("description", "")).lower()
        if "not modified" not in desc and res.get("error_code") != 429:
            new = send_message(chat_id, text, reply_markup=reply_markup, parse_mode=parse_mode)
            if new and new.get("ok"):
                try:
                    delete_message(chat_id, message_id)
                except Exception:
                    pass
                return new
    return res

def delete_message(chat_id, message_id):
    return api_call("deleteMessage", {"chat_id": chat_id, "message_id": message_id})

def answer_callback(callback_id, text="", show_alert=False):
    callback_key = str(callback_id or "")
    if callback_key:
        with callback_guard_lock:
            if callback_key in callback_answered_ids:
                return
            callback_answered_ids.add(callback_key)
            if len(callback_answered_ids) > 5000:
                callback_answered_ids.clear()
                callback_answered_ids.add(callback_key)
    api_call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text, "show_alert": show_alert})

def send_document(chat_id, filename, text_content, caption=None):
    """Send a generated text file to Telegram."""
    url = f"{BASE_URL}/sendDocument"
    if isinstance(text_content, str):
        text_content = text_content.encode("utf-8")
    files = {"document": (str(filename), text_content, "text/plain")}
    data = {"chat_id": chat_id, "parse_mode": "HTML"}
    if caption:
        data["caption"] = str(caption)
    try:
        response = tg_session.post(url, data=data, files=files, timeout=30)
        return response.json()
    except Exception as exc:
        print(f"sendDocument error: {exc}")
        return {}

# 🌟 Local User List
all_known_users = set()

def sync_users_list():
    global all_known_users
    try:
        if os.path.exists("users_list.json"):
            with open("users_list.json", "r") as f:
                all_known_users = set(json.load(f))
        if not all_known_users and db:
            for doc in db.collection('users').select([]).stream():
                all_known_users.add(doc.id)
            with open("users_list.json", "w") as f:
                json.dump(list(all_known_users), f)
    except: pass

threading.Thread(target=sync_users_list, daemon=True).start()

def _save_users_list():
    try:
        with open("users_list.json", "w") as f:
            json.dump(list(all_known_users), f)
    except: pass

def register_user_local(uid):
    uid_str = str(uid)
    if uid_str not in all_known_users:
        all_known_users.add(uid_str)
        # 🌟 Non-blocking background save (Prevents lag)
        threading.Thread(target=_save_users_list, daemon=True).start()

def broadcast_copymessage(from_chat_id, msg_id, status_msg_id=None):
    success = 0
    failed = 0
    users = list(all_known_users)
    
    # 🌟 Dedicated Connection Pool for Broadcast (Fixes Port Exhaustion & Network Lag)
    b_session = requests.Session()
    url = f"{BASE_URL}/copyMessage"
    
    for user_id in users:
        payload = {"chat_id": user_id, "from_chat_id": from_chat_id, "message_id": msg_id}
        try:
            res = b_session.post(url, json=payload, timeout=5).json()
            if res.get("ok"): success += 1
            else: failed += 1
        except:
            failed += 1
        time.sleep(0.035) # Safe speed (28 msgs/sec) to prevent Telegram Ban

    if status_msg_id:
        try:
            delete_message(from_chat_id, status_msg_id)
        except Exception:
            pass
        

def render_body_text(text):
    if not text: return str(text)
    parts = re.split(r'(<tg-emoji.*?</tg-emoji>)', str(text))
    for i in range(len(parts)):
        if not parts[i].startswith('<tg-emoji'):
            for normal_emj, prem_id in GLOBAL_BODY_EMOJIS.items():
                if normal_emj in parts[i]:
                    parts[i] = parts[i].replace(normal_emj, f'<tg-emoji emoji-id="{prem_id}">{normal_emj}</tg-emoji>')
    return "".join(parts)

def extract_premium_html(msg):
    text = msg.get("text", msg.get("caption", ""))
    entities = msg.get("entities", msg.get("caption_entities", []))
    if not entities: return text
    try:
        b_text = text.encode('utf-16-le')
        c_entities = [e for e in entities if e.get("type") == "custom_emoji"]
        c_entities.sort(key=lambda x: x["offset"], reverse=True)
        for ent in c_entities:
            offset = ent["offset"] * 2
            length = ent["length"] * 2
            eid = ent["custom_emoji_id"]
            emoji_char = b_text[offset:offset+length].decode('utf-16-le')
            html_tag = f'<tg-emoji emoji-id="{eid}">{emoji_char}</tg-emoji>'
            replacement = html_tag.encode('utf-16-le')
            b_text = b_text[:offset] + replacement + b_text[offset+length:]
        return b_text.decode('utf-16-le')
    except Exception as e:
        return text 

# ---------------------------------------------------------------------------
# +1 (NANP) is shared by USA, Canada and many Caribbean countries, so the
# country is decided from the 3-digit area code that follows the "1".
# Any area code not listed here falls back to the old behaviour (US / the
# country the admin typed at upload time).
# ---------------------------------------------------------------------------
NANP_AREA_ISO = {}
for _iso_, _codes_ in {
    "CA": "204 226 236 249 250 257 263 289 306 343 354 365 367 368 382 403 416 418 428 431 437 438 450 468 474 "
          "506 514 519 548 579 581 584 587 604 613 639 647 672 683 705 709 742 753 778 780 782 807 819 825 867 "
          "873 879 902 905 942",
    "AG": "268", "AI": "264", "BS": "242", "BB": "246", "BM": "441", "VG": "284", "KY": "345",
    "DM": "767", "DO": "809 829 849", "GD": "473", "JM": "658 876", "MS": "664", "KN": "869",
    "LC": "758", "VC": "784", "SX": "721", "TT": "868", "TC": "649", "VI": "340",
    "PR": "787 939", "GU": "671", "MP": "670",
}.items():
    for _c_ in _codes_.split():
        NANP_AREA_ISO[_c_] = _iso_


def nanp_iso_from_number(num):
    """ISO of a +1 number from its area code, or None if not +1 / area unknown."""
    clean = re.sub(r"\D", "", str(num or ""))
    if len(clean) >= 4 and clean.startswith("1"):
        return NANP_AREA_ISO.get(clean[1:4])
    return None


def resolve_number_iso(num, country=""):
    """Resolve the country from the longest matching international number prefix."""
    clean = re.sub(r"\D", "", str(num or ""))
    if clean.startswith("00"):
        clean = clean[2:]
    prefix_map = bot_settings.get("country_prefix_map", {})
    if isinstance(prefix_map, dict):
        for prefix in sorted((str(p) for p in prefix_map if str(p).isdigit()), key=len, reverse=True):
            if clean.startswith(prefix):
                return str(prefix_map.get(prefix, "XX")).upper()
    _n = nanp_iso_from_number(num)
    if _n:
        return _n
    sorted_codes = sorted(
        (str(k) for k in bot_settings.get("premium_flags", {}).keys() if "_" not in str(k)),
        key=len, reverse=True
    )
    for code in sorted_codes:
        if clean.startswith(code):
            data = bot_settings["premium_flags"].get(code, {})
            return str(data.get("iso", "XX")).upper()
    return "XX"


# ISO -> full country name. Used when a premium flag entry is missing,
# so the country is never shown as a bare 2-letter code like "CA".
ISO_COUNTRY_NAMES = {
    "AD": "Andorra",
    "AE": "United Arab Emirates",
    "AF": "Afghanistan",
    "AG": "Antigua and Barbuda",
    "AI": "Anguilla",
    "AL": "Albania",
    "AM": "Armenia",
    "AO": "Angola",
    "AR": "Argentina",
    "AT": "Austria",
    "AU": "Australia",
    "AW": "Aruba",
    "AX": "Aland Islands",
    "AZ": "Azerbaijan",
    "BA": "Bosnia and Herzegovina",
    "BB": "Barbados",
    "BD": "Bangladesh",
    "BE": "Belgium",
    "BF": "Burkina Faso",
    "BG": "Bulgaria",
    "BH": "Bahrain",
    "BI": "Burundi",
    "BJ": "Benin",
    "BM": "Bermuda",
    "BN": "Brunei",
    "BO": "Bolivia",
    "BQ": "Bonaire",
    "BR": "Brazil",
    "BS": "Bahamas",
    "BT": "Bhutan",
    "BW": "Botswana",
    "BY": "Belarus",
    "BZ": "Belize",
    "CA": "Canada",
    "CD": "Congo, The Democratic Republic of the",
    "CF": "Central African Republic",
    "CG": "Congo",
    "CH": "Switzerland",
    "CI": "Côte d'Ivoire (Ivory Coast)",
    "CK": "Cook Islands",
    "CL": "Chile",
    "CM": "Cameroon",
    "CN": "China",
    "CO": "Colombia",
    "CR": "Costa Rica",
    "CU": "Cuba",
    "CV": "Cape Verde",
    "CW": "Curacao",
    "CY": "Cyprus",
    "CZ": "Czechia",
    "DE": "Germany",
    "DJ": "Djibouti",
    "DK": "Denmark",
    "DM": "Dominica",
    "DO": "Dominican Republic",
    "DZ": "Algeria",
    "EC": "Ecuador",
    "EE": "Estonia",
    "EG": "Egypt",
    "EH": "Western Sahara",
    "ER": "Eritrea",
    "ES": "Spain",
    "ET": "Ethiopia",
    "EU": "European Union",
    "FI": "Finland",
    "FJ": "Fiji",
    "FK": "Falkland Islands",
    "FM": "Micronesia, Federated States of",
    "FO": "Faroe Islands",
    "FR": "France",
    "GA": "Gabon",
    "GB": "United Kingdom",
    "GD": "Grenada",
    "GE": "Georgia",
    "GF": "French Guiana",
    "GG": "Guernsey",
    "GH": "Ghana",
    "GI": "Gibraltar",
    "GL": "Greenland",
    "GM": "Gambia",
    "GN": "Guinea",
    "GP": "Guadeloupe",
    "GQ": "Equatorial Guinea",
    "GR": "Greece",
    "GT": "Guatemala",
    "GU": "Guam",
    "GW": "Guinea-Bissau",
    "GY": "Guyana",
    "HK": "Hong Kong",
    "HN": "Honduras",
    "HR": "Croatia",
    "HT": "Haiti",
    "HU": "Hungary",
    "ID": "Indonesia",
    "IE": "Ireland",
    "IL": "Israel",
    "IM": "Isle of Man",
    "IN": "India",
    "IQ": "Iraq",
    "IR": "Iran, Islamic Republic Of",
    "IS": "Iceland",
    "IT": "Italy",
    "JE": "Jersey",
    "JM": "Jamaica",
    "JO": "Jordan",
    "JP": "Japan",
    "KE": "Kenya",
    "KG": "Kyrgyzstan",
    "KH": "Cambodia",
    "KI": "Kiribati",
    "KM": "Comoros",
    "KN": "Saint Kitts and Nevis",
    "KP": "Korea, Democratic People's Republic of",
    "KR": "South Korea",
    "KW": "Kuwait",
    "KY": "Cayman Islands",
    "KZ": "Kazakhstan",
    "LA": "Lao People's Democratic Republic",
    "LB": "Lebanon",
    "LC": "Saint Lucia",
    "LI": "Liechtenstein",
    "LK": "Sri Lanka",
    "LR": "Liberia",
    "LS": "Lesotho",
    "LT": "Lithuania",
    "LU": "Luxembourg",
    "LV": "Latvia",
    "LY": "Libya",
    "MA": "Morocco",
    "MC": "Monaco",
    "MD": "Moldova, Republic of",
    "ME": "Montenegro",
    "MG": "Madagascar",
    "MH": "Marshall Islands",
    "MK": "Republic of North Macedonia",
    "ML": "Mali",
    "MM": "Myanmar",
    "MN": "Mongolia",
    "MO": "Macau",
    "MP": "Northern Mariana Islands",
    "MQ": "Martinique",
    "MR": "Mauritania",
    "MS": "Montserrat",
    "MT": "Malta",
    "MU": "Mauritius",
    "MV": "Maldives",
    "MW": "Malawi",
    "MX": "Mexico",
    "MY": "Malaysia",
    "MZ": "Mozambique",
    "NA": "Namibia",
    "NC": "New Caledonia",
    "NE": "Niger",
    "NF": "Norfolk Island",
    "NG": "Nigeria",
    "NI": "Nicaragua",
    "NL": "Netherlands",
    "NO": "Norway",
    "NP": "Nepal",
    "NR": "Nauru",
    "NU": "Niue",
    "NZ": "New Zealand",
    "OM": "Oman",
    "PA": "Panama",
    "PE": "Peru",
    "PF": "French Polynesia",
    "PG": "Papua New Guinea",
    "PH": "Philippines",
    "PK": "Pakistan",
    "PL": "Poland",
    "PM": "Saint Pierre and Miquelon",
    "PN": "Pitcairn Islands",
    "PR": "Puerto Rico",
    "PS": "Palestinian Territory, Occupied",
    "PT": "Portugal",
    "PW": "Palau",
    "PY": "Paraguay",
    "QA": "Qatar",
    "RE": "Reunion",
    "RO": "Romania",
    "RS": "Serbia",
    "RU": "Russian Federation",
    "RW": "Rwanda",
    "SA": "Saudi Arabia",
    "SB": "Solomon Islands",
    "SC": "Seychelles",
    "SD": "Sudan",
    "SE": "Sweden",
    "SG": "Singapore",
    "SH": "Saint Helena",
    "SI": "Slovenia",
    "SJ": "Svalbard and Jan Mayen",
    "SK": "Slovakia",
    "SL": "Sierra Leone",
    "SM": "San Marino",
    "SN": "Senegal",
    "SO": "Somalia",
    "SR": "Suriname",
    "SS": "South Sudan",
    "ST": "Sao Tome and Principe",
    "SV": "El Salvador",
    "SX": "Sint Maarten",
    "SY": "Syrian Arab Republic",
    "SZ": "Eswatini (Swaziland)",
    "TC": "Turks and Caicos Islands",
    "TD": "Chad",
    "TG": "Togo",
    "TH": "Thailand",
    "TJ": "Tajikistan",
    "TK": "Tokelau",
    "TL": "Timor-Leste",
    "TM": "Turkmenistan",
    "TN": "Tunisia",
    "TO": "Tonga",
    "TR": "Turkey",
    "TT": "Trinidad and Tobago",
    "TV": "Tuvalu",
    "TW": "Taiwan",
    "TZ": "Tanzania, United Republic of",
    "UA": "Ukraine",
    "UG": "Uganda",
    "US": "United States",
    "UY": "Uruguay",
    "UZ": "Uzbekistan",
    "VA": "Holy See (Vatican City State)",
    "VC": "Saint Vincent and the Grenadines",
    "VE": "Venezuela",
    "VG": "British Virgin Islands",
    "VI": "US Virgin Islands",
    "VN": "Vietnam",
    "VU": "Vanuatu",
    "WF": "Wallis and Futuna",
    "WS": "Samoa",
    "XK": "Kosovo",
    "YE": "Yemen",
    "YT": "Mayotte",
    "ZA": "South Africa",
    "ZM": "Zambia",
    "ZW": "Zimbabwe"
}


def country_full_name(iso):
    iso = str(iso or "").upper().strip()
    for _k, _d in bot_settings.get("premium_flags", {}).items():
        if str(_d.get("iso", "")).upper() == iso:
            _n = str(_d.get("name", "") or "").strip()
            if _n and _n.upper() != iso:
                return _n
    return ISO_COUNTRY_NAMES.get(iso, iso)


def store_premium_flag(code, iso, entry, fresh=None):
    """Save a premium flag without letting countries that share a calling code
    (+1 US/CA/..., +44 GB/JE/..., +212 MA/EH) overwrite each other.
    The first country stored for a code keeps the plain key (used for number
    prefix detection); later ones get '<code>_<ISO>' and are still found by ISO.
    `fresh` = set of codes already written in the current upload."""
    flags = bot_settings.setdefault("premium_flags", {})
    iso = str(iso).upper()
    for k in [k for k, v in flags.items() if str(v.get("iso", "")).upper() == iso]:
        del flags[k]
    key = str(code)
    if key in flags and (fresh is None or key in fresh):
        key = f"{code}_{iso}"
    flags[key] = entry
    if fresh is not None and key == str(code):
        fresh.add(key)
    return key


def load_country_prefix_file():
    """Load country calling prefixes and premium flags from adjacent Premium Flag.txt."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    candidates = [os.path.join(base_dir, "Premium_Flag.txt"), os.path.join(base_dir, "Premium Flag.txt")]
    flag_path = next((p for p in candidates if os.path.isfile(p)), "")
    if not flag_path:
        return 0
    prefix_map = {}
    loaded_flags = {}
    seen_codes = {}
    seen_isos = set()
    loaded = 0
    try:
        with open(flag_path, "r", encoding="utf-8-sig") as fh:
            for line in fh:
                json_match = re.search(r"(\{.*\})\s*$", line)
                code_match = re.search(r"\((\d+)\)", line)
                iso_match = re.search(r"\(([A-Za-z]{2})\)", line)
                if not (json_match and code_match and iso_match):
                    continue
                try:
                    entry = json.loads(json_match.group(1))
                except Exception:
                    continue
                code = code_match.group(1)
                iso = iso_match.group(1).upper()
                char = entry.get("emoji")
                emoji_id = str(entry.get("id", "") or "")
                name = line[:json_match.start()].strip()
                name = name.replace(f"({code})", "").replace(f"({iso_match.group(1)})", "").replace(char or "", "").strip()
                prefixes = entry.get("prefixes")
                if not isinstance(prefixes, list):
                    prefixes = [code]
                for raw_prefix in prefixes:
                    prefix = re.sub(r"\D", "", str(raw_prefix or ""))
                    if not prefix:
                        continue
                    if prefix == code:
                        prefix_map.setdefault(prefix, iso)
                    else:
                        prefix_map[prefix] = iso
                if char and emoji_id and iso not in seen_isos:
                    key = code if code not in seen_codes else f"{code}_{iso}"
                    if key in loaded_flags and loaded_flags[key].get("iso") != iso:
                        key = f"{code}_{iso}"
                    loaded_flags[key] = {"char": char, "iso": iso, "name": name or iso, "id": emoji_id}
                    seen_codes.setdefault(code, iso)
                    seen_isos.add(iso)
                loaded += 1
        if prefix_map:
            bot_settings["country_prefix_map"] = prefix_map
        if loaded_flags:
            existing = bot_settings.get("premium_flags", {})
            for key, value in list(existing.items()):
                if isinstance(value, dict) and str(value.get("iso", "")).upper() in seen_isos:
                    existing.pop(key, None)
            existing.update(loaded_flags)
            bot_settings["premium_flags"] = existing
        print(f"Country prefix file loaded: {len(prefix_map)} prefixes, {len(loaded_flags)} flags")
        return loaded
    except Exception as exc:
        print(f"Country prefix file load failed: {type(exc).__name__}: {exc}")
        return 0


load_country_prefix_file()


def _clean_num_key(num):
    return re.sub(r"\D", "", str(num or ""))


def uploaded_country_for_number(num):
    """Country the admin typed when uploading this number (authoritative)."""
    key = _clean_num_key(num)
    if not key:
        return None
    c = (bot_settings.get("number_country") or {}).get(key)
    if c:
        return c
    rec = paid_sessions.get(key) or paid_sessions.get("+" + key) or paid_sessions.get(str(num))
    if isinstance(rec, dict) and rec.get("country"):
        return rec["country"]
    return None


def register_uploaded_numbers(country, numbers):
    m = bot_settings.setdefault("number_country", {})
    for n in numbers:
        k = _clean_num_key(n)
        if k:
            m[k] = country


def get_flag_info_from_num(num):
    """Return flag data from the phone prefix only (never saved admin country)."""
    iso = resolve_number_iso(num)
    for _k, _d in bot_settings.get("premium_flags", {}).items():
        if str(_d.get("iso", "")).upper() == iso and iso != "XX":
            return _d.get("char", "🌍"), iso, _d.get("id")
    return "🌍", iso, None

def get_flag_and_code(num):
    char, iso, _ = get_flag_info_from_num(num)
    return char, iso

def get_premium_flag_html_by_iso(iso):
    """Return the configured Telegram custom-emoji flag for a country ISO."""
    iso = str(iso or "").upper().strip()
    for _calling_code, data in bot_settings.get("premium_flags", {}).items():
        if str(data.get("iso", "")).upper() == iso:
            char = str(data.get("char", "") or "")
            emoji_id = str(data.get("id", "") or "")
            if char and emoji_id.isdigit():
                return f'<tg-emoji emoji-id="{emoji_id}">{char}</tg-emoji>'
            if char:
                return char
    if len(iso) == 2 and iso.isalpha():
        return chr(0x1F1E6 + ord(iso[0]) - ord("A")) + chr(0x1F1E6 + ord(iso[1]) - ord("A"))
    return "🌍"

def get_flag_info_html(num_or_iso, return_full_name=False):
    if len(num_or_iso) == 2:
        if return_full_name:
            return country_full_name(num_or_iso)
        for code, data in bot_settings.get("premium_flags", {}).items():
            if data.get("iso") == num_or_iso:
                eid = data.get("id")
                char = data.get("char")
                name = data.get("name", num_or_iso)
                if return_full_name: return name
                if eid: return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
                return char
        return "🌍"
        
    char, _iso, eid = get_flag_info_from_num(num_or_iso)
    if return_full_name:
        if _iso and _iso != "XX":
            for code, data in bot_settings.get("premium_flags", {}).items():
                if str(data.get("iso", "")).upper() == str(_iso).upper():
                    return data.get("name", num_or_iso)
        for code, data in bot_settings.get("premium_flags", {}).items():
            if "_" in str(code):
                continue
            clean = num_or_iso.replace("+", "").replace(" ", "")
            if clean.startswith(code): return data.get("name", num_or_iso)
        return num_or_iso
        
    if eid:
        return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>'
    return char

def get_uploaded_country_iso(country_name):
    """Resolve the manually-entered uploaded-stock country to its ISO code.
    Match configured premium flag names first; never infer from the phone prefix.
    """
    wanted = re.sub(r"[^a-z0-9]", "", str(country_name or "").lower())
    aliases = {
        "unitedstates": "US", "unitedstatesofamerica": "US", "usa": "US", "us": "US",
        "america": "US", "uk": "GB", "unitedkingdom": "GB", "greatbritain": "GB",
        "southkorea": "KR", "republicofkorea": "KR", "northkorea": "KP",
        "russia": "RU", "russianfederation": "RU",
    }
    if wanted in aliases:
        return aliases[wanted]
    for _prefix, info in bot_settings.get("premium_flags", {}).items():
        name = re.sub(r"[^a-z0-9]", "", str(info.get("name", "")).lower())
        iso = str(info.get("iso", "")).upper()
        if wanted and (wanted == name or (name and wanted in (name,))):
            return iso
    return "XX"


def get_uploaded_country_flag_html(country_name):
    """Return the configured premium flag for the manually-entered country."""
    iso = get_uploaded_country_iso(country_name)
    if iso != "XX":
        for _calling_code, data in bot_settings.get("premium_flags", {}).items():
            if str(data.get("iso", "")).upper() == iso:
                char = str(data.get("char", "") or "")
                emoji_id = str(data.get("id", "") or "")
                if char and emoji_id.isdigit():
                    return f'<tg-emoji emoji-id="{emoji_id}">{char}</tg-emoji>'
                if char:
                    return char
        if len(iso) == 2 and iso.isalpha():
            return chr(0x1F1E6 + ord(iso[0]) - ord("A")) + chr(0x1F1E6 + ord(iso[1]) - ord("A"))
    return "🌍"


def _upsert_number_record(records, number, api_url):
    """Store number and its API URL, upgrading old number-only entries in place."""
    number = str(number)
    entry = {"num": number, "url": str(api_url or "")}
    for index, old in enumerate(records):
        old_num = str(old.get("num", "")) if isinstance(old, dict) else str(old)
        if old_num == number:
            records[index] = entry
            return
    records.append(entry)

def mask_number(num):
    clean = num.replace("+", "").replace(" ", "")
    mask = bot_settings.get("mask_emoji", {}) if "bot_settings" in globals() else {}
    mask_id = str(mask.get("id", "") or "")
    mask_char = str(mask.get("char", "") or "")
    if mask_id and mask_char:
        mask = f'<tg-emoji emoji-id="{mask_id}">{mask_char}</tg-emoji>'
    else:
        mask = mask_char or "DXA"
    if len(clean) > 7: return f"{clean[:3]}{mask}{clean[-4:]}"
    elif len(clean) > 4: return f"{clean[:1]}{mask}{clean[-4:]}"
    return clean


def mask_activity_number(num):
    """Mask activity-group purchase notices while preserving country prefix and last digits."""
    raw = str(num or "").strip()
    has_plus = raw.startswith("+")
    digits = "".join(ch for ch in raw if ch.isdigit())
    if len(digits) <= 8:
        return ("+" if has_plus else "") + digits
    # Keep the first five and last three digits, as in +88017***789.
    masked = f"{digits[:5]}***{digits[-3:]}"
    return ("+" if has_plus else "") + masked


def mask_activity_user_id(user_id):
    """Show only the first four and last two digits of a user ID in group notices."""
    digits = "".join(ch for ch in str(user_id or "") if ch.isdigit())
    if len(digits) <= 6:
        return digits
    return f"{digits[:4]}****{digits[-2:]}"

LANG_MAP = {
    "#EN": "English", "#BN": "Bengali", "#AR": "Arabic", "#HI": "Hindi", 
    "#PA": "Punjabi", "#GU": "Gujarati", "#OR": "Odia", "#TA": "Tamil", 
    "#TE": "Telugu", "#KN": "Kannada", "#ML": "Malayalam", "#SI": "Sinhala", 
    "#TH": "Thai", "#LO": "Lao", "#BO": "Tibetan", "#MY": "Burmese", 
    "#AM": "Amharic", "#KM": "Khmer", "#KA": "Georgian", "#HY": "Armenian", 
    "#HE": "Hebrew", "#EL": "Greek", "#RU": "Russian", "#ZH": "Chinese", 
    "#JA": "Japanese", "#KO": "Korean", "#ID": "Indonesian", "#MS": "Malay", 
    "#VN": "Vietnamese", "#TL": "Filipino", "#ES": "Spanish", "#PT": "Portuguese", 
    "#FR": "French", "#DE": "German", "#IT": "Italian", "#PL": "Polish", 
    "#TR": "Turkish", "#NL": "Dutch", "#SV": "Swedish", "#DA": "Danish", 
    "#NO": "Norwegian", "#FI": "Finnish", "#CS": "Czech", "#SK": "Slovak", 
    "#HU": "Hungarian", "#RO": "Romanian", "#HR": "Croatian", "#BG": "Bulgarian", 
    "#UK": "Ukrainian", "#SW": "Swahili", "#AF": "Afrikaans"
}

# ==========================================
# 🌟 ADVANCED SERVICE & LANGUAGE DETECTION
# ==========================================

SERVICE_SMS_KEYWORDS = {
    # 🟢 Social Media & Chat (Added Arabic Keywords)
    "whatsapp": ["whatsapp", "whatsa", "whatsap", "whats", "whatsapp business", "whatsapp me", "whatsapp code", "whatsap", "واتساب", "واتساپ", "واٹس ایپ", "व्हाट्सएप", "वाट्सएप", "वॉट्सऐप", "व्हाट्सप्प", "হোয়াটসঅ্যাপ", "হোটসঅ্যাপ", "ватсап", "уотсап", "вотсап", "ватс апп", "వాట్సాప్", "വാട്‌സ്ആപ്പ്", "வாட்ஸ்அப்", "ವಾಟ್ಸಾಪ್", "વોટ્સએપ", "ਵਟਸਐਪ", "ହ୍ଵାଟସ୍ ଆପ୍", "වට්ස්ඇප්", "วอตส์แอปป์", "วอทส์แอพ", "ဝက်စ်အက်ပ်", "វ៉តសាប់", "ວອດແອັບ", "ワッツアップ", "왓츠앱", "whatsapp的", "whatsapp验证码", "וואטסאפ", "γουάτσαπ", "ዋትስአፕ", "ვოთსאფი", "վոթսափ"],
    "facebook": ["facebook", "fb", "meta", "fbook", "fb code", "facebook code", "فيسبوك", "فيس بوك"],
    "instagram": ["instagram", "insta", "ig", "ig code", "instagram code", "انستغرام", "انستقرام"],
    "telegram": ["telegram", "tg", "tele", "telegram code", "tg code", "t.me", "تيليجرام", "تليجرام"],
    "tiktok": ["tiktok", "tik tok", "tikvideo", "tiktok code", "tik code", "تيك توك"],
    "snapchat": ["snapchat", "snap", "snap code", "سناب شات"],
    "twitter": ["twitter", "x.com", "x code", "twitter code", "تويتر"],
    "discord": ["discord", "discord code", "ديسكورد"],
    "viber": ["viber", "viber code", "فايبر"],
    "line": ["line", "line code", "line verification", "لاين"],
    "wechat": ["wechat", "we chat", "wechat code", "وي تشات"],
    "signal": ["signal", "signal code", "سيجنال"],
    "linkedin": ["linkedin", "linked in", "لينكد إن"],
    "imo": ["imo", "imo code", "imo verification", "ايمو"],
    "kakaotalk": ["kakao", "kakaotalk", "كاكاو"],
    "qq": ["qq", "tencent qq"],
    "vk": ["vk", "vkontakte"],

    # 🔵 Tech & Mail
    "google": ["google", "gmail", "youtube", "g-", "google voice", "جوجل", "غوغل"],
    "microsoft": ["microsoft", "ms", "outlook", "live.com", "hotmail"],
    "apple": ["apple", "icloud", "itunes", "apple id"],
    "yahoo": ["yahoo", "yahoo code", "ymail"],
    "protonmail": ["proton", "protonmail"],
    
    # 💰 Crypto & Trading
    "binance": ["binance", "bnb", "binances"],
    "coinbase": ["coinbase"],
    "okx": ["okx", "okex"],
    "kucoin": ["kucoin"],
    "bybit": ["bybit"],
    "huobi": ["huobi", "htx"],
    "mexc": ["mexc"],
    "trustwallet": ["trust wallet", "trustwallet"],

    # 💳 Finance & Wallets
    "bkash": ["bkash", "b-kash", "bkash code"],
    "nagad": ["nagad", "nagad code"],
    "rocket": ["rocket", "dutch bangla"],
    "upay": ["upay", "upay code"],
    "paypal": ["paypal", "pay pal"],
    "paytm": ["paytm"],
    "cashapp": ["cash app", "cashapp"],
    "wise": ["wise", "transferwise"],

    # 🛒 E-commerce & Delivery
    "amazon": ["amazon", "amzn", "amazon code"],
    "ebay": ["ebay"],
    "aliexpress": ["aliexpress", "ali express"],
    "alibaba": ["alibaba"],
    "daraz": ["daraz", "daraz code"],
    "foodpanda": ["foodpanda", "food panda"],
    "uber": ["uber", "uber code", "uber verification", "uber eats"],
    "pathao": ["pathao", "pathao ride"],

    # 🎮 Gaming & Entertainment
    "netflix": ["netflix", "netflix code"],
    "spotify": ["spotify", "spotify code"],
    "steam": ["steam", "steam guard"],
    "epicgames": ["epic games", "epicgames"],
    "roblox": ["roblox", "roblox code"],
    "riotgames": ["riot", "riot games", "valorant", "league of legends"],
    "garena": ["garena", "free fire", "freefire"],
    "playstation": ["playstation", "psn"],

    # 🎲 Betting & Casino
    "1xbet": ["1xbet", "1x bet"],
    "melbet": ["melbet", "melbet code"],
    "linebet": ["linebet"],
    "bet365": ["bet365"],
    "megapari": ["megapari"],

    # ❤️ Dating
    "tinder": ["tinder", "tinder code"],
    "bumble": ["bumble"],
    "badoo": ["badoo"]
}

def detect_service(text):
    text_lower = str(text).lower()
    for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
        for kw in keywords:
            if kw in text_lower:
                return service_key.upper()
    return None

def get_service_info_html(service_text, msg_text=""):
    detected_service = str(service_text).strip()
    message = str(msg_text).lower().strip()
    if message:
        for service_key, keywords in SERVICE_SMS_KEYWORDS.items():
            if any(str(keyword).lower() in message for keyword in keywords):
                detected_service = str(service_key)
                break
    apps = bot_settings.get("premium_apps", {}) or {}
    target = _service_match_key(detected_service)
    if isinstance(apps, dict):
        for app_key, data in apps.items():
            if not isinstance(data, dict): continue
            candidates = [app_key, data.get("name", "")]
            candidates.extend(data.get("aliases", []) if isinstance(data.get("aliases"), list) else [])
            if any(_service_match_key(x) == target for x in candidates if x):
                full_name = data.get("name") or str(app_key).title()
                char = data.get("char") or data.get("emoji") or "📱"
                eid = data.get("id") or data.get("custom_emoji_id")
                if eid: return full_name, f'<tg-emoji emoji-id="{html.escape(str(eid), quote=True)}">{html.escape(str(char))}</tg-emoji>'
                return full_name, char
        for app_key, data in apps.items():
            if not isinstance(data, dict): continue
            candidates = [app_key, data.get("name", "")]
            candidates.extend(data.get("aliases", []) if isinstance(data.get("aliases"), list) else [])
            for candidate in candidates:
                key = _service_match_key(candidate)
                if len(key) >= 3 and target and (key in target or target in key):
                    full_name = data.get("name") or str(app_key).title()
                    char = data.get("char") or data.get("emoji") or "📱"
                    eid = data.get("id") or data.get("custom_emoji_id")
                    if eid: return full_name, f'<tg-emoji emoji-id="{html.escape(str(eid), quote=True)}">{html.escape(str(char))}</tg-emoji>'
                    return full_name, char
    if len(detected_service) > 20: return "Message", "💬"
    return detected_service.title(), "📱"

def detect_language(text):
    if not text: return "#EN"
    text_str = str(text)

    # ১. Unicode Block দিয়ে নিখুঁত বর্ণমালা শনাক্তকরণ (100% Accurate for scripts)
    if any('\u0600' <= c <= '\u06ff' for c in text_str): return "#AR" # Arabic / Persian / Urdu
    if any('\u0980' <= c <= '\u09ff' for c in text_str): return "#BN" # Bengali
    if any('\u0900' <= c <= '\u097f' for c in text_str): return "#HI" # Hindi / Marathi / Nepali
    if any('\u0a00' <= c <= '\u0a7f' for c in text_str): return "#PA" # Punjabi (Gurmukhi)
    if any('\u0a80' <= c <= '\u0aff' for c in text_str): return "#GU" # Gujarati
    if any('\u0b00' <= c <= '\u0b7f' for c in text_str): return "#OR" # Odia
    if any('\u0b80' <= c <= '\u0bff' for c in text_str): return "#TA" # Tamil
    if any('\u0c00' <= c <= '\u0c7f' for c in text_str): return "#TE" # Telugu
    if any('\u0c80' <= c <= '\u0cff' for c in text_str): return "#KN" # Kannada
    if any('\u0d00' <= c <= '\u0d7f' for c in text_str): return "#ML" # Malayalam
    if any('\u0d80' <= c <= '\u0dff' for c in text_str): return "#SI" # Sinhala
    if any('\u0e00' <= c <= '\u0e7f' for c in text_str): return "#TH" # Thai
    if any('\u0e80' <= c <= '\u0eff' for c in text_str): return "#LO" # Lao
    if any('\u0f00' <= c <= '\u0fff' for c in text_str): return "#BO" # Tibetan
    if any('\u1000' <= c <= '\u109f' for c in text_str): return "#MY" # Burmese (Myanmar)
    if any('\u1200' <= c <= '\u137f' for c in text_str): return "#AM" # Amharic (Ethiopic)
    if any('\u1780' <= c <= '\u17ff' for c in text_str): return "#KM" # Khmer
    if any('\u10a0' <= c <= '\u10ff' for c in text_str): return "#KA" # Georgian
    if any('\u0530' <= c <= '\u058f' for c in text_str): return "#HY" # Armenian
    if any('\u0590' <= c <= '\u05ff' for c in text_str): return "#HE" # Hebrew
    if any('\u0370' <= c <= '\u03ff' for c in text_str): return "#EL" # Greek
    if any('\u0400' <= c <= '\u04ff' for c in text_str): return "#RU" # Russian / Ukrainian (Cyrillic)
    if any('\u4e00' <= c <= '\u9fff' for c in text_str): return "#ZH" # Chinese
    if any('\u3040' <= c <= '\u309f' or '\u30a0' <= c <= '\u30ff' for c in text_str): return "#JA" # Japanese
    if any('\uac00' <= c <= '\ud7af' for c in text_str): return "#KO" # Korean

    # ২. OTP Keyword দিয়ে ভাষা শনাক্তকরণ (Latin script languages)
    text_lower = text_str.lower()
    
    # Asian / Pacific
    if any(w in text_lower for w in ["kode verifikasi", "jangan bagikan", "rahasia"]): return "#ID" # Indonesian
    if any(w in text_lower for w in ["kod pengesahan", "jangan kongsi"]): return "#MS" # Malay
    if any(w in text_lower for w in ["mã của bạn", "không chia sẻ", "mã xác minh"]): return "#VN" # Vietnamese
    if any(w in text_lower for w in ["ang iyong code", "huwag ibahagi"]): return "#TL" # Tagalog / Filipino
    
    # European / Americas
    if any(w in text_lower for w in ["código", "tu código", "verificación", "no compartas"]): return "#ES" # Spanish
    if any(w in text_lower for w in ["seu código", "código de verificação", "não compartilhe"]): return "#PT" # Portuguese
    if any(w in text_lower for w in ["code secret", "ne partagez pas", "votre code"]): return "#FR" # French
    if any(w in text_lower for w in ["dein code", "bestätigungscode", "nicht teilen"]): return "#DE" # German
    if any(w in text_lower for w in ["il tuo codice", "codice di verifica", "non condividere"]): return "#IT" # Italian
    if any(w in text_lower for w in ["twój kod", "nie udostępniaj", "kod weryfikacyjny"]): return "#PL" # Polish
    if any(w in text_lower for w in ["doğrulama kodu", "paylaşmayın", "onay kodu"]): return "#TR" # Turkish
    if any(w in text_lower for w in ["jouw code", "verificatiecode", "niet delen"]): return "#NL" # Dutch
    if any(w in text_lower for w in ["din kod", "verifieringskod", "dela inte"]): return "#SV" # Swedish
    if any(w in text_lower for w in ["bekræftelseskode", "del ikke"]): return "#DA" # Danish
    if any(w in text_lower for w in ["bekreftelseskode", "ikke del"]): return "#NO" # Norwegian
    if any(w in text_lower for w in ["vahvistuskoodi", "älä jaa"]): return "#FI" # Finnish
    if any(w in text_lower for w in ["váš kód", "ověřovací kód", "nesdílejte"]): return "#CS" # Czech
    if any(w in text_lower for w in ["overovací kód", "nezdieľajte"]): return "#SK" # Slovak
    if any(w in text_lower for w in ["ellenőrző kód", "ne oszd meg"]): return "#HU" # Hungarian
    if any(w in text_lower for w in ["codul tău", "codul de verificare", "nu partaja"]): return "#RO" # Romanian
    if any(w in text_lower for w in ["kontrolni kod", "kod za potvrdu", "ne delite"]): return "#HR" # Croatian/Serbian
    if any(w in text_lower for w in ["код за потвърждение", "не споделяйте"]): return "#BG" # Bulgarian
    if any(w in text_lower for w in ["ваш код", "код підтвердження"]): return "#UK" # Ukrainian
    
    # African
    if any(w in text_lower for w in ["msimbo wako", "usishiriki"]): return "#SW" # Swahili
    if any(w in text_lower for w in ["verifikasiekode", "moenie deel nie"]): return "#AF" # Afrikaans
    
    # ৩. উপরের কোনোটি না মিললে ডিফল্ট
    return "#EN"

def parse_chat_id(text):
    text = text.strip()
    if text.startswith("-100") or (text.startswith("-") and text[1:].isdigit()):
        return text
    if "t.me/" in text:
        parts = text.split("/")
        username = parts[-1]
        if username: return "@" + username if not username.startswith("@") else username
    if text.startswith("@"):
        return text
    return "@" + text

def is_admin(user_id):
    uid = str(user_id).strip()
    if uid == str(OWNER_ID):
        return True
    return any(uid == str(admin_id).strip() for admin_id in bot_settings.get("admins", []))

def check_force_join(user_id):
    if not bot_settings["fj_on"] or not bot_settings["fj_channels"]: return True
    if is_admin(user_id): return True
    for ch in bot_settings["fj_channels"]:
        res = api_call("getChatMember", {"chat_id": ch, "user_id": user_id})
        if res.get("ok") and res["result"]["status"] not in ["left", "kicked"]: continue
        else: return False
    return True

def send_force_join_msg(chat_id):
    kb = []
    for ch in bot_settings["fj_channels"]:
        url = f"https://t.me/{ch.replace('@', '')}" if ch.startswith("@") else ch
        kb.append([{"text": f"Join Channel", "icon_custom_emoji_id": "5789428375261023681", "url": url, "style": "primary"}])
    kb.append([{"text": "Check Joined", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "check_fj", "style": "success"}])
    send_message(chat_id, render_body_text(f"{PEM['warn']} <b>Please join our channels to use the bot!</b>"), reply_markup={"inline_keyboard": kb})

def is_user_banned(user_id):
    if is_admin(user_id): return False
    if user_id in user_banned_cache and time.time() - user_banned_cache[user_id]['time'] < 60:
        return user_banned_cache[user_id]['banned']
    banned = False
    if db:
        try:
            doc = db.collection('users').document(str(user_id)).get()
            banned = doc.exists and doc.to_dict().get("banned", False)
        except: pass
    user_banned_cache[user_id] = {'banned': banned, 'time': time.time()}
    return banned

# ==========================================
# Captcha Auto Login & Parsing Core
# ==========================================
def extract_otp_code(text):
    clean_text = re.sub(r'[\u200B-\u200D\uFEFF]', '', str(text))

    # 1. Multi-part OTPs (e.g. 123-456 or 809-761)
    multi_part = re.search(r'(\d{3}[-\s]+\d{3})|(\d{2}[-\s]+\d{2}[-\s]+\d{2})', clean_text)
    if multi_part:
        # হাইফেন (-) থাকলে সেটা রেখে দিবে, কিন্তু স্পেস থাকলে মুছে একসাথে করে দিবে
        return multi_part.group(0).replace(" ", "")

    # 2. Keyword-based extraction
    otp_keywords = ['code', 'is', 'otp', 'pin', 'verification', 'auth', 'কোড', 'رمز', 'your code']
    keywords_pattern = '|'.join(otp_keywords)
    keyword_match = re.search(rf'(?:{keywords_pattern})\s*(?:is|:|-|=)?\s*([a-z0-9]{{4,10}})', clean_text, re.I)
    if keyword_match and keyword_match.group(1).isdigit():
        return keyword_match.group(1)
        
    keyword_match_rev = re.search(rf'([a-z0-9]{{4,10}})\s*(?:is your|is the|কোড)', clean_text, re.I)
    if keyword_match_rev and keyword_match_rev.group(1).isdigit():
        return keyword_match_rev.group(1)

    # 3. Google OTP
    g_match = re.search(r'G-(\d{6})', clean_text, re.IGNORECASE)
    if g_match: return g_match.group(1)

    # 4. Digit sequences fallback
    digit_matches = re.findall(r'(?<!\d)\d{4,8}(?!\d)', clean_text)
    if digit_matches: return digit_matches[0]

    return None


# 🌟 Advanced Automated Background Captcha Solver 🌟


# ==========================================
# Local User Management
# ==========================================
# 🌟 Local User Cache: avoid repeated local-database reads
user_cache = {}

def get_user(user_id):
    if user_id in user_cache: return user_cache[user_id]
    if not db: return {"user_id": user_id, "balance": 0.0, "total_refers": 0, "total_otps": 0}
    
    doc_ref = db.collection('users').document(str(user_id))
    doc = doc_ref.get()
    if doc.exists: 
        data = doc.to_dict()
        if "total_otps" not in data: data["total_otps"] = 0
        if "banned" not in data: data["banned"] = False
        if "verified" not in data: data["verified"] = False
        if "ref_income" not in data: data["ref_income"] = float(data.get("total_refers", 0) or 0) * float(bot_settings.get("refer_reward", 0.0))
        user_cache[user_id] = data
        return data
    else:
        new_user = {"user_id": user_id, "balance": 0.0, "total_refers": 0, "total_otps": 0, "ref_income": 0.0, "banned": False, "verified": False}
        doc_ref.set(new_user)
        user_cache[user_id] = new_user
        return new_user

def update_balance(user_id, amount):
    if user_id in user_cache:
        user_cache[user_id]["balance"] = user_cache[user_id].get("balance", 0.0) + float(amount)
    if not db: return
    try:
        doc_ref = db.collection('users').document(str(user_id))
        # 🌟 No more .get() before update! Saves 1 Read Cost instantly!
        doc_ref.set({"user_id": user_id, "balance": Increment(float(amount))}, merge=True)
    except: pass

def add_referral(inviter_id, new_user_id):
    if not db.collection('users').document(str(new_user_id)).get().exists:
        get_user(new_user_id) 
        reward = bot_settings.get("refer_reward", 0.2)
        update_balance(inviter_id, reward)
        db.collection('users').document(str(inviter_id)).update({"total_refers": Increment(1), "ref_income": Increment(float(reward))})
        if inviter_id in user_cache:
            user_cache[inviter_id]["total_refers"] = user_cache[inviter_id].get("total_refers", 0) + 1
        
        # আপনার দেওয়া নতুন ডিজাইন
        ref_msg = (
            f"{PEM['gift']} <b>New Referral !</b>\n"
            f"------------------\n"
            f"🔥 <b>You Received {format_money(reward)}</b>\n"
            f"------------------\n"
            f"{PEM['user']} <b>From User ID:</b> <code>{new_user_id}</code>"
        )
        send_message(inviter_id, render_body_text(ref_msg))

# ==========================================
# UI Keyboards & Menu Builders
# ==========================================
def get_cancel_kb():
    return {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]}



# ==========================================
# COMPLETE DEPOSIT SYSTEM (ported from V8_3 reference)
# ==========================================
def _securepay_key():
    """API key saved from the bot (Deposit Management -> Api Connection)."""
    return str(bot_settings.get("securepay_api_key") or SECUREPAY_API_KEY or os.getenv("SECUREPAY_API_KEY", "")).strip()


def _public_base_url():
    """Public base URL saved from the bot (Deposit Management -> Api Connection)."""
    return str(bot_settings.get("securepay_public_base_url") or os.getenv("PUBLIC_BASE_URL", "")
               or SECUREPAY_PUBLIC_BASE_URL or "").strip().rstrip("/")


def _securepay_is_configured():
    """True when the SecurePay API key is configured."""
    return bool(_securepay_key())


def _securepay_api_request(endpoint, payload):
    """Call SecurePay BD (header API-KEY). Never log or expose the API key."""
    key = _securepay_key()
    if not key:
        raise RuntimeError("SecurePay API key is not configured.")
    response = requests.post(
        SECUREPAY_API_BASE + endpoint,
        headers={"Content-Type": "application/json", "API-KEY": key},
        json=payload, timeout=SECUREPAY_TIMEOUT
    )
    try:
        data = response.json()
    except Exception:
        response.raise_for_status()
        raise RuntimeError("Invalid response received from SecurePay.")
    if not isinstance(data, dict):
        raise RuntimeError("Invalid response received from SecurePay.")
    return data


def _securepay_create_invoice(chat_id, amount_bdt, pay_bdt=None):
    """Create a SecurePay BD hosted checkout link and persist the pending deposit."""
    if not _securepay_is_configured():
        return send_message(chat_id, render_body_text(
            f"{PEM['warn']} SecurePay API key সেট করা নেই। Admin-কে জানান (Deposit Management → Api Connection)।"
        ))
    try:
        amount = round(float(amount_bdt), 2)
        pay_amount = round(float(pay_bdt), 2) if pay_bdt else amount
        if pay_amount < amount:
            pay_amount = amount
        if amount <= 0 or pay_amount > 1000000:
            raise ValueError("Amount must be between 0 and 1,000,000.")
        ref = "SP-" + uuid.uuid4().hex[:20].upper()
        base = _public_base_url()
        if not base.startswith(("https://", "http://")):
            return send_message(chat_id, render_body_text(
                f"{PEM['warn']} Public Base URL সেট করা নেই। Admin-কে জানান।"))
        user = get_user(chat_id) or {}
        payload = {
            "amount": f"{pay_amount:.2f}",
            "currency": "BDT",
            "cus_name": str(user.get("profile_name") or "Telegram User")[:80],
            # The reference travels in the URL path too, so a webhook (which carries no metadata)
            # can be matched to the right deposit.
            "success_url": f"{base}/securepay/success/{ref}",
            "cancel_url": f"{base}/securepay/cancel/{ref}",
            "webhook_url": f"{base}/securepay/webhook/{ref}",
            "metadata": {"order_id": ref, "customer_id": str(chat_id)},
        }
        result = _securepay_api_request("/api/create", payload)
        payment_url = str(result.get("payment_url", "")).strip()
        if str(result.get("status")) not in ("1", "True", "true") or not payment_url.startswith("https://"):
            raise RuntimeError(str(result.get("message") or "SecurePay payment creation failed."))
        _deposit_defaults()
        with purchase_lock:
            next_id = max([int(x.get("id", 0)) for x in bot_settings["deposit_requests"]
                           if isinstance(x, dict)] + [0]) + 1
            record = {
                "id": next_id, "user_id": int(chat_id), "amount": amount,
                "paid_amount": pay_amount, "method": "SecurePay", "gateway_id": 0,
                "reference": ref, "val_id": ref, "invoice_id": ref, "transaction_id": "",
                "payment_url": payment_url, "status": "payment_pending",
                "created_at": datetime.now().isoformat(timespec="seconds"),
                "reviewed_at": "", "provider": "securepay"
            }
            bot_settings["deposit_requests"].append(record)
            _deposit_save()
        user_states.pop(chat_id, None)
        temp_data.pop(chat_id, None)
        return send_message(chat_id, render_body_text(
            f"{PEM['money']} <b>SECUREPAY PAYMENT INVOICE</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"🧾 Reference: <code>{html.escape(ref)}</code>\n"
            f"💰 Amount: <b>BDT {_deposit_money(pay_amount)}</b>\n"
            "পেমেন্ট সম্পন্ন করার পর Balance অটো যোগ হবে। দেরি হলে নিচের Verify Payment বাটনে চাপ দিন।\n"
            "পেমেন্ট নিশ্চিত না হওয়া পর্যন্ত Balance যোগ হবে না।"
        ), reply_markup={"inline_keyboard": [
            [{"text": "Pay Now - পেমেন্ট করুন", "url": payment_url, "style": "success"}],
            [{"text": "Verify Payment - পেমেন্ট যাচাই করুন", "callback_data": f"dep:sp_verify:{next_id}", "style": "primary"}],
            ([{"text": "কিভাবে টাকা add করবেন", "url": str(bot_settings.get("deposit_help_video_url", "")).strip(), "style": "primary"}]
             if str(bot_settings.get("deposit_help_video_url", "")).strip().startswith(("https://", "http://"))
             else [{"text": "কিভাবে টাকা add করবেন", "callback_data": "dep:help_video", "style": "primary"}]),
            [{"text": "Cancel", "callback_data": "dep:cancel", "style": "danger"}]
        ]})
    except requests.RequestException as exc:
        print(f"SecurePay create request failed: {type(exc).__name__}: {exc}")
        return send_message(chat_id, render_body_text(
            f"{PEM['no']} SecurePay-এর সাথে সংযোগ করা যায়নি। কিছুক্ষণ পর আবার চেষ্টা করুন।"
        ))
    except Exception as exc:
        print(f"SecurePay create error: {type(exc).__name__}: {exc}")
        return send_message(chat_id, render_body_text(
            f"{PEM['no']} Payment তৈরি করা যায়নি: {html.escape(str(exc)[:250])}"
        ))


def _securepay_credit_once(request, transaction_id):
    """Atomically credit the wallet once per deposit reference AND once per SecurePay transaction id."""
    uid = str(int(request.get("user_id", 0)))
    ref = str(request.get("reference") or "")
    amount = round(float(request.get("amount", 0) or 0), 2)
    tkey = "trx:" + str(transaction_id)
    if not uid or not ref or amount <= 0 or not transaction_id:
        raise ValueError("Invalid SecurePay credit data.")
    with purchase_lock, db.lock:
        collections = db.data.setdefault("collections", {})
        ledger = collections.setdefault("securepay_transactions", {})
        if ref in ledger or tkey in ledger:
            return False
        users = collections.setdefault("users", {})
        old_user = dict(users.get(uid, {}))
        old_balance = float(old_user.get("balance", 0) or 0)
        new_balance = round(old_balance + amount, 2)
        old_user.update({"user_id": int(uid), "balance": new_balance})
        users[uid] = old_user
        now_iso = datetime.now().isoformat(timespec="seconds")
        ledger[ref] = {"credited": True, "user_id": int(uid), "amount": amount,
                       "transaction_id": str(transaction_id), "credited_at": now_iso,
                       "credited_at_ts": time.time()}
        ledger[tkey] = {"credited": True, "reference": ref, "credited_at": now_iso}
        db._save_unlocked()
        if int(uid) in user_cache:
            user_cache[int(uid)].update(old_user)
        return True


def _credit_refer_manager_commission(user_id, amount, source_key):
    """Credit the assigned Refer Manager once for an approved referred-user deposit."""
    try:
        uid = int(user_id)
        invited = get_user(uid)
        inviter = int(invited.get("referred_by", 0) or 0)
        rates = bot_settings.get("refer_managers", {})
        pct = max(0.0, min(100.0, float(rates.get(str(inviter), 0) or 0)))
        commission = round(float(amount or 0) * pct / 100.0, 2)
        if not inviter or inviter == uid or commission <= 0:
            return 0.0
        ledger_key = str(source_key or "")
        if not ledger_key:
            return 0.0
        with db.lock:
            ledger = db.data.setdefault("collections", {}).setdefault("referral_commissions", {})
            if ledger_key in ledger:
                return 0.0
            users = db.data.setdefault("collections", {}).setdefault("users", {})
            manager = dict(users.get(str(inviter), {}))
            manager["user_id"] = inviter
            manager["balance"] = round(float(manager.get("balance", 0) or 0) + commission, 2)
            manager["ref_income"] = round(float(manager.get("ref_income", 0) or 0) + commission, 2)
            users[str(inviter)] = manager
            ledger[ledger_key] = {
                "inviter": inviter, "referred_user": uid, "amount": float(amount),
                "commission": commission, "percent": pct,
                "created_at": datetime.now().isoformat(timespec="seconds")
            }
            db._save_unlocked()
        cached = user_cache.get(inviter)
        if cached is not None:
            cached.update(manager)
        send_message(inviter, render_body_text(
            f"{PEM['gift']} <b>DEPOSIT REFERRAL COMMISSION</b>\n"
            f"Commission: <b>{_deposit_money(commission)} ৳</b>\n"
            f"New Balance: <b>{_deposit_money(manager['balance'])} ৳</b>"
        ))
        return commission
    except Exception as exc:
        print(f"Refer manager commission warning: {exc}")
        return 0.0


def _securepay_find_request(ref=None, rid=None):
    _deposit_defaults()
    for x in bot_settings["deposit_requests"]:
        if not isinstance(x, dict) or x.get("provider") != "securepay":
            continue
        if ref and str(x.get("reference", "")) == str(ref):
            return x
        if rid is not None and int(x.get("id", 0)) == int(rid):
            return x
    return None


def _securepay_settle(transaction_id, request=None, trusted_ref=False):
    """Verify a transaction with SecurePay (server-side) and credit the wallet once.
    Returns (state, result). state: credited | already | pending | failed | amount | mismatch | unknown | invalid.
    trusted_ref=True when the deposit was identified by our own URL path (success/webhook link);
    False when the user typed the id, in which case SecurePay's metadata.order_id must match."""
    tid = str(transaction_id or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9_\-]{4,80}", tid):
        return "invalid", {}
    result = _securepay_api_request("/api/verify", {"transaction_id": tid})
    status = str(result.get("status", "")).upper()
    meta = result.get("metadata") if isinstance(result.get("metadata"), dict) else {}
    meta_ref = str(meta.get("order_id") or "").strip()
    with purchase_lock:
        if request is None and meta_ref:
            request = _securepay_find_request(ref=meta_ref)
        if request is None:
            return "unknown", result
        ref = str(request.get("reference", ""))
        if meta_ref and meta_ref != ref:
            return "mismatch", result
        if not meta_ref and not trusted_ref:
            return "mismatch", result
        if request.get("status") == "completed":
            return "already", result
        if not request.get("transaction_id") and status in ("COMPLETED", "PENDING"):
            request["transaction_id"] = tid
            _deposit_save()
    if status == "COMPLETED":
        try:
            paid = round(float(result.get("amount", 0)), 2)
        except (TypeError, ValueError):
            paid = 0.0
        expected = round(float(request.get("amount", 0) or 0), 2)
        if paid + 0.01 < expected:          # never credit less-than-ordered payments
            return "amount", result
        credited = _securepay_credit_once(request, tid)
        if not credited:
            with purchase_lock, db.lock:
                _done = ref in db.data.get("collections", {}).get("securepay_transactions", {})
            if not _done:       # this transaction id was already used for a different deposit
                return "mismatch", result
        with purchase_lock:
            request["status"] = "completed"
            request["transaction_id"] = tid
            request["payment_method"] = str(result.get("payment_method", ""))[:40]
            request["reviewed_at"] = datetime.now().isoformat(timespec="seconds")
            request["credit_applied"] = True
            _deposit_save()
        if credited:
            uid = int(request.get("user_id", 0))
            rid = int(request.get("id", 0))
            balance = get_user(uid).get("balance", 0)
            send_message(uid, render_body_text(
                f"{PEM['ok']} <b>PAYMENT SUCCESSFUL</b>\n"
                f"Amount: <b>BDT {_deposit_money(request['amount'])}</b>\n"
                f"Payment Method: <b>{html.escape(str(result.get('payment_method', 'N/A')))}</b>\n"
                f"Transaction: <code>{html.escape(tid)}</code>\n"
                f"New Balance: <b>BDT {_deposit_money(balance)}</b>"
            ))
            _credit_refer_manager_commission(uid, request.get("amount", 0), "securepay:" + ref)
            _activity_group_notify(
                f"{PEM['money']} <b>DEPOSIT APPROVED</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"{PEM['pin']} <b>User ID:</b> <code>{uid}</code>\n"
                f"{PEM['gift']} <b>Amount:</b> <b>{_deposit_money(request.get('amount', 0))} BDT</b>\n"
                f"{PEM['file']} <b>Gateway:</b> SecurePay (Auto Payment)\n"
                f"{PEM['msg']} <b>Trx ID:</b> <code>{html.escape(tid[:100])}</code>\n"
                f"{PEM['ok']} <b>Request:</b> <code>DEP_{rid:04d}</code>"
            )
            return "credited", result
        return "already", result
    if status == "PENDING":
        return "pending", result
    return "failed", result


def _securepay_reply_for_state(chat_id, state):
    msgs = {
        "already": f"{PEM['ok']} এই পেমেন্টের Balance আগেই যোগ করা হয়েছে।",
        "pending": "⏳ পেমেন্ট এখনো Pending। কিছুক্ষণ পর আবার Verify করুন।",
        "failed": "❌ SecurePay এই পেমেন্ট Completed দেখাচ্ছে না। পেমেন্ট না হয়ে থাকলে নতুন Deposit তৈরি করুন।",
        "amount": "❌ পেমেন্টের পরিমাণ অর্ডারের চেয়ে কম। Support-এ যোগাযোগ করুন।",
        "mismatch": "❌ এই Transaction আপনার এই Deposit-এর সাথে মেলেনি।",
        "unknown": "❌ এই Transaction কোনো Deposit-এর সাথে পাওয়া যায়নি।",
        "invalid": "❌ সঠিক Transaction ID দিন (যেমন OVKPXW165414)।",
    }
    if state in msgs:
        return send_message(chat_id, render_body_text(msgs[state]))
    return None


def _securepay_verify_deposit(chat_id, deposit_id):
    try:
        rid = int(deposit_id)
    except (TypeError, ValueError):
        return send_message(chat_id, "Invalid SecurePay deposit reference.")
    with purchase_lock:
        request = _securepay_find_request(rid=rid)
        if not request or int(request.get("user_id", 0)) != int(chat_id):
            return send_message(chat_id, "এই Deposit আপনার অ্যাকাউন্টে পাওয়া যায়নি।")
        if request.get("status") == "completed":
            return send_message(chat_id, render_body_text(
                f"{PEM['ok']} এই পেমেন্টের Balance আগেই যোগ করা হয়েছে।"))
        tid = str(request.get("transaction_id") or "").strip()
    if not tid:
        # The success redirect / webhook has not reached the bot yet: let the user send the id.
        user_states[chat_id] = "securepay_wait_trx"
        temp_data[chat_id] = {"sp_deposit_id": rid}
        return send_message(chat_id, render_body_text(
            f"{PEM['warn']} <b>এখনো পেমেন্টের তথ্য পাওয়া যায়নি।</b>\n"
            "পেমেন্ট করে থাকলে SecurePay-এর <b>Transaction ID</b> (যেমন <code>OVKPXW165414</code>) পাঠান, "
            "অথবা কিছুক্ষণ পর আবার Verify চাপুন।"), reply_markup=get_cancel_kb())
    try:
        state, _res = _securepay_settle(tid, request, trusted_ref=True)
        if state != "credited":
            _securepay_reply_for_state(chat_id, state)
    except requests.RequestException as exc:
        print(f"SecurePay verify request failed: {type(exc).__name__}: {exc}")
        send_message(chat_id, "SecurePay verification server-এ সংযোগ করা যায়নি। পরে আবার চেষ্টা করুন।")
    except Exception as exc:
        print(f"SecurePay verification error: {type(exc).__name__}: {exc}")
        send_message(chat_id, f"Payment verify করা যায়নি: {html.escape(str(exc)[:200])}")


def _securepay_manual_trx(chat_id, text):
    """User typed a SecurePay Transaction ID after pressing Verify Payment."""
    info = temp_data.get(chat_id, {}) or {}
    try:
        rid = int(info.get("sp_deposit_id"))
    except (TypeError, ValueError):
        user_states.pop(chat_id, None)
        return send_message(chat_id, "Session expired. আবার Deposit করুন।")
    with purchase_lock:
        request = _securepay_find_request(rid=rid)
        if not request or int(request.get("user_id", 0)) != int(chat_id):
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            return send_message(chat_id, "এই Deposit আপনার অ্যাকাউন্টে পাওয়া যায়নি।")
    try:
        state, _res = _securepay_settle(text.strip(), request, trusted_ref=False)
    except requests.RequestException:
        return send_message(chat_id, "SecurePay verification server-এ সংযোগ করা যায়নি। পরে আবার চেষ্টা করুন।")
    except Exception as exc:
        print(f"SecurePay manual verify error: {type(exc).__name__}: {exc}")
        return send_message(chat_id, "Payment verify করা যায়নি। পরে আবার চেষ্টা করুন।")
    if state == "invalid":
        return _securepay_reply_for_state(chat_id, state)   # keep the state: let the user retry
    user_states.pop(chat_id, None)
    temp_data.pop(chat_id, None)
    if state != "credited":
        _securepay_reply_for_state(chat_id, state)


def _securepay_handle_callback(ref, payload, query):
    """Webhook / success redirect. It is only a notification: the amount is always re-verified with the API."""
    def pick(*names):
        for n in names:
            v = payload.get(n) if isinstance(payload, dict) else None
            if v:
                return str(v).strip()
            q = (query.get(n) or [""])[0]
            if q:
                return str(q).strip()
        return ""
    tid = pick("transactionId", "transaction_id")
    if not tid:
        return 400, b"missing transaction id"
    request = None
    if ref:
        with purchase_lock:
            request = _securepay_find_request(ref=ref)
        if not request:
            return 404, b"deposit not found"
    try:
        _securepay_settle(tid, request, trusted_ref=bool(ref))
    except Exception as exc:
        print(f"SecurePay callback error: {type(exc).__name__}: {exc}")
    return 200, b"callback received; verification requested"


def _api_find_user(api_key):
    key = str(api_key or "").strip()
    if not key:
        return None, None
    try:
        for doc in db.collection("users").select(["api_key", "api_enabled", "balance", "username", "profile_name", "api_orders"]).stream():
            data = doc.to_dict()
            if data.get("api_enabled", True) and secrets.compare_digest(str(data.get("api_key", "")), key):
                return int(doc.id), data
    except Exception as exc:
        print(f"API authentication lookup error: {type(exc).__name__}")
    return None, None


def _api_stock_snapshot(service=None, country=None):
    result = []
    with purchase_lock:
        for batch_id, batch in number_batches.items():
            if service and str(batch.get("service", "")) != str(service):
                continue
            if country and str(batch.get("country", "")) != str(country):
                continue
            price = float(get_effective_batch_price(batch) or 0)
            available = [n for n in batch.get("numbers", [])
                         if isinstance(n, dict) and n.get("url") and not n.get("used_by") and not n.get("shares")]
            for item in available:
                result.append({"batch_id": str(batch_id), "service": str(batch.get("service", "")),
                               "country": str(batch.get("country", "")), "price": price,
                               "currency": str(bot_settings.get("currency_mode", "BDT")),
                               "number": str(item.get("num", ""))})
    result.sort(key=lambda x: (x["service"].lower(), x["country"].lower(), x["price"]))
    return result


def _api_catalog_snapshot():
    """Return the enabled number, proxy and VPN products with prices and stock."""
    products = []
    grouped = {}
    for row in _api_stock_snapshot():
        key = (row["service"], row["country"])
        item = grouped.setdefault(key, {
            "product_type": "number", "service": row["service"], "country": row["country"],
            "price_min": row["price"], "price_max": row["price"], "available": 0,
            "currency": row["currency"], "buy_enabled": True
        })
        item["price_min"] = min(item["price_min"], row["price"])
        item["price_max"] = max(item["price_max"], row["price"])
        item["available"] += 1
    products.extend(grouped.values())

    try:
        for item in _gshop_catalog(force=False):
            category = _gshop_guess_cat(item)
            if category not in ("proxy", "vpn") or not _gshop_is_enabled(item):
                continue
            price = item.get("price")
            if price is None or float(price) <= 0:
                continue
            products.append({
                "product_type": category,
                "product_id": str(item.get("id") or ""),
                "name": str(item.get("name") or ""),
                "plan": str(item.get("plan") or ""),
                "price": round(_gshop_final_price(price), 2),
                "provider_price": float(price),
                "available": item.get("stock"),
                "currency": str(bot_settings.get("currency_mode", "BDT")),
                "buy_enabled": bool(item.get("id") and item.get("plan"))
            })
    except Exception as exc:
        print(f"API proxy/VPN catalog warning: {type(exc).__name__}")
    return products


def _api_save_order(uid, order):
    current = get_user(uid)
    orders = current.get("api_orders", []) if isinstance(current.get("api_orders"), list) else []
    orders = [x for x in orders if str(x.get("order_id")) != str(order.get("order_id"))]
    orders.append(order)
    orders = orders[-100:]
    current["api_orders"] = orders
    db.collection("users").document(str(uid)).set({"api_orders": orders}, merge=True)
    user_cache[int(uid)] = current
    return order


def _api_buy_gshop(handler, uid, payload):
    """Buy an enabled Proxy/VPN product against the API owner's Main Bot wallet."""
    try:
        qty = int(payload.get("quantity", payload.get("qty", 1)))
    except (TypeError, ValueError):
        handler._json(400, {"ok": False, "error": "invalid_quantity"})
        return
    product_type = str(payload.get("product_type") or payload.get("category") or payload.get("type") or "").lower()
    if product_type not in ("proxy", "vpn") or qty < 1 or qty > 100:
        handler._json(400, {"ok": False, "error": "invalid_product_request",
                            "message": "product_type must be proxy or vpn; quantity must be 1..100."})
        return
    product_id = str(payload.get("product_id") or "").strip()
    plan = str(payload.get("plan") or payload.get("data") or "").strip()
    if not product_id or not plan:
        handler._json(400, {"ok": False, "error": "missing_product_id_or_plan"})
        return

    try:
        catalog = _gshop_catalog(force=True)
    except Exception as exc:
        handler._json(503, {"ok": False, "error": "catalog_unavailable", "message": str(exc)[:160]})
        return
    item = next((x for x in catalog
                 if str(x.get("id") or "") == product_id
                 and str(x.get("plan") or "") == plan
                 and _gshop_guess_cat(x) == product_type), None)
    if not item:
        handler._json(404, {"ok": False, "error": "product_not_found"})
        return
    if not _gshop_is_enabled(item):
        handler._json(403, {"ok": False, "error": "product_disabled"})
        return
    provider_price = float(item.get("price") or 0)
    if provider_price <= 0:
        handler._json(400, {"ok": False, "error": "invalid_product_price"})
        return
    total = round(_gshop_final_price(provider_price) * qty, 2)
    stock = item.get("stock")
    try:
        if stock is not None and int(float(stock)) < qty:
            handler._json(409, {"ok": False, "error": "insufficient_stock", "available": int(float(stock))})
            return
    except (TypeError, ValueError):
        pass

    with purchase_lock:
        current = get_user(uid)
        balance = float(current.get("balance", 0) or 0)
        if balance + 1e-9 < total:
            handler._json(402, {"ok": False, "error": "insufficient_balance",
                                "balance": balance, "required": total})
            return
        update_balance(uid, -total)

    try:
        result = _gshop_request("buy_proxy", "POST", {
            "product_id": item["id"], "data": item["plan"], "qty": qty
        })
    except Exception as exc:
        update_balance(uid, total)
        handler._json(502, {"ok": False, "error": "provider_purchase_failed",
                            "message": str(exc)[:200], "refunded": True})
        return

    if not isinstance(result, dict):
        result = {}
    order_id = _gshop_text(result, ("order_id", "id"), uuid.uuid4().hex[:16])
    ctx = {"cat": _gshop_cat_label(item), "name": item["name"], "plan": item["plan"],
           "qty": qty, "charged": total}
    delivered = result.get("items") if isinstance(result.get("items"), list) else []
    download_url = result.get("download_url")
    state = "completed" if delivered or download_url else "pending"
    order = {
        "order_id": str(order_id), "product_type": product_type,
        "product_id": product_id, "name": item["name"], "plan": item["plan"],
        "quantity": qty, "total": total, "currency": str(bot_settings.get("currency_mode", "BDT")),
        "status": state, "created_at": datetime.now().isoformat(timespec="seconds"),
        "created_ts": time.time(), "items": delivered, "download_url": download_url or ""
    }
    _api_save_order(uid, order)

    if state == "pending":
        bot_settings.setdefault("gshop_orders", {})[str(order_id)] = {
            "api_user_id": int(uid), "cat": ctx["cat"], "name": ctx["name"], "plan": ctx["plan"],
            "qty": qty, "charged": total, "provider_amount": provider_price * qty, "created": time.time()
        }
        save_db()
    else:
        save_db()
    handler._json(200, {"ok": True, "order": order,
                        "balance": round(balance - total, 2),
                        "message": "Order accepted; check /api/v1/orders/{order_id} for delivery/refund updates."})


def _api_activity(uid, user):
    rows = []
    orders = user.get("api_orders", []) if isinstance(user.get("api_orders"), list) else []
    for order in orders:
        rows.append({"type": "purchase", **order})
    ledger = db.data.get("collections", {}).get("securepay_transactions", {})
    for key, item in ledger.items():
        if str(key).startswith("trx:") or not isinstance(item, dict):
            continue
        if str(item.get("user_id")) == str(uid) and item.get("credited"):
            rows.append({
                "type": "deposit", "reference": str(key), "amount": float(item.get("amount", 0) or 0),
                "status": "credited", "created_at": item.get("credited_at", "")
            })
    rows.sort(key=lambda x: str(x.get("created_at", "")), reverse=True)
    return rows[-200:]


API_DOCUMENTATION = """NUMBER STOCK API v1 - INTEGRATION GUIDE
========================================

WHAT THIS API DOES
------------------
This API lets you connect your own Telegram sub-bot, website or application
with the Main Bot's uploaded number stock and admin-enabled Proxy/VPN catalog.
It also exposes your API account's deposit and purchase activity.

IMPORTANT BILLING RULE
----------------------
Every successful API purchase is charged to the API KEY OWNER'S wallet in the
Main Bot. Your sub-bot does not need its own wallet or payment gateway. Keep
sufficient balance in your Main Bot account before placing orders.

Only manually uploaded/local stock is available. Live provider stock is NOT
included. The stock endpoint shows available quantities and prices, but does
not reveal the actual phone numbers. Actual numbers are returned only after a
successful purchase.

1. CONNECTION DETAILS
---------------------
API Base URL: __API_BASE_URL__
API Version: v1
Data format: JSON
Character encoding: UTF-8

Authentication:
Send the API key in either of these headers:

X-API-Key: YOUR_API_KEY

OR

Authorization: Bearer YOUR_API_KEY

Use the API key shown separately by the Main Bot. Never publish it in a public
repository, frontend JavaScript, screenshots, groups or shared source code.
If it is exposed, use Regenerate API Key in the Main Bot. The old key will stop
working immediately.

2. ENDPOINTS
------------
All endpoints below need the API key header, except the guide endpoint (H).

A) CHECK ACCOUNT / BALANCE
GET /api/v1/me

Example response:
{
  "ok": true,
  "user_id": "123456789",
  "balance": 250.0,
  "currency": "BDT"
}

B) LIST AVAILABLE UPLOADED STOCK
GET /api/v1/stock
Optional query parameters:
  service = service name, for example Facebook
  country = country name, for example Bangladesh

Examples:
  GET /api/v1/stock
  GET /api/v1/stock?service=Facebook
  GET /api/v1/stock?service=Facebook&country=Bangladesh

Example response:
{
  "ok": true,
  "source": "uploaded_stock",
  "stock": [
    {
      "service": "Facebook",
      "country": "Bangladesh",
      "price_min": 5.0,
      "price_max": 5.0,
      "available": 20,
      "currency": "BDT"
    }
  ]
}

The stock response contains service, country, price range, available count and
currency. It does not expose phone numbers before purchase.

C) LIST ALL ENABLED PRODUCTS
GET /api/v1/catalog
Returns uploaded number products plus admin-enabled Proxy/VPN products.
Each Proxy/VPN item includes product_type, product_id, name, plan, price,
availability and buy_enabled. Products disabled by the Main Bot admin are
not returned as buyable products.

D) BUY NUMBER(S)
POST /api/v1/buy
Content-Type: application/json

JSON request body:
{
  "quantity": 2,
  "service": "Facebook",
  "country": "Bangladesh"
}

Fields:
  quantity - number of items to buy; integer from 1 to 100 (default 1)
  service  - exact service name returned by the stock endpoint
  country  - exact country name returned by the stock endpoint

Example success response:
{
  "ok": true,
  "order": {
    "order_id": "a1b2c3d4e5f67890",
    "service": "Facebook",
    "country": "Bangladesh",
    "quantity": 2,
    "total": 10.0,
    "currency": "BDT",
    "status": "completed",
    "created_at": "2026-01-01T12:00:00",
    "numbers": [
      {"number": "+8801XXXXXXXXX", "url": "https://example.com/delivery/1", "price": 5.0},
      {"number": "+8801YYYYYYYYY", "url": "https://example.com/delivery/2", "price": 5.0}
    ]
  },
  "balance": 240.0
}

The values above are examples only. The real response contains the actual
purchased numbers and delivery URLs. The Main Bot deducts the total purchase
cost from the API owner's balance and removes the purchased items from stock.
Stock selection and wallet deduction are performed together under the bot's
purchase lock to prevent two buyers from taking the same stock item.

E) BUY PROXY / VPN
POST /api/v1/buy
{
  "product_type": "proxy",
  "product_id": "PRODUCT_ID_FROM_CATALOG",
  "plan": "PLAN_FROM_CATALOG",
  "quantity": 1
}
Use product_type "vpn" for VPN products. Take product_id and plan from the
catalog endpoint. Provider-confirmed refunds are credited automatically.

F) LIST / CHECK ORDERS
GET /api/v1/orders            - your latest 100 orders (number, Proxy and VPN)
GET /api/v1/orders/{order_id} - one order; use the order_id from the buy response

Order statuses include pending, completed, refunded and partially_refunded.

Example:
  GET /api/v1/orders/a1b2c3d4e5f67890

Example response:
{
  "ok": true,
  "order": {
    "order_id": "a1b2c3d4e5f67890",
    "service": "Facebook",
    "country": "Bangladesh",
    "quantity": 2,
    "total": 10.0,
    "currency": "BDT",
    "status": "completed",
    "numbers": []
  }
}

G) READ ACCOUNT ACTIVITY
GET /api/v1/activity
Returns this API owner's deposit and purchase activity.

H) READ THIS GUIDE
GET /api/v1/docs
No API key needed. Returns this guide as plain text.

I) READ THE OTP / MESSAGE OF A PURCHASED NUMBER
Every purchased number comes with a delivery "url". Open it with a plain GET
request (no API key needed):
  - When a message has arrived the text starts with "yes" followed by the
    message, for example:  yes Your verification code is 123456
  - Any other text (for example one starting with "no") means that no message
    has arrived yet.
Poll the url every 5-10 seconds until it starts with "yes".

3. HTTP STATUS / ERROR CODES
----------------------------
200 - Request successful.
400 - Invalid request or invalid quantity/service/country.
401 - Missing or invalid API key.
402 - Insufficient Main Bot wallet balance. Response includes balance and
      required amount when available.
403 - Product is disabled for purchase.
404 - Endpoint, product or order not found.
405 - HTTP method not allowed.
502 - Product provider rejected or failed the purchase (Main Bot wallet is refunded).
409 - Insufficient uploaded stock. Response includes available quantity.

Errors are JSON and normally include:
  {"ok": false, "error": "error_code"}

Your sub-bot should check the HTTP status and the JSON "ok" field before
showing a purchase as successful. Do not deliver a number to a customer unless
the API returns ok=true.

4. PYTHON EXAMPLE - BUILD A SIMPLE SUB-BOT BACKEND
-------------------------------------------------
Install dependency:
  pip install requests

Example client code:

import requests

API_BASE = "__API_BASE_URL__"
API_KEY = "PASTE_YOUR_API_KEY_HERE"
HEADERS = {
    "X-API-Key": API_KEY,
    "Content-Type": "application/json",
}

# Check wallet
r = requests.get(API_BASE + "/api/v1/me", headers=HEADERS, timeout=20)
print(r.status_code, r.json())

# Show uploaded stock
r = requests.get(
    API_BASE + "/api/v1/stock",
    headers=HEADERS,
    params={"service": "Facebook", "country": "Bangladesh"},
    timeout=20,
)
stock_result = r.json()
print(stock_result)

# Buy two numbers (this deducts the Main Bot API owner's balance)
r = requests.post(
    API_BASE + "/api/v1/buy",
    headers=HEADERS,
    json={"quantity": 2, "service": "Facebook", "country": "Bangladesh"},
    timeout=30,
)
result = r.json()
if r.status_code == 200 and result.get("ok"):
    order = result["order"]
    print("Order ID:", order["order_id"])
    print("Remaining balance:", result.get("balance"))
    for item in order.get("numbers", []):
        print("Number:", item.get("number"))
        print("Delivery URL:", item.get("url"))
else:
    print("Purchase failed:", result)

# Check order later
# order_id = order["order_id"]
# r = requests.get(
#     API_BASE + "/api/v1/orders/" + order_id,
#     headers=HEADERS,
#     timeout=20,
# )
# print(r.json())

5. HOW TO CONNECT A TELEGRAM SUB-BOT
------------------------------------
1) Create your own Telegram bot using BotFather.
2) Add a backend (Python is shown above) to your sub-bot.
3) Keep the Main Bot API key on the backend/server only.
4) When a customer opens the number menu, call GET /api/v1/stock and show the
   returned service, country, price and available quantity.
5) When the customer confirms an order, call POST /api/v1/buy.
6) If and only if the response is successful, deliver the returned number and
   delivery URL to that customer in your sub-bot.
7) Save the order_id and use GET /api/v1/orders/{order_id} to retrieve it later.
8) Display the remaining Main Bot balance returned by the buy endpoint.

The Main Bot API does not create or host your sub-bot. You build and host your
own sub-bot; this API supplies uploaded number stock and processes purchases.

6. IMPORTANT NOTES
------------------
- Exact service and country names should be taken from GET /api/v1/stock.
- quantity must be between 1 and 100.
- A purchase can fail if stock was sold by another buyer moments earlier.
- A purchase can fail if the Main Bot wallet does not have enough balance.
- Never assume a purchase succeeded from the request alone; inspect the JSON
  response and HTTP status.
- Never expose the API key to customers or place it in client-side code.
- Only uploaded/local stock is supported by this API; live provider stock is
  not part of this API.

END OF API GUIDE
"""


def build_api_documentation(api_base):
    return API_DOCUMENTATION.replace("__API_BASE_URL__", str(api_base).rstrip("/"))



class _PaymentWebhookHandler(BaseHTTPRequestHandler):
    def _json(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _api_auth(self):
        key = self.headers.get("X-API-Key", "").strip()
        auth = self.headers.get("Authorization", "").strip()
        if not key and auth.lower().startswith("bearer "):
            key = auth[7:].strip()
        return _api_find_user(key)

    def _api_get(self, path, query):
        if path == "/api/v1/docs":
            api_base = _public_base_url()
            body = build_api_documentation(api_base).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        uid, user = self._api_auth()
        if uid is None:
            self._json(401, {"ok": False, "error": "unauthorized", "message": "A valid API key is required."}); return
        if path == "/api/v1/me":
            self._json(200, {"ok": True, "user_id": uid, "balance": float(user.get("balance", 0) or 0),
                             "currency": str(bot_settings.get("currency_mode", "BDT"))}); return
        if path == "/api/v1/catalog":
            self._json(200, {"ok": True, "products": _api_catalog_snapshot(),
                             "currency": str(bot_settings.get("currency_mode", "BDT"))}); return
        if path == "/api/v1/activity":
            self._json(200, {"ok": True, "activity": _api_activity(uid, user)}); return
        if path == "/api/v1/orders":
            orders = user.get("api_orders", []) if isinstance(user.get("api_orders", []), list) else []
            self._json(200, {"ok": True, "orders": list(reversed(orders[-100:]))}); return
        if path == "/api/v1/stock":
            service = (query.get("service") or [None])[0]
            country = (query.get("country") or [None])[0]
            stock = _api_stock_snapshot(service, country)
            groups = {}
            for item in stock:
                k = (item["service"], item["country"])
                row = groups.setdefault(k, {"service": k[0], "country": k[1], "price_min": item["price"],
                                            "price_max": item["price"], "available": 0, "currency": item["currency"]})
                row["price_min"] = min(row["price_min"], item["price"])
                row["price_max"] = max(row["price_max"], item["price"])
                row["available"] += 1
            self._json(200, {"ok": True, "source": "uploaded_stock", "stock": list(groups.values())}); return
        if path.startswith("/api/v1/orders/"):
            order_id = path.rsplit("/", 1)[-1]
            orders = user.get("api_orders", []) if isinstance(user.get("api_orders", []), list) else []
            order = next((x for x in orders if str(x.get("order_id")) == order_id), None)
            if not order:
                self._json(404, {"ok": False, "error": "order_not_found"}); return
            self._json(200, {"ok": True, "order": order}); return
        self._json(404, {"ok": False, "error": "not_found"})

    def _api_buy(self, payload):
        global total_assigned_stats
        uid, user = self._api_auth()
        if uid is None:
            self._json(401, {"ok": False, "error": "unauthorized"}); return
        requested_type = str(payload.get("product_type") or payload.get("category") or payload.get("type") or "").lower()
        if requested_type in ("proxy", "vpn"):
            return _api_buy_gshop(self, uid, payload)
        try:
            qty = int(payload.get("quantity", 1))
        except (TypeError, ValueError):
            self._json(400, {"ok": False, "error": "invalid_quantity"}); return
        service, country = str(payload.get("service", "")).strip(), str(payload.get("country", "")).strip()
        if qty < 1 or qty > 100 or not service or not country:
            self._json(400, {"ok": False, "error": "invalid_request", "message": "quantity 1..100, service and country are required."}); return
        with purchase_lock:
            # Re-read the user wallet while holding the same lock used by bot purchases.
            current_user = get_user(uid)
            candidates = []
            for batch_id, batch in number_batches.items():
                if str(batch.get("service", "")) != service or str(batch.get("country", "")) != country:
                    continue
                price = float(get_effective_batch_price(batch) or 0)
                for item in batch.get("numbers", []):
                    if isinstance(item, dict) and item.get("url") and not item.get("used_by") and not item.get("shares"):
                        candidates.append((price, str(batch_id), item))
            # Deduplicate stock exactly as the Telegram Bulk Buy flow does.
            unique, seen = [], set()
            for candidate in candidates:
                nkey = str(candidate[2].get("num", "")).strip()
                if nkey and nkey not in seen:
                    seen.add(nkey); unique.append(candidate)
            unique.sort(key=lambda x: x[0])
            if len(unique) < qty:
                self._json(409, {"ok": False, "error": "insufficient_stock", "available": len(unique)}); return
            selected = unique[:qty]
            total = round(sum(x[0] for x in selected), 2)
            balance = float(current_user.get("balance", 0) or 0)
            if balance + 1e-9 < total:
                self._json(402, {"ok": False, "error": "insufficient_balance", "balance": balance, "required": total}); return
            # Remove selected items before saving, then debit wallet under the shared lock.
            selected_numbers = {str(x[2].get("num", "")).strip() for x in selected}
            purchased = []
            for price, batch_id, item in selected:
                purchased.append({"number": str(item.get("num", "")), "url": str(item.get("url", "")), "price": price})
            for batch in number_batches.values():
                batch["numbers"] = [n for n in batch.get("numbers", [])
                                    if str(n.get("num", "")).strip() not in selected_numbers]
            update_balance(uid, -total)
            total_assigned_stats += qty
            order_id = uuid.uuid4().hex[:16]
            order = {"order_id": order_id, "service": service, "country": country, "quantity": qty,
                     "total": total, "currency": str(bot_settings.get("currency_mode", "BDT")),
                     "status": "completed", "created_at": datetime.now().isoformat(timespec="seconds"),
                     "created_ts": time.time(), "product_type": "number", "numbers": purchased}
            doc = db.collection("users").document(str(uid))
            doc.set({"api_orders": (current_user.get("api_orders", [])[-99:] + [order])}, merge=True)
            current_user["api_orders"] = current_user.get("api_orders", [])[-99:] + [order]
            user_cache[uid] = current_user
            save_db()
        try:
            _activity_group_notify(
                f"{PEM['phone']} <b>API NUMBER PURCHASED</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"{PEM['pin']} <b>User ID:</b> <code>{mask_activity_user_id(uid)}</code>\n"
                f"{PEM['world']} <b>Country:</b> {html.escape(country)}\n"
                f"{PEM['msg']} <b>Service:</b> {html.escape(service)}\n"
                f"{PEM['phone']} <b>Quantity:</b> <b>{qty}</b>\n"
                f"{PEM['money']} <b>Total Cost:</b> <b>{format_money(total)}</b>"
            )
        except Exception:
            pass
        self._json(200, {"ok": True, "order": order, "balance": round(balance-total, 2)})

    def do_PUT(self):
        self._json(405, {"ok": False, "error": "method_not_allowed"})

    def do_DELETE(self):
        self._json(405, {"ok": False, "error": "method_not_allowed"})

    def _send_page(self, code, title, message):
        body = (
            "<!doctype html><html><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(title)}</title></head>"
            "<body style='font-family:Arial,sans-serif;background:#f5f7fb;padding:32px'>"
            "<main style='max-width:520px;margin:8vh auto;background:white;padding:28px;"
            "border-radius:14px;box-shadow:0 4px 24px #0001'>"
            f"<h2>{html.escape(title)}</h2><p>{html.escape(message)}</p>"
            "<p>You can return to Telegram and use Verify Payment if needed.</p>"
            "</main></body></html>"
        ).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _process_callback(self, payload, query, ref=""):
        return _securepay_handle_callback(ref, payload, query)

    def do_POST(self):
        path = urlparse(self.path).path
        try:
            length = min(int(self.headers.get("Content-Length", "0") or 0), 65536)
            raw = self.rfile.read(length).decode("utf-8", "replace") if length else "{}"
            if raw.strip().startswith("{"):
                payload = json.loads(raw)
            else:
                payload = {k: v[0] for k, v in parse_qs(raw).items()} if raw.strip() else {}
            if path == "/api/v1/buy":
                self._api_buy(payload if isinstance(payload, dict) else {})
                return
            if not (path == "/securepay/webhook" or path.startswith("/securepay/webhook/")):
                self.send_response(404); self.end_headers(); return
            query = parse_qs(urlparse(self.path).query)
            code, body = self._process_callback(payload if isinstance(payload, dict) else {}, query,
                                                path.rsplit("/", 1)[-1] if path != "/securepay/webhook" else "")
            self.send_response(code)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
        except Exception as exc:
            if path.startswith("/api/v1/"):
                print(f"Number API POST error: {type(exc).__name__}: {exc}")
                self._json(500, {"ok": False, "error": "internal_error"})
            else:
                print(f"SecurePay webhook processing error: {type(exc).__name__}: {exc}")
                self.send_response(500); self.end_headers(); self.wfile.write(b"error")

    def do_GET(self):
        path = urlparse(self.path).path
        query = parse_qs(urlparse(self.path).query)
        if path.startswith("/api/v1/"):
            try: self._api_get(path, query)
            except Exception as exc:
                print(f"Number API GET error: {type(exc).__name__}: {exc}")
                self._json(500, {"ok": False, "error": "internal_error"})
            return
        if path == "/securepay/webhook" or path.startswith("/securepay/webhook/"):
            try:
                code, body = self._process_callback({}, query, path.rsplit("/", 1)[-1] if path != "/securepay/webhook" else "")
                self.send_response(code)
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.end_headers()
                self.wfile.write(body)
            except Exception as exc:
                print(f"SecurePay GET webhook processing error: {type(exc).__name__}: {exc}")
                self.send_response(500); self.end_headers(); self.wfile.write(b"error")
        elif path.startswith("/securepay/success"):
            ref = path.rsplit("/", 1)[-1] if path != "/securepay/success" else ""
            if ref:
                # Verify in the background so the customer's page loads instantly.
                threading.Thread(target=_securepay_handle_callback, args=(ref, {}, query), daemon=True).start()
            self._send_page(200, "Payment received", "SecurePay has redirected you back. Your balance is added automatically after server verification. You can return to the bot.")
        elif path.startswith("/securepay/cancel"):
            self._send_page(200, "Payment cancelled", "The payment page was cancelled or closed. No balance was added.")
        else:
            self.send_response(404); self.end_headers()

    def log_message(self, fmt, *args):
        return


def _start_payment_webhook_server():
    port = os.getenv("PORT", "").strip()
    if not port:
        return
    try:
        server = ThreadingHTTPServer(("0.0.0.0", int(port)), _PaymentWebhookHandler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        print(f"Payment webhook listener started on port {port}")
    except Exception as exc:
        print(f"Payment webhook listener could not start: {type(exc).__name__}: {exc}")


def _deposit_defaults():
    bot_settings.setdefault("deposit_gateways", [])
    bot_settings.setdefault("deposit_requests", [])
    bot_settings.setdefault("usd_to_bdt_rate", 125.0)
    bot_settings.setdefault("currency_mode", "BDT")
    bot_settings.setdefault("maintenance_mode", False)
    bot_settings.setdefault("maintenance_description", "The bot is currently under maintenance. Please try again later.")
    bot_settings.setdefault("deposit_referral_percent", 5.0)
    bot_settings.setdefault("deposit_help_video_url", "")
    bot_settings.setdefault("securepay_api_key", "")
    bot_settings.setdefault("securepay_public_base_url", "")
    bot_settings.setdefault("activity_group_id", "")
    # Normalize malformed legacy values without discarding valid saved records.
    if not isinstance(bot_settings.get("deposit_gateways"), list):
        bot_settings["deposit_gateways"] = []
    if not isinstance(bot_settings.get("deposit_requests"), list):
        bot_settings["deposit_requests"] = []


def _deposit_save():
    _deposit_defaults()
    save_db()


def get_currency_mode():
    mode = str(bot_settings.get("currency_mode", "BDT")).upper()
    return mode if mode in ("BDT", "USD") else "BDT"

def currency_rate():
    try:
        return max(0.000001, float(bot_settings.get("usd_to_bdt_rate", 125.0) or 125.0))
    except (TypeError, ValueError):
        return 125.0

def amount_to_bdt(value):
    """Convert an amount entered in the currently selected display currency to canonical BDT."""
    amount = float(value)
    return amount * currency_rate() if get_currency_mode() == "USD" else amount

def format_money(value, suffix=True):
    """Format a canonical BDT amount in the admin-selected global currency."""
    try:
        amount = float(value or 0)
    except (TypeError, ValueError):
        amount = 0.0
    if get_currency_mode() == "USD":
        amount /= currency_rate()
        return f"${amount:,.2f}" if suffix else f"{amount:,.2f}"
    return f"BDT {amount:,.2f}" if suffix else f"{amount:,.2f}"

def _deposit_money(value):
    try:
        return f"{float(value):,.2f}"
    except (TypeError, ValueError):
        return "0.00"


def _deposit_admin_ids():
    ids = []
    for value in list(bot_settings.get("admins", [])) + [OWNER_ID]:
        try:
            uid = int(value)
            if uid not in ids:
                ids.append(uid)
        except (TypeError, ValueError):
            continue
    return ids


def _deposit_gateway(gateway_id):
    _deposit_defaults()
    try:
        gid = int(gateway_id)
    except (TypeError, ValueError):
        return None
    return next((g for g in bot_settings["deposit_gateways"]
                 if isinstance(g, dict) and int(g.get("id", -1)) == gid), None)


def _deposit_gateway_list_keyboard(enabled_only=False):
    _deposit_defaults()
    rows = []
    gateways = sorted(bot_settings["deposit_gateways"], key=lambda x: int(x.get("id", 0)))
    for g in gateways:
        if enabled_only and not g.get("enabled", True):
            continue
        rows.append([{
            "text": f"{'ENABLED' if g.get('enabled', True) else 'DISABLED'} · {str(g.get('name', 'Gateway'))[:28]}",
            "icon_custom_emoji_id": "5190899075968441286",
            "callback_data": f"dep:gateway:{int(g.get('id', 0))}",
            "style": "success" if g.get("enabled", True) else "danger"
        }])
    if not enabled_only:
        rows.append([{"text": "➕ Add New Gateway", "icon_custom_emoji_id": "5420323438508155202",
                      "callback_data": "dep:gateway_add", "style": "success"}])
        rows.append([{"text": "⬅️ Back", "icon_custom_emoji_id": "5267490665117275176",
                      "callback_data": "dep:admin", "style": "primary"}])
    return {"inline_keyboard": rows}


def show_deposit(chat_id, user_id):
    _deposit_defaults()
    # If a deposit flow is already active, do not create another prompt.
    active_state = user_states.get(user_id)
    if active_state in ("deposit_wait_amount", "deposit_wait_gateway", "deposit_wait_reference"):
        return {"ok": True, "duplicate_deposit_open_ignored": True}
    now = time.time()
    with deposit_open_lock:
        last_open = deposit_open_times.get(user_id, 0)
        if now - last_open < 2.5:
            return {"ok": True, "duplicate_deposit_open_ignored": True}
        deposit_open_times[user_id] = now
        if len(deposit_open_times) > 5000:
            cutoff = now - 300
            for _uid, _ts in list(deposit_open_times.items()):
                if _ts < cutoff:
                    deposit_open_times.pop(_uid, None)
    gateways = [g for g in bot_settings["deposit_gateways"]
                if isinstance(g, dict) and g.get("enabled", True)]
    if not gateways and not _securepay_is_configured():
        return send_message(chat_id, render_body_text(
            f"{PEM['warn']} <b>DEPOSIT TEMPORARILY UNAVAILABLE</b>\n\n"
            "এই মুহূর্তে কোনো Payment Gateway চালু নেই। অনুগ্রহ করে Support-এ যোগাযোগ করুন।"
        ), reply_markup={"inline_keyboard": [
            [{"text": "Support", "icon_custom_emoji_id": "5337302974806922068",
              "url": bot_settings.get("support_link", "https://t.me/your_support"), "style": "success"}],
            [{"text": "Main Menu", "icon_custom_emoji_id": "5267490665117275176",
              "callback_data": "close_msg", "style": "danger"}]
        ]})
    temp_data[user_id] = {"deposit_rate": float(bot_settings.get("usd_to_bdt_rate", 125) or 125)}
    user_states[user_id] = "deposit_wait_amount"
    result = send_message(chat_id, render_body_text(
        f"{PEM['money']} <b>DEPOSIT REQUEST</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "প্রথমে কত Deposit করতে চান তা লিখুন।\n"
        f"<b>Amount ({'USD $' if get_currency_mode() == 'USD' else 'BDT ৳'}):</b>"
    ), reply_markup={"inline_keyboard": [[
        {"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507",
         "callback_data": "dep:cancel", "style": "danger"}
    ]]})
    if isinstance(result, dict) and result.get("ok") and result.get("result", {}).get("message_id"):
        temp_data[user_id]["deposit_prompt_message_id"] = result["result"]["message_id"]
    return result

def _deposit_start_gateway(chat_id, user_id, gateway_id, message_id=None):
    gateway = _deposit_gateway(gateway_id)
    if not gateway or not gateway.get("enabled", True):
        if message_id:
            delete_message(chat_id, message_id)
        return send_message(chat_id, render_body_text(
            f"{PEM['warn']} এই Payment Gateway বর্তমানে চালু নেই। আবার Gateway নির্বাচন করুন।"
        ), reply_markup=_deposit_gateway_choice_keyboard())
    data = temp_data.setdefault(user_id, {})
    try:
        amount = float(data.get("payable_amount", data.get("requested_amount", 0)))
        minimum = float(gateway.get("min_limit", 1))
        maximum = float(gateway.get("max_limit", 1000000000))
    except (TypeError, ValueError):
        amount, minimum, maximum = 0, 1, 0
    if amount < minimum or amount > maximum:
        if message_id:
            delete_message(chat_id, message_id)
        return send_message(chat_id, render_body_text(
            f"{PEM['warn']} এই Gateway-তে Deposit limit হলো BDT {_deposit_money(minimum)} থেকে {_deposit_money(maximum)}।\n"
            "অন্য Gateway নির্বাচন করুন অথবা নতুন Amount দিয়ে আবার শুরু করুন।"
        ), reply_markup={"inline_keyboard": [
            [{"text": "Choose Another Gateway", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "dep:choose_gateway", "style": "primary"}],
            [{"text": "Start Again", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "deposit_open", "style": "success"}]
        ]})
    if message_id:
        delete_message(chat_id, message_id)
    data.update({
        "deposit_gateway_id": int(gateway["id"]),
        "deposit_method": str(gateway.get("name", "")),
        "deposit_rate": float(bot_settings.get("usd_to_bdt_rate", 125) or 125),
        "deposit_min": minimum, "deposit_max": maximum
    })
    user_states[user_id] = "deposit_wait_reference"
    description = html.escape(str(gateway.get("description", "")))
    account = html.escape(str(gateway.get("account_number", "")))
    message = (
        f"{PEM['money']} <b>{html.escape(str(gateway.get('name', '')).upper())} PAYMENT</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"{PEM['gift']} <b>Deposit Amount:</b> {format_money(data.get('requested_amount', amount))}\n"
        f"{PEM['money']} <b>Send Amount:</b> BDT {amount:,.0f}\n"
        f"{PEM['phone']} <b>Send Money Number:</b> <code>{account}</code>\n"
        f"{PEM['file']} <b>Payment Instructions:</b> {description or 'Send money to the number above.'}\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"{PEM['msg']} <b>Payment সম্পন্ন হলে Transaction ID পাঠান:</b>"
    )
    result = send_message(chat_id, render_body_text(message), reply_markup={
        "inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507",
                              "callback_data": "dep:cancel", "style": "danger"}]]
    })
    if isinstance(result, dict) and result.get("ok") and result.get("result", {}).get("message_id"):
        data["deposit_prompt_message_id"] = result["result"]["message_id"]
    return result


def _deposit_gateway_choice_keyboard():
    rows = []
    for g in bot_settings.get("deposit_gateways", []):
        if isinstance(g, dict) and g.get("enabled", True):
            rows.append([{"text": str(g.get("name", "Payment"))[:40],
                          "icon_custom_emoji_id": "5190899075968441286",
                          "callback_data": f"dep:select:{int(g.get('id', 0))}", "style": "primary"}])
    if _securepay_is_configured():
        rows.append([{"text": "SecurePay (Auto Payment)", "icon_custom_emoji_id": "5190899075968441286",
                      "callback_data": "dep:sp_create", "style": "success"}])
    rows.append([{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "dep:cancel", "style": "danger"}])
    return {"inline_keyboard": rows}

def _deposit_submit(chat_id, user_id, reference, paid_bdt, state_data):
    _deposit_defaults()
    gateway_id = int(state_data.get("deposit_gateway_id", 0))
    gateway = _deposit_gateway(gateway_id)
    if not gateway or not gateway.get("enabled", True):
        user_states.pop(user_id, None)
        temp_data.pop(user_id, None)
        return send_message(chat_id, render_body_text(
            f"{PEM['warn']} এই Payment Gateway আর active নেই। আবার Deposit করুন।"
        ), reply_markup=main_menu(user_id))
    reference = str(reference).strip()
    if not reference or len(reference) > 180:
        return send_message(chat_id, "একটি valid Transaction ID পাঠান (সর্বোচ্চ 180 characters)।")
    try:
        paid_bdt = float(paid_bdt)
        minimum = float(gateway.get("min_limit", 1))
        maximum = float(gateway.get("max_limit", 1000000000))
        rate = float(state_data.get("deposit_rate", bot_settings.get("usd_to_bdt_rate", 125)))
        if paid_bdt <= 0 or paid_bdt < minimum or paid_bdt > maximum or rate <= 0:
            raise ValueError()
    except (TypeError, ValueError):
        return send_message(chat_id, f"সঠিক {get_currency_mode()} Amount দিন।")
    # A transaction reference must never be credited twice, even across gateways.
    with purchase_lock:
        for old in bot_settings["deposit_requests"]:
            if str(old.get("reference", "")).strip().casefold() == reference.casefold():
                user_states[user_id] = "deposit_wait_reference"
                temp_data.get(user_id, {}).pop("deposit_reference", None)
                return send_message(chat_id, render_body_text(
                    f"{PEM['no']} এই Transaction ID দিয়ে আগেই একটি Deposit Request করা হয়েছে। নতুন Trx ID দিন।"
                ))
        usd_equivalent = round(paid_bdt / rate, 2)
        # This bot's existing wallet and OTP prices are all in BDT.
        # Keep the credited amount in BDT; retain the USD equivalent for reference only.
        credit_bdt = round(paid_bdt, 2)
        try:
            _req = round(float(state_data.get("requested_amount", paid_bdt)), 2)
            if 0 < _req <= paid_bdt:
                credit_bdt = _req          # exact converted amount is credited, not the rounded-up payment
                usd_equivalent = round(credit_bdt / rate, 2)
        except (TypeError, ValueError):
            pass
        next_id = max([int(x.get("id", 0)) for x in bot_settings["deposit_requests"]
                       if isinstance(x, dict)] + [0]) + 1
        request = {
            "id": next_id, "user_id": int(user_id), "amount": credit_bdt,
            "paid_amount": round(paid_bdt, 2), "usd_equivalent": usd_equivalent, "exchange_rate": rate,
            "method": str(state_data.get("deposit_method", gateway.get("name", ""))),
            "gateway_id": gateway_id, "reference": reference[:180],
            "status": "pending", "created_at": datetime.now().isoformat(timespec="seconds"),
            "reviewed_at": ""
        }
        bot_settings["deposit_requests"].append(request)
        _deposit_save()
    user_states.pop(user_id, None)
    temp_data.pop(user_id, None)
    send_message(chat_id, render_body_text(
        f"{PEM['ok']} <b>DEPOSIT REQUEST SUBMITTED</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"🆔 Request ID: <code>DEP_{next_id:04d}</code>\n"
        f"💳 Gateway: <b>{html.escape(request['method'])}</b>\n"
        f"💰 Balance Credit: <b>BDT {_deposit_money(credit_bdt)}</b>\n"
        f"💵 Sent Amount: <b>BDT {_deposit_money(paid_bdt)}</b>\n"
        f"💱 USD Equivalent: <b>${_deposit_money(usd_equivalent)}</b> at 1 USD = BDT {_deposit_money(rate)}\n"
        f"🧾 Trx ID: <code>{html.escape(reference[:180])}</code>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "Admin verification সম্পন্ন হলে আপনার balance update হবে।"
    ), reply_markup=main_menu(user_id))
    admin_text = (
        f"📥 <b>NEW DEPOSIT REQUEST #{next_id}</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"👤 User: <code>{user_id}</code>\n"
        f"💰 Balance Credit: <b>BDT {_deposit_money(credit_bdt)}</b>\n"
        f"💵 Sent Money: <b>BDT {_deposit_money(paid_bdt)}</b>\n"
        f"💱 USD Equivalent: <b>${_deposit_money(usd_equivalent)}</b>\n"
        f"💳 Gateway: <b>{html.escape(request['method'])}</b>\n"
        f"🧾 Trx ID: <code>{html.escape(reference[:180])}</code>"
    )
    keyboard = {"inline_keyboard": [[
        {"text": "Approve", "icon_custom_emoji_id": "5352694861990501856",
         "callback_data": f"dep:approve:{next_id}", "style": "success"},
        {"text": "Reject", "icon_custom_emoji_id": "5420130255174145507",
         "callback_data": f"dep:reject:{next_id}", "style": "danger"}
    ]]}
    for admin_id in _deposit_admin_ids():
        try:
            send_message(admin_id, render_body_text(admin_text), reply_markup=keyboard)
        except Exception as exc:
            print(f"Deposit admin notification failed for {admin_id}: {exc}")


def _deposit_history(chat_id, user_id):
    _deposit_defaults()
    rows = [x for x in bot_settings["deposit_requests"] if int(x.get("user_id", 0)) == int(user_id)]
    rows = sorted(rows, key=lambda x: int(x.get("id", 0)), reverse=True)[:10]
    if not rows:
        return send_message(chat_id, render_body_text(
            f"{PEM['file']} <b>MY DEPOSIT HISTORY</b>\n\nকোনো Deposit Request পাওয়া যায়নি।"
        ), reply_markup={"inline_keyboard": [[
            {"text": "Back to Deposit", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "deposit_open", "style": "primary"}
        ]]})
    lines = [f"{PEM['file']} <b>MY DEPOSIT HISTORY</b>", "━━━━━━━━━━━━━━━━━━"]
    for r in rows:
        status = str(r.get("status", "pending")).upper()
        lines.append(
            f"<b>#{int(r.get('id', 0))} · {html.escape(status)}</b>\n"
            f"💰 Credited: BDT {_deposit_money(r.get('amount', 0))} | Paid: BDT {_deposit_money(r.get('paid_amount', 0))}\n"
            f"💳 {html.escape(str(r.get('method', '')))} | 🧾 <code>{html.escape(str(r.get('reference', '')))}</code>"
        )
    return send_message(chat_id, render_body_text("\n\n".join(lines)), reply_markup={
        "inline_keyboard": [[{"text": "Back to Deposit", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "deposit_open", "style": "primary"}]]
    })


def _deposit_admin_menu(chat_id, message_id=None):
    _deposit_defaults()
    pending = sum(1 for x in bot_settings["deposit_requests"] if x.get("status") == "pending")
    gateways = len(bot_settings["deposit_gateways"])
    rate = float(bot_settings.get("usd_to_bdt_rate", 125) or 125)
    text = render_body_text(
        f"{PEM['money']} <b>DEPOSIT MANAGEMENT</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"💳 Payment Gateways: <b>{gateways}</b>\n"
        f"📥 Pending Deposits: <b>{pending}</b>\n"
        f"💱 Exchange Rate: <b>1 USD = BDT {_deposit_money(rate)}</b>\n"
        f"🤝 Deposit Referral Commission: <b>{float(bot_settings.get('deposit_referral_percent', 0) or 0):g}%</b>\n"
        f"🎬 Help Video: <b>{'Set' if str(bot_settings.get('deposit_help_video_url', '')).strip() else 'Not set'}</b>\n"
        f"🔌 Api Connection: <b>{'Connected' if _securepay_is_configured() and _public_base_url() else 'Not set'}</b>"
    )
    kb = {"inline_keyboard": [
        [{"text": "Gateway Management", "icon_custom_emoji_id": "5190899075968441286",
          "callback_data": "dep:gateways", "style": "primary"}],
        [{"text": "Pending Deposits", "icon_custom_emoji_id": "5789428375261023681",
          "callback_data": "dep:pending:0", "style": "success"}],
        [{"text": "Set USD/BDT Rate", "icon_custom_emoji_id": "5420155432272438703",
          "callback_data": "dep:set_rate", "style": "primary"}],
        [{"text": "Set Referral Commission", "icon_custom_emoji_id": "5420396762189831222",
          "callback_data": "dep:set_commission", "style": "primary"}],
        [{"text": "Set Deposit Help Video", "callback_data": "dep:set_help_video", "style": "primary"}],
        [{"text": "Api Connection", "callback_data": "dep:api_conn", "style": "success"}],
        [{"text": "Back to System", "icon_custom_emoji_id": "5267490665117275176",
          "callback_data": "system_settings", "style": "danger"}]
    ]}
    if message_id:
        return edit_message(chat_id, message_id, text, reply_markup=kb)
    return send_message(chat_id, text, reply_markup=kb)


def _mask_secret(v):
    v = str(v or "")
    if not v:
        return "Not set"
    return v[:4] + "•" * 6 + v[-3:] if len(v) > 10 else "•" * len(v)


def _deposit_api_conn_menu(chat_id, message_id=None):
    _deposit_defaults()
    key = str(bot_settings.get("securepay_api_key", "")).strip()
    url = str(bot_settings.get("securepay_public_base_url", "")).strip()
    text = render_body_text(
        f"🔌 <b>API CONNECTION (SecurePay BD)</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"🔑 API Key: <code>{html.escape(_mask_secret(key))}</code>\n"
        f"🌐 Public Base URL: <code>{html.escape(url) if url else 'Not set'}</code>\n\n"
        "Public Base URL = এই bot server-এর public domain (যেমন <code>https://your-app.up.railway.app</code>)। "
        "এটি success / cancel / webhook URL-এ ব্যবহার হয়।"
    )
    kb = {"inline_keyboard": [
        [{"text": "Set API Key", "callback_data": "dep:api_key_set", "style": "primary"}],
        [{"text": "Set Public Base URL", "callback_data": "dep:api_url_set", "style": "primary"}],
        [{"text": "Remove API Key", "callback_data": "dep:api_key_off", "style": "danger"},
         {"text": "Remove URL", "callback_data": "dep:api_url_off", "style": "danger"}],
        [{"text": "Back to Deposit Management", "callback_data": "dep:admin", "style": "danger"}]
    ]}
    if message_id:
        return edit_message(chat_id, message_id, text, reply_markup=kb)
    return send_message(chat_id, text, reply_markup=kb)


def _deposit_gateway_detail(chat_id, message_id, gateway_id):
    g = _deposit_gateway(gateway_id)
    if not g:
        return edit_message(chat_id, message_id, "Gateway not found.",
                            reply_markup=_deposit_gateway_list_keyboard())
    status = "ENABLED" if g.get("enabled", True) else "DISABLED"
    txt = render_body_text(
        f"💳 <b>{html.escape(str(g.get('name', 'Gateway')))}</b>\n"
        "━━━━━━━━━━━━━━━━━━\n"
        f"📱 Account: <code>{html.escape(str(g.get('account_number', '')))}</code>\n"
        f"📝 Description: {html.escape(str(g.get('description', '')))}\n"
        f"➖ Minimum: BDT {_deposit_money(g.get('min_limit', 1))}\n"
        f"➕ Maximum: BDT {_deposit_money(g.get('max_limit', 1000000000))}\n"
        f"⚙️ Status: <b>{status}</b>"
    )
    kb = {"inline_keyboard": [
        [{"text": "Edit Gateway", "callback_data": f"dep:gateway_edit_menu:{gateway_id}", "style": "primary"}],
        [{"text": "Enable Gateway" if not g.get("enabled", True) else "Disable Gateway",
          "callback_data": f"dep:gateway_toggle:{gateway_id}",
          "style": "success" if not g.get("enabled", True) else "danger"}],
        [{"text": "Remove Gateway", "callback_data": f"dep:gateway_remove_confirm:{gateway_id}", "style": "danger"}],
        [{"text": "Back to Gateways", "callback_data": "dep:gateways", "style": "primary"}]
    ]}
    return edit_message(chat_id, message_id, txt, reply_markup=kb)


def _deposit_pending_page(chat_id, message_id, page=0):
    _deposit_defaults()
    pending = sorted([x for x in bot_settings["deposit_requests"] if x.get("status") == "pending"],
                     key=lambda x: int(x.get("id", 0)))
    page_size = 5
    pages = max(1, (len(pending) + page_size - 1) // page_size)
    page = max(0, min(int(page), pages - 1))
    current = pending[page * page_size:(page + 1) * page_size]
    if not current:
        txt = render_body_text(f"{PEM['ok']} <b>NO PENDING DEPOSITS</b>")
        kb = {"inline_keyboard": [[{"text": "Back", "callback_data": "dep:admin", "style": "primary"}]]}
        return edit_message(chat_id, message_id, txt, reply_markup=kb)
    txt_parts = [f"{PEM['file']} <b>PENDING DEPOSITS</b> · Page {page+1}/{pages}",
                 "━━━━━━━━━━━━━━━━━━"]
    kb_rows = []
    for r in current:
        rid = int(r.get("id", 0))
        txt_parts.append(
            f"<b>DEPOSIT #{rid}</b>\n"
            f"👤 User: <code>{int(r.get('user_id', 0))}</code>\n"
            f"💰 Balance Credit: <b>BDT {_deposit_money(r.get('amount', 0))}</b>\n"
            f"💵 Paid: BDT {_deposit_money(r.get('paid_amount', 0))}\n"
            f"💳 Gateway: {html.escape(str(r.get('method', '')))}\n"
            f"🧾 Trx ID: <code>{html.escape(str(r.get('reference', '')))}</code>"
        )
        kb_rows.append([
            {"text": f"Approve #{rid}", "icon_custom_emoji_id": "5352694861990501856",
             "callback_data": f"dep:approve:{rid}", "style": "success"},
            {"text": f"Reject #{rid}", "icon_custom_emoji_id": "5420130255174145507",
             "callback_data": f"dep:reject:{rid}", "style": "danger"}
        ])
    nav = []
    if page > 0:
        nav.append({"text": "Previous", "callback_data": f"dep:pending:{page-1}", "style": "primary"})
    if page + 1 < pages:
        nav.append({"text": "Next", "callback_data": f"dep:pending:{page+1}", "style": "primary"})
    if nav:
        kb_rows.append(nav)
    kb_rows.append([{"text": "Back to Deposit Management", "callback_data": "dep:admin", "style": "danger"}])
    return edit_message(chat_id, message_id, render_body_text("\n\n".join(txt_parts)),
                        reply_markup={"inline_keyboard": kb_rows})


def _deposit_review(chat_id, message_id, deposit_id, approve):
    if not is_admin(chat_id):
        return
    _deposit_defaults()
    try:
        rid = int(deposit_id)
    except (TypeError, ValueError):
        return edit_message(chat_id, message_id, "Invalid deposit ID.")
    with purchase_lock:
        request = next((x for x in bot_settings["deposit_requests"]
                        if int(x.get("id", 0)) == rid), None)
        if not request or request.get("status") != "pending":
            request = None
        else:
            # Save status before balance credit so repeated callbacks cannot credit twice.
            request["status"] = "approved" if approve else "rejected"
            request["reviewed_at"] = datetime.now().isoformat(timespec="seconds")
            _deposit_save()
    if not request:
        return edit_message(chat_id, message_id, "This deposit request is already reviewed or missing.",
                            reply_markup={"inline_keyboard": [[
                                {"text": "Pending Deposits", "callback_data": "dep:pending:0", "style": "primary"}
                            ]]})
    uid = int(request.get("user_id", 0))
    if approve:
        update_balance(uid, float(request.get("amount", 0) or 0))
        try:
            invited = get_user(uid)
            inviter = int(invited.get("referred_by", 0) or 0)
            manager_rates = bot_settings.get("refer_managers", {})
            pct = max(0.0, min(100.0, float(manager_rates.get(str(inviter), 0) or 0)))
        except Exception:
            inviter, pct = 0, 0.0
        if inviter and inviter != uid and pct > 0:
            commission = round(float(request.get("amount", 0) or 0) * pct / 100.0, 2)
            if commission > 0:
                update_balance(inviter, commission)
                try:
                    ref_user = get_user(inviter)
                    ref_user["ref_income"] = float(ref_user.get("ref_income", 0) or 0) + commission
                    user_cache[inviter] = ref_user
                    if db:
                        db.collection("users").document(str(inviter)).set(
                            {"ref_income": ref_user["ref_income"]}, merge=True)
                except Exception:
                    pass
                send_message(inviter, render_body_text(
                    f"{PEM['gift']} <b>DEPOSIT REFERRAL COMMISSION</b>\n"
                    f"Commission: <b>{_deposit_money(commission)} ৳</b>\n"
                    f"New Balance: <b>{_deposit_money(get_user(inviter).get('balance', 0))} ৳</b>"
                ))
    if approve:
        _activity_group_notify(
            f"{PEM['money']} <b>DEPOSIT APPROVED</b>\n━━━━━━━━━━━━━━━━━━\n"
            f"{PEM['pin']} <b>User ID:</b> <code>{mask_activity_user_id(uid)}</code>\n"
            f"{PEM['gift']} <b>Amount:</b> <b>{_deposit_money(request.get('amount', 0))} BDT</b>\n"
            f"{PEM['file']} <b>Gateway:</b> {html.escape(str(request.get('method', '')))}\n"
            f"{PEM['msg']} <b>Trx ID:</b> <code>{html.escape(str(request.get('reference', '')))}</code>\n"
            f"{PEM['ok']} <b>Request:</b> <code>DEP_{rid:04d}</code>"
        )
    status = "APPROVED" if approve else "REJECTED"
    balance = float(get_user(uid).get("balance", 0) or 0)
    send_message(uid, render_body_text(
        f"{PEM['ok'] if approve else PEM['no']} <b>DEPOSIT {status}</b>\n"
        f"Request ID: <code>DEP_{rid:04d}</code>\n"
        f"Amount: <b>BDT {_deposit_money(request.get('amount', 0))}</b>\n"
        f"Current Balance: <b>{_deposit_money(balance)} ৳</b>"
    ))
    return edit_message(chat_id, message_id, render_body_text(
        f"{PEM['ok'] if approve else PEM['no']} <b>DEPOSIT #{rid} {status}</b>\n"
        f"User: <code>{uid}</code>\n"
        f"Credit: <b>BDT {_deposit_money(request.get('amount', 0))}</b>"
    ), reply_markup={"inline_keyboard": [[
        {"text": "Pending Deposits", "callback_data": "dep:pending:0", "style": "primary"},
        {"text": "Deposit Management", "callback_data": "dep:admin", "style": "success"}
    ]]})


def _deposit_handle_text(chat_id, state, text, incoming_message_id=None):
    if state == "deposit_wait_amount":
        try:
            # User enters the amount in the admin-selected currency (BDT or USD);
            # it is converted to canonical BDT for gateway limits and the wallet ledger.
            amount = float(str(text).replace(",", "").replace("৳", "").replace("$", "").replace("BDT", "").replace("USD", "").strip())
            if amount <= 0:
                raise ValueError()
            amount = round(amount_to_bdt(amount), 2)
        except (TypeError, ValueError):
            send_message(chat_id, f"সঠিক Deposit Amount দিন ({get_currency_mode()})।")
            return True
        if incoming_message_id:
            delete_message(chat_id, incoming_message_id)
        data = temp_data.setdefault(chat_id, {})
        prompt_id = data.pop("deposit_prompt_message_id", None)
        if prompt_id:
            delete_message(chat_id, prompt_id)
        data["requested_amount"] = round(amount, 2)          # exact BDT credited to the wallet
        data["payable_amount"] = float(math.ceil(round(amount, 2) - 1e-9))  # whole BDT the user must send
        user_states[chat_id] = "deposit_wait_gateway"
        result = send_message(chat_id, render_body_text(
            f"{PEM['money']} <b>SELECT PAYMENT GATEWAY</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"আপনার Deposit Amount: <b>{format_money(amount)}</b>\n"
            + (f"<i>Gateway-তে পাঠাতে হবে: BDT {data['payable_amount']:,.0f}</i>\n"
               if (get_currency_mode() == "USD" or data["payable_amount"] != round(amount, 2)) else "")
            + "এখন Gateway নির্বাচন করুন।"
        ), reply_markup=_deposit_gateway_choice_keyboard())
        if isinstance(result, dict) and result.get("ok") and result.get("result", {}).get("message_id"):
            data["deposit_prompt_message_id"] = result["result"]["message_id"]
        return True
    if state == "deposit_wait_gateway":
        send_message(chat_id, "নিচের inline button থেকে একটি active Payment Gateway নির্বাচন করুন।")
        return True
    if state == "deposit_wait_reference":
        reference = str(text).strip()
        if not reference or len(reference) > 180:
            send_message(chat_id, "Valid Transaction ID দিন (সর্বোচ্চ 180 characters)।")
            return True
        if incoming_message_id:
            delete_message(chat_id, incoming_message_id)
        data = dict(temp_data.get(chat_id, {}))
        prompt_id = data.get("deposit_prompt_message_id")
        if prompt_id:
            delete_message(chat_id, prompt_id)
        amount = data.get("payable_amount", data.get("requested_amount", 0))
        _deposit_submit(chat_id, chat_id, reference, amount, data)
        return True

    if state == "dep_admin_gateway_name":
        value = str(text).strip()
        if not value or len(value) > 40:
            send_message(chat_id, "Gateway name 1–40 characters দিন।")
            return True
        if any(str(g.get("name", "")).casefold() == value.casefold()
               for g in bot_settings.get("deposit_gateways", [])):
            send_message(chat_id, "এই নামে Gateway আগে থেকেই আছে। অন্য নাম দিন।")
            return True
        temp_data.setdefault(chat_id, {})["new_deposit_gateway"] = {"name": value}
        user_states[chat_id] = "dep_admin_gateway_account"
        send_message(chat_id, "Gateway Account Number পাঠান:", reply_markup=get_cancel_kb())
        return True
    if state == "dep_admin_gateway_account":
        value = str(text).strip()
        if not value or len(value) > 80:
            send_message(chat_id, "Valid account number দিন (সর্বোচ্চ 80 characters)।")
            return True
        temp_data.setdefault(chat_id, {}).setdefault("new_deposit_gateway", {})["account_number"] = value
        user_states[chat_id] = "dep_admin_gateway_description"
        send_message(chat_id, "Gateway Instructions/Description পাঠান:", reply_markup=get_cancel_kb())
        return True
    if state == "dep_admin_gateway_description":
        value = str(text).strip()
        if len(value) > 300:
            send_message(chat_id, "Description সর্বোচ্চ 300 characters হবে।")
            return True
        temp_data.setdefault(chat_id, {}).setdefault("new_deposit_gateway", {})["description"] = value
        user_states[chat_id] = "dep_admin_gateway_min"
        send_message(chat_id, "Minimum Deposit Limit (BDT) পাঠান:", reply_markup=get_cancel_kb())
        return True
    if state in ("dep_admin_gateway_min", "dep_admin_gateway_max"):
        try:
            amount = float(str(text).replace(",", "").strip())
            if amount < 0:
                raise ValueError()
        except (TypeError, ValueError):
            send_message(chat_id, "একটি valid positive amount দিন।")
            return True
        data = temp_data.setdefault(chat_id, {}).setdefault("new_deposit_gateway", {})
        if state == "dep_admin_gateway_min":
            data["min_limit"] = amount
            user_states[chat_id] = "dep_admin_gateway_max"
            send_message(chat_id, "Maximum Deposit Limit (BDT) পাঠান:", reply_markup=get_cancel_kb())
            return True
        if amount <= float(data.get("min_limit", 0)):
            send_message(chat_id, "Maximum limit অবশ্যই Minimum limit-এর চেয়ে বেশি হতে হবে। আবার দিন:")
            return True
        data["max_limit"] = amount
        user_states[chat_id] = "dep_admin_gateway_confirm"
        send_message(chat_id, render_body_text(
            f"<b>CONFIRM NEW PAYMENT GATEWAY</b>\n"
            f"Name: {html.escape(data['name'])}\n"
            f"Account: <code>{html.escape(data['account_number'])}</code>\n"
            f"Description: {html.escape(data.get('description', ''))}\n"
            f"Minimum: BDT {_deposit_money(data['min_limit'])}\n"
            f"Maximum: BDT {_deposit_money(data['max_limit'])}"
        ), reply_markup={"inline_keyboard": [
            [{"text": "Confirm & Add", "callback_data": "dep:gateway_add_confirm", "style": "success"}],
            [{"text": "Cancel", "callback_data": "dep:gateway_add_cancel", "style": "danger"}]
        ]})
        return True
    if state == "dep_admin_gateway_confirm":
        send_message(chat_id, "Gateway details are ready. Tap Confirm & Add or Cancel.")
        return True
    if state == "dep_admin_gateway_edit":
        data = temp_data.get(chat_id, {})
        gid, field = int(data.get("edit_gateway_id", 0)), str(data.get("edit_gateway_field", ""))
        gateway = _deposit_gateway(gid)
        value = str(text).strip()
        if not gateway or field not in ("name", "account_number", "description", "min_limit", "max_limit") or not value:
            send_message(chat_id, "Valid value দিন।")
            return True
        if field in ("min_limit", "max_limit"):
            try:
                num = float(value.replace(",", ""))
                other = float(gateway.get("max_limit", 0) if field == "min_limit" else gateway.get("min_limit", 0))
                if num < 0 or (field == "min_limit" and num >= other) or (field == "max_limit" and num <= other):
                    raise ValueError()
                value = num
            except ValueError:
                send_message(chat_id, "Minimum/Maximum limit সঠিকভাবে দিন।")
                return True
        elif field == "name":
            if len(value) > 40 or any(int(g.get("id", -1)) != gid and str(g.get("name", "")).casefold() == value.casefold()
                                      for g in bot_settings.get("deposit_gateways", [])):
                send_message(chat_id, "Gateway name invalid বা আগে থেকেই আছে।")
                return True
        elif field == "account_number" and len(value) > 80:
            send_message(chat_id, "Account number সর্বোচ্চ 80 characters হবে।")
            return True
        elif field == "description" and len(value) > 300:
            send_message(chat_id, "Description সর্বোচ্চ 300 characters হবে।")
            return True
        gateway[field] = value
        _deposit_save()
        user_states.pop(chat_id, None)
        temp_data.pop(chat_id, None)
        send_message(chat_id, render_body_text(f"{PEM['ok']} Gateway updated."))
        return True
    if state in ("dep_admin_api_key", "dep_admin_public_url"):
        value = str(text).strip()
        if state == "dep_admin_api_key":
            try:
                if incoming_message_id:
                    delete_message(chat_id, incoming_message_id)   # don't leave the key in chat
            except Exception:
                pass
            if len(value) < 8 or len(value) > 300 or any(c.isspace() for c in value):
                send_message(chat_id, "Valid API key পাঠান (space ছাড়া)।")
                return True
            bot_settings["securepay_api_key"] = value
            label = "API key saved."
        else:
            parsed = urlparse(value)
            if parsed.scheme not in ("http", "https") or not parsed.netloc or len(value) > 300:
                send_message(chat_id, "Valid URL পাঠান (যেমন https://your-app.up.railway.app)।")
                return True
            bot_settings["securepay_public_base_url"] = f"{parsed.scheme}://{parsed.netloc}"
            label = "Public Base URL saved."
        _deposit_save()
        user_states.pop(chat_id, None)
        send_message(chat_id, render_body_text(f"{PEM['ok']} {label}"), reply_markup=main_menu(chat_id))
        return _deposit_api_conn_menu(chat_id) or True
    if state == "dep_admin_help_video":
        value = str(text).strip()
        if value.casefold() in ("off", "remove", "delete", "বন্ধ", "রিমুভ"):
            bot_settings["deposit_help_video_url"] = ""
            label = "Deposit help video link removed."
        else:
            parsed = urlparse(value)
            if parsed.scheme not in ("http", "https") or not parsed.netloc or len(value) > 500:
                send_message(chat_id, "একটি valid video URL পাঠান (https://...) অথবা link সরাতে OFF লিখুন।")
                return True
            bot_settings["deposit_help_video_url"] = value
            label = "Deposit help video link saved."
        _deposit_save()
        user_states.pop(chat_id, None)
        send_message(chat_id, render_body_text(f"{PEM['ok']} {label}"), reply_markup=main_menu(chat_id))
        return True
    if state in ("dep_admin_rate", "dep_admin_commission"):
        try:
            amount = float(str(text).replace(",", "").strip())
            if amount <= 0 and state == "dep_admin_rate":
                raise ValueError()
            if amount < 0 or (state == "dep_admin_commission" and amount > 100):
                raise ValueError()
        except (TypeError, ValueError):
            send_message(chat_id, "Valid number দিন।")
            return True
        if state == "dep_admin_rate":
            bot_settings["usd_to_bdt_rate"] = amount
            label = f"Exchange rate set: 1 USD = BDT {_deposit_money(amount)}"
        else:
            bot_settings["deposit_referral_percent"] = amount
            label = f"Deposit referral commission set: {amount:g}%"
        _deposit_save()
        user_states.pop(chat_id, None)
        send_message(chat_id, render_body_text(f"{PEM['ok']} {label}"), reply_markup=main_menu(chat_id))
        return True
    return False

_deposit_defaults()


# ==========================================
# Guarantee Shop product catalogue / ordering
# ==========================================
GSHOP_API_BASE = "https://gshopt.com/apis.php"
_gshop_catalog_cache = {"at": 0, "items": []}
_gshop_catalog_lock = threading.Lock()

def _gshop_request(action, method="GET", payload=None, params=None):
    key = str(bot_settings.get("guarante_shop_api_key", "") or "").strip()
    if not key:
        raise RuntimeError("Guarante Shop API Key সেট করা হয়নি।")
    headers = {"Authorization": "Bearer " + key, "X-API-Key": key, "Accept": "application/json"}
    url = GSHOP_API_BASE + "?action=" + requests.utils.quote(str(action))
    if params:
        from urllib.parse import urlencode
        url += "&" + urlencode(params)
    try:
        if method.upper() == "POST":
            headers["Content-Type"] = "application/json"
            resp = requests.post(url, headers=headers, json=payload or {}, timeout=25)
        else:
            resp = requests.get(url, headers=headers, timeout=25)
        try:
            data = resp.json()
        except Exception:
            data = None
        if data is None:
            resp.raise_for_status()
            raise ValueError("Invalid JSON response")
    except Exception as exc:
        raise RuntimeError("Guarante Shop API সংযোগ ব্যর্থ: " + str(exc)[:180])
    if isinstance(data, dict) and (data.get("ok") is False or (resp.status_code >= 400 and data.get("error"))):
        code = str(data.get("error") or data.get("code") or "").strip()
        msg = str(data.get("message") or data.get("detail") or data.get("details") or "").strip()
        text = (code + (": " + msg if msg and msg != code else "")) if code else (msg or "API request failed")
        err = RuntimeError(text[:220])
        err.api_code = code
        raise err
    return data

def _gshop_find_products(data):
    if isinstance(data, list):
        return [x for x in data if isinstance(x, dict)]
    if isinstance(data, dict):
        for k in ("products", "items", "data", "result", "proxy_products"):
            if k in data:
                found = _gshop_find_products(data[k])
                if found:
                    return found
    return []

def _gshop_text(obj, keys, default=""):
    if isinstance(obj, dict):
        for k in keys:
            v = obj.get(k)
            if v is not None and not isinstance(v, (dict, list)) and str(v).strip():
                return str(v).strip()
    return default

def _gshop_number(obj, keys):
    raw = _gshop_text(obj, keys, "")
    try:
        return float(re.sub(r"[^0-9.]", "", raw)) if raw else None
    except Exception:
        return None

_GSHOP_STOCK_KEYS = ("stock", "available", "available_qty", "in_stock", "stock_count", "quantity", "left", "remaining", "qty")

def _gshop_stock(*objs):
    """Return stock as int (None if the API does not expose it)."""
    for obj in objs:
        if not isinstance(obj, dict):
            continue
        for k in _GSHOP_STOCK_KEYS:
            if k in obj and not isinstance(obj[k], (dict, list)) and not isinstance(obj[k], bool):
                try:
                    return max(0, int(float(re.sub(r"[^0-9.\-]", "", str(obj[k])))))
                except Exception:
                    continue
    return None

def _gshop_item_stock(prod, *objs):
    """Normal stock keys first; mail products expose their stock as `count`."""
    st = _gshop_stock(*objs)
    if st is None and isinstance(prod, dict) and str(prod.get("type", "")).lower() == "mail":
        try:
            st = max(0, int(float(prod.get("count"))))
        except (TypeError, ValueError):
            st = None
    return st

def _gshop_catalog(force=False):
    with _gshop_catalog_lock:
        if not force and _gshop_catalog_cache["items"] and time.time() - _gshop_catalog_cache["at"] < 45:
            return _gshop_catalog_cache["items"]
        # The supplied docs say buy_proxy.product_id and data must come from
        # get_catalog; get_proxy_products supplies proxy/VPN detail metadata.
        catalog_response = _gshop_request("get_catalog")
        products = _gshop_find_products(catalog_response)
        try:
            detail_response = _gshop_request("get_proxy_products")
            details = _gshop_find_products(detail_response)
            detail_by_id = {_gshop_text(x, ("product_id", "id", "pid")): x for x in details
                            if _gshop_text(x, ("product_id", "id", "pid"))}
            products = [dict(detail_by_id.get(_gshop_text(x, ("product_id", "id", "pid")), {}), **x) for x in products]
        except Exception:
            # A catalogue is still usable if the optional detail endpoint is unavailable.
            pass
        normalized = []
        for prod in products:
            pid = _gshop_text(prod, ("product_id", "id", "pid"))
            name = _gshop_text(prod, ("name", "title", "product", "product_name"), "Product")
            category = _gshop_text(prod, ("category", "type", "provider", "product_type"), name).lower()
            plans = prod.get("plans") or prod.get("options") or prod.get("variants") or prod.get("packages")
            if isinstance(plans, list) and plans:
                for plan in plans:
                    if not isinstance(plan, dict):
                        continue
                    data_value = _gshop_text(plan, ("data", "plan", "plan_name", "name", "title", "duration", "package"))
                    price = _gshop_number(plan, ("price", "amount", "cost", "rate", "selling_price"))
                    normalized.append({"id": pid, "name": name, "category": category, "plan": data_value or name,
                                       "price": price, "stock": _gshop_item_stock(prod, plan, prod), "raw": plan, "prod_raw": prod})
            else:
                data_value = _gshop_text(prod, ("data", "plan", "plan_name", "duration", "package"), name)
                price = _gshop_number(prod, ("price", "amount", "cost", "rate", "selling_price"))
                normalized.append({"id": pid, "name": name, "category": category, "plan": data_value,
                                   "price": price, "stock": _gshop_item_stock(prod, prod), "raw": prod, "prod_raw": prod})
        # The API can return the same product/plan several times; keep one copy.
        seen, unique = set(), []
        for n in normalized:
            k = (n["id"], n["name"], str(n["plan"]).strip().lower(), n["price"])
            if k in seen:
                continue
            seen.add(k)
            unique.append(n)
        normalized = unique
        _gshop_catalog_cache["items"] = normalized
        _gshop_catalog_cache["at"] = time.time()
        return normalized

_gshop_pm_query = {}        # (admin_chat_id, category) -> search text
_gshop_pm_search_cat = {}   # admin_chat_id -> category waiting for a search text
GSHOP_PM_PAGE = 25

def _gshop_gkey(item):
    """Stable short key for one product (all its plans share it)."""
    import hashlib
    base = str(item.get("id") or item.get("name") or "")
    return hashlib.md5(base.encode("utf-8")).hexdigest()[:10]

def _gshop_enabled_map():
    m = bot_settings.get("gshop_enabled")
    if not isinstance(m, dict):
        m = {}
        bot_settings["gshop_enabled"] = m
    return m

def _gshop_is_enabled(item):
    # Default = disabled. Only products the admin switched on are visible/buyable.
    return bool(_gshop_enabled_map().get(_gshop_gkey(item)))

_GSHOP_MAIL_WORDS = ("mail", "outlook", "yahoo", "icloud", "rambler", "aol")

_GSHOP_SOCIAL_WORDS = ("social", "facebook", "instagram", "tiktok", "twitter", "youtube", "snapchat",
                       "telegram", "whatsapp", "discord", "linkedin", "reddit", "pinterest", "threads")
_GSHOP_META_RE = re.compile(r"meta[\s_\-]*ai|metaai|\bmeta\b")

def _gshop_guess_cat(item):
    t = (str(item.get("category", "")) + " " + str(item.get("name", ""))).lower()
    if _GSHOP_META_RE.search(t):
        return "metaai"
    if "vpn" in t:
        return "vpn"
    if any(w in t for w in _GSHOP_SOCIAL_WORDS):
        return "social"
    if any(w in t for w in _GSHOP_MAIL_WORDS):
        return "mail"
    return "proxy"

def _gshop_cat_label(item):
    return {"vpn": "VPN", "mail": "Mail", "metaai": "Meta AI", "social": "Social"}.get(_gshop_guess_cat(item), "Proxy")

def _gshop_max_qty(item):
    return 1000 if _gshop_guess_cat(item) in ("mail", "metaai", "social") else 100

def _gshop_cat_pairs(items, category):
    base = [(i, x) for i, x in enumerate(items) if _gshop_guess_cat(x) == category]
    if category == "proxy":
        strict = [(i, x) for i, x in base if "proxy" in (str(x.get("category", "")) + " " + str(x.get("name", ""))).lower()]
        return strict or base
    return base

def _gshop_groups(items, category):
    groups, order = {}, []
    for idx, x in _gshop_cat_pairs(items, category):
        k = _gshop_gkey(x)
        if k not in groups:
            groups[k] = {"key": k, "name": x["name"], "plans": []}
            order.append(k)
        groups[k]["plans"].append((idx, x))
    return [groups[k] for k in order]

def _gshop_premium_kb(kb):
    """Give every Buy Product inline button a premium (custom emoji) icon."""
    icons = [("gshop_cat_proxy", "5334590977837403844"), ("gshop_cat_vpn", "5337255927735163754"),
             ("gshop_prod_", "5257969839313526622"), ("gshop_item_", "5190576863226933563"),
             ("gshop_buy_", "5352694861990501856"),
             ("gshop_cat_mail", "5337302974806922068"), ("gshop_bcat_mail", "5337302974806922068"),
             ("gshop_bnum", "5337132498965010628"), ("gshop_cat_metaai", "5352838545826420397"), ("gshop_bcat_metaai", "5352838545826420397"),
             ("gshop_cat_social", "5336972142066047577"), ("gshop_bcat_social", "5336972142066047577"),
             ("gshop_bcat_proxy", "5334590977837403844"), ("gshop_bcat_vpn", "5337255927735163754"),
             ("gshop_bprod_", "5257969839313526622"), ("gshop_bitem_", "5190576863226933563"),
             ("gshop_bbuy_", "5352694861990501856")]
    for row in (kb or {}).get("inline_keyboard", []):
        for b in row:
            if b.get("icon_custom_emoji_id"):
                continue
            t, cb = str(b.get("text", "")), str(b.get("callback_data", ""))
            if t == "Back":
                b["icon_custom_emoji_id"] = "5420618897898381296"
            elif t == "Close":
                b["icon_custom_emoji_id"] = "5420130255174145507"
            else:
                for prefix, eid in icons:
                    if cb == prefix or (prefix.endswith("_") and cb.startswith(prefix)):
                        b["icon_custom_emoji_id"] = eid
                        break
    return kb

_GSHOP_CATS = (("proxy", "Proxy", "primary"), ("vpn", "VPN", "success"), ("mail", "Mail", "primary"),
               ("metaai", "Meta AI", "success"), ("social", "Social", "primary"))

def _gshop_visible_cats():
    """Categories that have at least one admin-enabled product. Empty sections are hidden from users."""
    try:
        items = _gshop_catalog()
    except Exception:
        return [c[0] for c in _GSHOP_CATS]  # let the error show when the user opens a section
    enabled = _gshop_enabled_map()
    return [cat for cat, _l, _st in _GSHOP_CATS
            if any(enabled.get(g["key"]) for g in _gshop_groups(items, cat))]

def _gshop_cat_rows(prefix):
    vis = set(_gshop_visible_cats())
    btns = [{"text": label, "callback_data": prefix + cat, "style": style}
            for cat, label, style in _GSHOP_CATS if cat in vis]
    return [btns[i:i + 2] for i in range(0, len(btns), 2)]

def _gshop_home_menu(chat_id, msg_id=None, text="<b>BUY PRODUCT</b>\nক্যাটাগরি নির্বাচন করুন:"):
    rows = _gshop_cat_rows("gshop_cat_")
    if not rows:
        text = "<b>BUY PRODUCT</b>\n❌ এই মুহূর্তে কোনো প্রোডাক্ট চালু নেই।"
    rows.append([{"text": "Close", "callback_data": "close_msg", "style": "danger"}])
    _gshop_out(chat_id, msg_id, text, {"inline_keyboard": rows})

def _gshop_out(chat_id, msg_id, text, kb):
    kb = _gshop_premium_kb(kb)
    if msg_id:
        edit_message(chat_id, msg_id, render_body_text(text), reply_markup=kb)
    else:
        send_message(chat_id, render_body_text(text), reply_markup=kb)

def _gshop_final_price(price):
    markup = max(0.0, float(bot_settings.get("guarante_shop_markup_percent", 0) or 0))
    return price * (1 + markup / 100.0)

# ---------------- Admin: Product Management ----------------
def _gshop_pm_show(chat_id, msg_id, category, page=0):
    back = {"inline_keyboard": [[{"text": "Back", "callback_data": "gshop_pm", "style": "danger"}]]}
    try:
        groups_all = _gshop_groups(_gshop_catalog(), category)
    except Exception as exc:
        _gshop_out(chat_id, msg_id, "❌ " + html.escape(str(exc)[:250]), back)
        return
    q = _gshop_pm_query.get((chat_id, category), "").strip()
    groups = [g for g in groups_all if q.lower() in g["name"].lower()] if q else groups_all
    pages = max(1, (len(groups) + GSHOP_PM_PAGE - 1) // GSHOP_PM_PAGE)
    page = max(0, min(int(page), pages - 1))
    enabled = _gshop_enabled_map()
    on_count = sum(1 for g in groups_all if enabled.get(g["key"]))
    rows = []
    for g in groups[page * GSHOP_PM_PAGE:(page + 1) * GSHOP_PM_PAGE]:
        on = bool(enabled.get(g["key"]))
        rows.append([{"text": ("✅ " if on else "❌ ") + g["name"][:45],
                      "callback_data": f"gshop_pmt_{category}_{g['key']}_{page}",
                      "style": "success" if on else "danger"}])
    nav = []
    if page > 0:
        nav.append({"text": "⬅️ Prev", "callback_data": f"gshop_pmp_{category}_{page-1}", "style": "primary"})
    if page < pages - 1:
        nav.append({"text": "Next ➡️", "callback_data": f"gshop_pmp_{category}_{page+1}", "style": "primary"})
    if nav:
        rows.append(nav)
    srow = [{"text": "🔍 Search", "callback_data": f"gshop_pms_{category}", "style": "primary"}]
    if q:
        srow.append({"text": "Clear Search", "callback_data": f"gshop_pmx_{category}", "style": "danger"})
    rows.append(srow)
    rows.append([{"text": "Back", "callback_data": "gshop_pm", "style": "danger"}])
    text = (f"<b>PRODUCT MANAGEMENT — {category.upper()}</b>\n━━━━━━━━━━━━━━━━━━\n"
            f"Enabled: <b>{on_count}</b> / {len(groups_all)}\n"
            + (f"Search: <code>{html.escape(q)}</code> ({len(groups)} found)\n" if q else "")
            + f"Page: {page+1}/{pages}\n\n✅ = ইউজার দেখতে পাবে\n❌ = বন্ধ (ডিফল্ট)\nক্লিক করলে Enable/Disable হবে।")
    if not groups:
        text += "\n\nকোনো প্রোডাক্ট পাওয়া যায়নি।"
    _gshop_out(chat_id, msg_id, text, {"inline_keyboard": rows})

# ---------------- User: product list -> plans ----------------
_gshop_bulk_ctx = {}

def _service_match_key(value):
    return re.sub(r"[^A-Z0-9]+", "", str(value or "").upper())


def _service_emoji_id(service, default="5352694861990501856"):
    """Resolve uploaded service Premium Emoji by normalized name or alias."""
    target = _service_match_key(service)
    apps = bot_settings.get("premium_apps", {}) or {}
    if not isinstance(apps, dict) or not target:
        return default
    for app_key, app_data in apps.items():
        if not isinstance(app_data, dict):
            continue
        eid = str(app_data.get("id") or app_data.get("custom_emoji_id") or "").strip()
        if not eid:
            continue
        candidates = [app_key, app_data.get("name", "")]
        candidates.extend(app_data.get("aliases", []) if isinstance(app_data.get("aliases"), list) else [])
        if any(_service_match_key(x) == target for x in candidates):
            return eid
    for app_key, app_data in apps.items():
        if not isinstance(app_data, dict):
            continue
        eid = str(app_data.get("id") or app_data.get("custom_emoji_id") or "").strip()
        candidates = [app_key, app_data.get("name", "")]
        candidates.extend(app_data.get("aliases", []) if isinstance(app_data.get("aliases"), list) else [])
        if eid and any(len(_service_match_key(x)) >= 3 and (_service_match_key(x) in target or target in _service_match_key(x)) for x in candidates):
            return eid
    return default

def _service_pretty_name(service):
    try:
        if len(str(service)) <= 20:
            return str(get_service_info_html(service)[0] or service)
    except Exception:
        pass
    return str(service)

def _uploaded_unit_price(service, country):
    """Lowest per-number price among uploaded batches that still have unused stock."""
    prices = [get_effective_batch_price(b) for b in number_batches.values()
              if str(b.get("service", "")) == service and str(b.get("country", "")) == country
              and any(isinstance(n, dict) and n.get("url") and not n.get("used_by") and not n.get("shares")
                      for n in b.get("numbers", []))]
    return min(prices) if prices else None


def _uploaded_available_stock_count(service, country):
    """Count unused, unshared uploaded numbers for this service/country."""
    return sum(1 for batch in number_batches.values()
               if str(batch.get("service", "")).casefold() == str(service).casefold()
               and str(batch.get("country", "")).casefold() == str(country).casefold()
               for number in batch.get("numbers", [])
               if isinstance(number, dict) and number.get("url")
               and not number.get("used_by") and not number.get("shares"))

def _uploaded_services():
    return sorted({str(b.get("service", "")) for b in number_batches.values()
                   if str(b.get("service", "")).strip() and any(
                       isinstance(n, dict) and n.get("url") and not n.get("used_by") and not n.get("shares")
                       for n in b.get("numbers", []))})

# ==========================================
# Bulk Buy: min/max limits per section + store-style quantity picker
# ==========================================
BULK_DEFAULT_MIN, BULK_DEFAULT_MAX = 1, 1000
BULK_CATS = (("number", "Number"), ("proxy", "Proxy"), ("vpn", "VPN"),
             ("mail", "Mail"), ("metaai", "Meta AI"), ("social", "Social"))
_BULK_BG = "#DCEBFF"

def _bulk_all_services():
    """Sections that have their own Bulk min/max (Number, Proxy, VPN, Mail, Meta AI, Social)."""
    return [c for c, _l in BULK_CATS]

def _bulk_cat_label(cat):
    return dict(BULK_CATS).get(cat, str(cat))

def _bulk_limits(cat="number"):
    """(min, max) quantity allowed for a section. Admin: Manage Bulk."""
    cfg = bot_settings.get("bulk_limits") or {}
    row = cfg.get(str(cat)) or cfg.get("__all__") or {}
    try:
        lo = int(row.get("min", BULK_DEFAULT_MIN))
    except Exception:
        lo = BULK_DEFAULT_MIN
    try:
        hi = int(row.get("max", BULK_DEFAULT_MAX))
    except Exception:
        hi = BULK_DEFAULT_MAX
    lo = max(1, lo)
    hi = max(lo, hi)
    return lo, hi

def _bulk_set_limit(cat, field, value):
    """Save one limit; keeps min <= max. cat='__all__' applies to every section."""
    cfg = bot_settings.setdefault("bulk_limits", {})
    targets = ["__all__"] + _bulk_all_services() if cat == "__all__" else [cat]
    for t in targets:
        lo, hi = _bulk_limits(t)
        if field == "min":
            lo = value
            hi = max(hi, lo)
        else:
            hi = value
            lo = min(lo, hi)
        cfg[t] = {"min": lo, "max": hi}
    save_db()

def _bulk_stock_entries(service, country):
    """Unused, de-duplicated stock for a service+country, cheapest first: [(price, batch_id, number)]."""
    with purchase_lock:
        stock = [(get_effective_batch_price(b), b_id, n) for b_id, b in number_batches.items()
                 if b.get("service") == service and b.get("country") == country
                 for n in b.get("numbers", []) if n.get("url") and not n.get("used_by") and not n.get("shares")]
        stock.sort(key=lambda x: x[0])
        unique, seen = [], set()
        for entry in stock:
            key = str(entry[2].get("num", "")).strip()
            if key and key not in seen:
                seen.add(key)
                unique.append(entry)
    return unique

def _bulk_swap(chat_id, old_msg_id, text, kb=None):
    """Rich messages cannot be edited in place: send the new card, then delete the old one."""
    res = send_message(chat_id, text, reply_markup=kb)
    if old_msg_id:
        try:
            delete_message(chat_id, old_msg_id)
        except Exception:
            pass
    return res

_RICH_EDIT_METHODS = ("editRichMessage", "editMessageRichMessage")
_rich_edit_state = {"method": None, "dead": False}

def _bulk_update_rich(chat_id, msg_id, text, kb=None):
    """Update a rich card in place (no flicker) when the Bot API supports it; otherwise replace it."""
    if msg_id and not _rich_edit_state["dead"]:
        rich_html = text[len("__TELEGRAM_RICH_OTP__"):] + _rich_button_markup(kb)
        methods = [_rich_edit_state["method"]] if _rich_edit_state["method"] else list(_RICH_EDIT_METHODS)
        not_found = 0
        for m in methods:
            res = api_call(m, {"chat_id": chat_id, "message_id": msg_id, "rich_message": {"html": rich_html}})
            if res and res.get("ok"):
                _rich_edit_state["method"] = m
                return res
            if res and "not modified" in str(res.get("description", "")).lower():
                return res
            if res and res.get("error_code") == 404:
                not_found += 1
        if not _rich_edit_state["method"] and not_found == len(methods):
            _rich_edit_state["dead"] = True  # this Bot API has no rich edit: stop probing
    return _bulk_swap(chat_id, msg_id, text, kb)

def _bulk_finish(chat_id, msg_id, text):
    """Replace a card (plain or rich) with a final text message."""
    res = edit_message(chat_id, msg_id, text) if msg_id else None
    if not (res and res.get("ok")):
        _bulk_swap(chat_id, msg_id, text)

def _bulk_table_card(title, rows):
    """Table card in the same style as My Profile. rows: [(emoji_id, emoji_char, LABEL, value_html)]."""
    body = "".join(
        f'<tr><td bgcolor="{_BULK_BG}"><tg-emoji emoji-id="{eid}">{ch}</tg-emoji> <b>{label}</b></td><td>{value}</td></tr>'
        for eid, ch, label, value in rows)
    return ("__TELEGRAM_RICH_OTP__"
            f'<p><b><tg-emoji emoji-id="5352862640592949843">🔢</tg-emoji> {title}</b></p>'
            '<table bordered compact>' + body + '</table>')

def _info_table_card(title_html, rows, footer_html=""):
    """My-Profile style rich table. rows: [(emoji_id, emoji_char, LABEL, value_html)]."""
    body = "".join(
        f'<tr><td bgcolor="{_BULK_BG}"><tg-emoji emoji-id="{eid}">{ch}</tg-emoji> <b>{label}</b></td><td>{value}</td></tr>'
        for eid, ch, label, value in rows)
    return ("__TELEGRAM_RICH_OTP__"
            + (f'<p><b>{title_html}</b></p>' if title_html else "")
            + '<table bordered compact>' + body + '</table>'
            + (f'<p>{footer_html}</p>' if footer_html else ""))

def _bulk_plain_card(title, rows):
    """Plain HTML card for the quantity stepper: it can be edited in place, so +/- never flickers."""
    lines = [f'<tg-emoji emoji-id="5352862640592949843">🔢</tg-emoji> <b>{title}</b>', "━━━━━━━━━━━━━━━━━━"]
    for eid, ch, label, value in rows:
        lines.append(f'<tg-emoji emoji-id="{eid}">{ch}</tg-emoji> <b>{label}:</b> {value}')
    return "\n".join(lines)

def _bulk_edit_card(chat_id, msg_id, text, kb=None):
    """Edit the stepper card in place; only if that is impossible replace it."""
    if msg_id:
        res = edit_message(chat_id, msg_id, text, reply_markup=kb)
        if res and res.get("ok"):
            return res
        if res and "not modified" in str(res.get("description", "")).lower():
            return res
    return _bulk_swap(chat_id, msg_id, text, kb)

def _bulk_stepper_kb(prefix, qty):
    return {"inline_keyboard": [
        [{"text": "−", "callback_data": f"{prefix}set_{qty - 1}", "style": "danger"},
         {"text": str(qty), "callback_data": f"{prefix}noop_{qty}", "style": "primary"},
         {"text": "+", "callback_data": f"{prefix}set_{qty + 1}", "style": "success"}],
        [{"text": "Custom Quantity", "callback_data": f"{prefix}custom", "style": "primary"}],
        [{"text": "Cancel", "callback_data": "bulk_cancel", "style": "danger"},
         {"text": "Confirm", "callback_data": f"{prefix}ok_{qty}", "style": "success"}],
    ]}

def _bulk_cancel_kb():
    return {"inline_keyboard": [[{"text": "Cancel", "callback_data": "bulk_cancel", "style": "danger"}]]}

# ---------------- Number bulk ----------------
def _bulk_stepper_view(chat_id, msg_id, qty):
    ctx = bulk_contexts.get(chat_id) or {}
    service, country = ctx.get("service"), ctx.get("country")
    if not service or not country:
        _bulk_swap(chat_id, msg_id, render_body_text("❌ Bulk purchase session expired. Please select the service and country again."))
        return
    lo, hi = _bulk_limits("number")
    stock = _bulk_stock_entries(service, country)
    avail = len(stock)
    cap = min(hi, avail)
    if avail < lo:
        _bulk_swap(chat_id, msg_id, render_body_text(
            f"❌ <b>Not enough stock.</b>\nMinimum order: <b>{lo}</b> | Available: <b>{avail}</b>"),
            _bulk_cancel_kb())
        return
    try:
        qty = int(qty)
    except Exception:
        qty = lo
    qty = max(lo, min(qty, cap))
    ctx["qty"] = qty
    user_states.pop(chat_id, None)
    prices = [float(x[0]) for x in stock[:qty]]
    unit_txt = format_money(prices[0]) if abs(max(prices) - min(prices)) < 1e-9 else f"{format_money(min(prices))} – {format_money(max(prices))}"
    _svc_name, _svc_emoji = get_service_info_html(service)
    _svc_label = html.escape(_service_pretty_name(service))
    card = _bulk_plain_card("BULK BUY", [
        ("5352838545826420397", "📦", "SERVICE", f"{_svc_emoji} <b>{_svc_label}</b>"),
        ("5780471598922337683", "🌍", "COUNTRY", f"{get_uploaded_country_flag_html(country)} <b>{html.escape(country)}</b>"),
        ("5190899075968441286", "💰", "PRICE", unit_txt),
        ("5352862640592949843", "🔢", "QUANTITY", f"<b>{qty}</b>"),
        ("5190899075968441286", "💰", "TOTAL", f"<b>{format_money(sum(prices))}</b>"),
    ])
    _bulk_edit_card(chat_id, msg_id, card, _bulk_stepper_kb("bq", qty))

def _bulk_show_confirm(chat_id, qty):
    """Validate quantity against limits + stock and send the CONFIRM BULK BUY card."""
    ctx = bulk_contexts.get(chat_id) or {}
    service, country = ctx.get("service"), ctx.get("country")
    if not service or not country:
        user_states.pop(chat_id, None)
        send_message(chat_id, render_body_text("❌ Bulk purchase session expired. Please select the service and country again."))
        return False
    lo, hi = _bulk_limits("number")
    if qty < lo or qty > hi:
        send_message(chat_id, render_body_text(f"❌ Enter a valid quantity from {lo} to {hi}."), reply_markup=get_cancel_kb())
        return False
    stock = _bulk_stock_entries(service, country)
    if len(stock) < qty:
        send_message(chat_id, render_body_text(f"❌ Not enough unused stock. Available: <b>{len(stock)}</b>."), reply_markup=get_cancel_kb())
        return False
    total = sum(float(x[0]) for x in stock[:qty])
    max_unit_price = max(float(x[0]) for x in stock[:qty])
    min_unit_price = min(float(x[0]) for x in stock[:qty])
    temp_data[chat_id] = {"bulk_qty": qty, "bulk_total": total, "bulk_min_unit_price": min_unit_price, "bulk_max_unit_price": max_unit_price, "bulk_service": service, "bulk_country": country}
    user_states[chat_id] = "confirm_bulk_buy"
    kb = {"inline_keyboard": [
        [{"text": "Confirm Purchase", "callback_data": "bulk_confirm", "style": "success"}],
        [{"text": "Cancel", "callback_data": "bulk_cancel", "style": "danger"}]
    ]}
    if abs(max_unit_price - min_unit_price) < 1e-9:
        _unit_txt = format_money(min_unit_price)
    else:
        _unit_txt = f"{format_money(min_unit_price)} – {format_money(max_unit_price)}"
    card = _bulk_table_card("CONFIRM BULK BUY", [
        ("5352838545826420397", "📦", "SERVICE", f"<b>{html.escape(_service_pretty_name(service))} NUMBER</b>"),
        ("5780471598922337683", "🌍", "COUNTRY", f"<b>{html.escape(country)}</b>"),
        ("5352862640592949843", "🔢", "QUANTITY", str(qty)),
        ("5190899075968441286", "💰", "UNIT PRICE", _unit_txt),
        ("5190899075968441286", "💰", "TOTAL PRICE", f"<b>{format_money(total)}</b>"),
    ]).replace("🔢</tg-emoji> CONFIRM", "✅</tg-emoji> CONFIRM")
    send_message(chat_id, card, reply_markup=kb)
    return True

# ---------------- Product bulk (Proxy / VPN / Mail / Meta AI / Social) ----------------
def _bulk_gshop_item(chat_id):
    ctx = _gshop_bulk_ctx.get(chat_id) or {}
    try:
        item = _gshop_catalog()[ctx["idx"]]
        if _gshop_gkey(item) != ctx["gkey"] or str(item.get("plan")) != ctx["plan"]:
            return ctx, None
        return ctx, item
    except Exception:
        return ctx, None

def _bulk_gshop_range(item):
    """(min, cap) allowed for this product: admin limits, product type cap and known stock."""
    lo, hi = _bulk_limits(_gshop_guess_cat(item))
    cap = min(hi, _gshop_max_qty(item))
    try:
        if item.get("stock") is not None:
            cap = min(cap, int(item["stock"]))
    except Exception:
        pass
    return lo, cap

def _bulk_gshop_stepper_view(chat_id, msg_id, qty):
    ctx, item = _bulk_gshop_item(chat_id)
    if not item:
        user_states.pop(chat_id, None)
        _gshop_bulk_ctx.pop(chat_id, None)
        _bulk_swap(chat_id, msg_id, render_body_text("❌ Session expired. Please select the product again."))
        return
    lo, cap = _bulk_gshop_range(item)
    if cap < lo:
        _bulk_swap(chat_id, msg_id, render_body_text(
            f"❌ <b>Not enough stock.</b>\nMinimum order: <b>{lo}</b> | Available: <b>{max(cap, 0)}</b>"),
            _bulk_cancel_kb())
        return
    try:
        qty = int(qty)
    except Exception:
        qty = lo
    qty = max(lo, min(qty, cap))
    ctx.update({"qty": qty, "minq": lo, "maxq": cap})
    user_states.pop(chat_id, None)
    unit = _gshop_final_price(item["price"])
    rows = [("5352838545826420397", "📦", "PRODUCT", f"<b>{html.escape(item['name'])}</b>")]
    if str(item["plan"]).strip().lower() != str(item["name"]).strip().lower():
        rows.append(("5352721946054268944", "📁", "PLAN", html.escape(str(item["plan"]))))
    rows.append(("5190899075968441286", "💰", "PRICE", format_money(unit)))
    rows += [("5352862640592949843", "🔢", "QUANTITY", f"<b>{qty}</b>"),
             ("5190899075968441286", "💰", "TOTAL", f"<b>{format_money(round(unit * qty, 2))}</b>")]
    _bulk_edit_card(chat_id, msg_id, _bulk_plain_card("BULK BUY", rows), _bulk_stepper_kb("bg", qty))

# ---- Admin: Manage Bulk (min/max quantity per section) ----
def _bulk_manage_home(chat_id, msg_id=None):
    lo, hi = _bulk_limits("__all__")
    rows = [[{"text": f"All Services  ({lo}–{hi})", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "bm_all", "style": "success"}]]
    btns = []
    for i, (cat, label) in enumerate(BULK_CATS):
        a, b = _bulk_limits(cat)
        btns.append({"text": f"{label} ({a}–{b})", "callback_data": f"bm_s:{i}", "style": "primary"})
    rows += [btns[i:i + 2] for i in range(0, len(btns), 2)]
    rows.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}])
    text = render_body_text(
        "<b>MANAGE BULK</b>\n━━━━━━━━━━━━━━━━━━\n"
        "Bulk Buy এর Min / Max quantity সেট করুন।\n"
        "• <b>All Services</b> চাপলে Number, Proxy, VPN, Mail, Meta AI, Social সবকিছুতে একসাথে apply হবে।\n"
        "• নির্দিষ্ট service চাপলে শুধু সেটার জন্য।\n"
        f"Default: {BULK_DEFAULT_MIN}–{BULK_DEFAULT_MAX}")
    if msg_id:
        edit_message(chat_id, msg_id, text, reply_markup={"inline_keyboard": rows})
    else:
        send_message(chat_id, text, reply_markup={"inline_keyboard": rows})

def _bulk_manage_service(chat_id, scope, msg_id=None):
    """scope: 'all' or an index into BULK_CATS."""
    if scope == "all":
        key, title, cb = "__all__", "ALL SERVICES", "all"
    else:
        try:
            key = BULK_CATS[int(scope)][0]
        except Exception:
            return _bulk_manage_home(chat_id, msg_id)
        title, cb = _bulk_cat_label(key).upper(), str(int(scope))
    lo, hi = _bulk_limits(key)
    rows = [[{"text": f"Set Min ({lo})", "callback_data": f"bm_f:{cb}:min", "style": "success"},
             {"text": f"Set Max ({hi})", "callback_data": f"bm_f:{cb}:max", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bulk_manage", "style": "danger"}]]
    text = render_body_text(
        f"<b>MANAGE BULK — {html.escape(title)}</b>\n━━━━━━━━━━━━━━━━━━\n"
        f"Min quantity: <b>{lo}</b>\nMax quantity: <b>{hi}</b>")
    if msg_id:
        edit_message(chat_id, msg_id, text, reply_markup={"inline_keyboard": rows})
    else:
        send_message(chat_id, text, reply_markup={"inline_keyboard": rows})

def _country_flag_emoji_id(country, default="5780471598922337683"):
    for _code, fd in (bot_settings.get("premium_flags", {}) or {}).items():
        if not isinstance(fd, dict) or "id" not in fd:
            continue
        iso, name = str(fd.get("iso", "")).upper(), str(fd.get("name", "")).upper()
        c = str(country).upper()
        if c == iso or c == name or (name and (c in name or name in c)):
            return fd["id"]
    return default

def _gshop_bulk_home(chat_id, msg_id=None):
    flat = []
    if _uploaded_services():
        flat.append({"text": "Number", "callback_data": "gshop_bnum", "style": "primary"})
    for row in _gshop_cat_rows("gshop_bcat_"):
        flat.extend(row)
    rows = [flat[i:i + 2] for i in range(0, len(flat), 2)]
    text = f"<b>BULK BUY</b>\n{PEM['pin']} Select a section :" if rows else "<b>BULK BUY</b>\n❌ এই মুহূর্তে কোনো প্রোডাক্ট চালু নেই।"
    rows.append([{"text": "Close", "callback_data": "close_msg", "style": "danger"}])
    _gshop_out(chat_id, msg_id, text, {"inline_keyboard": rows})

def _gshop_bulk_number_services(chat_id, msg_id=None):
    """Number section: uploaded-number services, laid out like the Get Number menu."""
    services = _uploaded_services()
    back = {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "gshop_bhome", "style": "danger"}
    if not services:
        _gshop_out(chat_id, msg_id, "❌ এই মুহূর্তে কোনো নাম্বার স্টক নেই।", {"inline_keyboard": [[back]]})
        return
    c_msg = bot_settings["custom_messages"].get("get_number", {})
    txt = c_msg.get("text", f"{PEM['pin']} Select Service")
    btns = [{"text": f"{sv}", "icon_custom_emoji_id": _service_emoji_id(sv), "callback_data": "mbs:" + sv, "style": "primary"}
            for sv in sorted(services, key=lambda x: x.lower())]
    rows = [btns[i:i + 2] for i in range(0, len(btns), 2)]
    rows.append([back])
    edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": rows})

def _gshop_user_catalog(chat_id, category, msg_id=None, bulk=False):
    back_cb = "gshop_bhome" if bulk else "gshop_home"
    try:
        items = _gshop_catalog()
    except Exception as exc:
        send_message(chat_id, render_body_text("❌ " + html.escape(str(exc))), reply_markup=main_menu(chat_id))
        return
    enabled = _gshop_enabled_map()
    groups = [g for g in _gshop_groups(items, category) if enabled.get(g["key"])]
    if not groups:
        _gshop_out(chat_id, msg_id, "❌ এই ক্যাটাগরিতে এখন কোনো প্রোডাক্ট চালু নেই।",
                   {"inline_keyboard": [[{"text": "Back", "callback_data": back_cb, "style": "danger"}]]})
        return
    prefix = "gshop_bprod_" if bulk else "gshop_prod_"
    rows = [[{"text": g["name"][:60], "callback_data": f"{prefix}{g['key']}", "style": "primary"}] for g in groups[:90]]
    rows.append([{"text": "Back", "callback_data": back_cb, "style": "danger"}])
    title = ("BULK BUY — " if bulk else "BUY PRODUCT — ") + category.upper()
    _gshop_out(chat_id, msg_id, "<b>" + title + "</b>\nপ্রোডাক্ট নির্বাচন করুন:", {"inline_keyboard": rows})

def _gshop_user_product(chat_id, key, msg_id=None, bulk=False):
    back_home = "gshop_bhome" if bulk else "gshop_home"
    try:
        items = _gshop_catalog()
    except Exception as exc:
        send_message(chat_id, render_body_text("❌ " + html.escape(str(exc))), reply_markup=main_menu(chat_id))
        return
    pairs = [(i, x) for i, x in enumerate(items) if _gshop_gkey(x) == key]
    if not pairs or not _gshop_enabled_map().get(key):
        _gshop_out(chat_id, msg_id, "❌ এই প্রোডাক্টটি এখন পাওয়া যাচ্ছে না।",
                   {"inline_keyboard": [[{"text": "Back", "callback_data": back_home, "style": "danger"}]]})
        return
    cat = _gshop_guess_cat(pairs[0][1])
    pairs.sort(key=lambda p: (p[1].get("price") is None, p[1].get("price") or 0))
    item_prefix = "gshop_bitem_" if bulk else "gshop_item_"
    rows = []
    for idx, x in pairs[:90]:
        label = x["plan"]
        if x.get("stock") is not None:
            label += " | " + str(x["stock"])
        if x.get("price") is not None:
            label += " | " + format_money(_gshop_final_price(x["price"]))
        rows.append([{"text": label[:60], "callback_data": f"{item_prefix}{idx}", "style": "primary"}])
    rows.append([{"text": "Back", "callback_data": ("gshop_bcat_" if bulk else "gshop_cat_") + cat, "style": "danger"}])
    _gshop_out(chat_id, msg_id, "<b>" + html.escape(pairs[0][1]["name"]) + "</b>\nপ্ল্যান নির্বাচন করুন:", {"inline_keyboard": rows})

def _gshop_confirm_card(chat_id, msg_id, item, idx, qty=1, bulk=False):
    """Confirm screen in the same table style as My Profile."""
    unit = _gshop_final_price(item["price"])
    total = round(unit * qty, 2)
    bg = "#DCEBFF"
    def row(eid, ch, label, value):
        return f'<tr><td bgcolor="{bg}"><tg-emoji emoji-id="{eid}">{ch}</tg-emoji> <b>{label}</b></td><td>{value}</td></tr>'
    rows = [row("5352838545826420397", "📦", "PRODUCT", f"<b>{html.escape(item['name'])}</b>")]
    if str(item["plan"]).strip().lower() != str(item["name"]).strip().lower():
        rows.append(row("5352721946054268944", "📁", "PLAN", html.escape(item["plan"])))
    if bulk:
        rows += [row("5352862640592949843", "🔢", "QUANTITY", str(qty)),
                 row("5190899075968441286", "💰", "UNIT PRICE", format_money(unit)),
                 row("5190899075968441286", "💰", "TOTAL PRICE", f"<b>{format_money(total)}</b>")]
    else:
        rows.append(row("5190899075968441286", "💰", "PRICE", f"<b>{format_money(total)}</b>"))
    title = "CONFIRM BULK BUY" if bulk else "CONFIRM PRODUCT"
    text = ("__TELEGRAM_RICH_OTP__"
            f'<p><b><tg-emoji emoji-id="5352694861990501856">✅</tg-emoji> {title}</b></p>'
            '<table bordered compact>' + "".join(rows) + '</table>')
    key = _gshop_gkey(item)
    kb = {"inline_keyboard": [
        [{"text": "Confirm Buy", "callback_data": (f"gshop_bbuy_{idx}_{qty}" if bulk else f"gshop_buy_{idx}"),
          "style": "success", "icon_custom_emoji_id": "5352694861990501856"}],
        [{"text": "Back", "callback_data": (f"gshop_bprodn_{key}" if bulk else f"gshop_prodn_{key}"),
          "style": "danger", "icon_custom_emoji_id": "5420618897898381296"}]
    ]}
    send_message(chat_id, text, reply_markup=kb)
    if msg_id:
        try:
            delete_message(chat_id, msg_id)
        except Exception:
            pass

def _gshop_tk(value):
    try:
        s = ("%.2f" % float(value)).rstrip("0").rstrip(".")
    except Exception:
        s = str(value)
    return s + " TK"

def _gshop_time_str():
    from datetime import timedelta, timezone
    return datetime.now(timezone(timedelta(hours=6))).strftime("%Y-%m-%d %I:%M %p")

def _c(value):
    return "<code>" + html.escape(str(value)) + "</code>"

def _gshop_subpkg(ctx):
    if str(ctx.get("plan", "")).strip().lower() == str(ctx.get("name", "")).strip().lower():
        return ""
    return f"📁 Sub Pkg: {html.escape(ctx['plan'])}\n"

def _gshop_item_blocks(cat, lines):
    blocks = []
    for n, raw in enumerate(lines, 1):
        line = str(raw).strip()
        if not line:
            continue
        if cat == "Proxy":
            parts = line.split(":", 3)
            if len(parts) == 4:
                h, p, u, pw = [x.strip() for x in parts]
                blocks.append(f"🏷 Proxy {n}:\n🌐 Host: {_c(h)}\n🔌 Port: {_c(p)}\n👤 User: {_c(u)}\n🔑 Pass: {_c(pw)}\n📋 Full line:\n{_c(line)}")
            else:
                blocks.append(f"🏷 Proxy {n}:\n📋 Full line:\n{_c(line)}")
        else:
            m = re.match(r'^\s*([^\s:|;]+@[^\s:|;]+)\s*([:|;])\s*(.*)$', line)
            if m:
                mail, sep, rest = m.group(1), m.group(2), m.group(3).strip()
                extra = ""
                if cat == "Mail":
                    fields = rest.split(sep)
                    rest, extra = fields[0].strip(), sep.join(fields[1:]).strip()
                b = f"🛒 Item {n}:\n📧 Mail: {_c(mail)}\n🔑 Pass: {_c(rest)}"
                if extra:
                    b += f"\n📋 Full line:\n{_c(line)}"
                blocks.append(b)
            else:
                blocks.append(f"🛒 Item {n}:\n📋 Details:\n{_c(line)}")
    return "\n\n".join(blocks)

def _gshop_delivery_text(ctx, order_id, lines, download_url=None):
    msg = ("✅ <b>DELIVERY SUCCESSFUL!</b>\n───\n"
           f"🧾 Invoice: {_c(order_id)}\n"
           f"🛒 Category: {ctx['cat']}\n"
           f"📦 Package: {html.escape(ctx['name'])}\n"
           + _gshop_subpkg(ctx) +
           f"🔢 Quantity: {ctx.get('qty', 1)}\n"
           f"💰 Total Price: {_gshop_tk(ctx['charged'])}\n"
           f"📅 Time: {_gshop_time_str()}\n───")
    body = _gshop_item_blocks(ctx["cat"], lines)
    if body:
        msg += "\n" + body
    if download_url:
        msg += "\n\n📁 Download: " + html.escape(str(download_url))
    return msg

def _gshop_pending_text(ctx, order_id):
    return ("⏳ <b>ORDER PLACED MANUALLY!</b>\n───────────────\n"
            "Stock was insufficient, so your order has been sent to admins for manual delivery.\n"
            "───────────────\n"
            f"🧾 Invoice: {_c(order_id)}\n"
            f"🔢 Quantity: {ctx.get('qty', 1)}\n"
            f"💰 Deducted: {_gshop_tk(ctx['charged'])}\n"
            f"📦 Package: {html.escape(ctx['name'])}\n"
            + _gshop_subpkg(ctx) +
            "───────────────\nPlease wait for delivery.")

def _gshop_fetch_lines(url):
    """If the API only returns a TXT download link, read the lines so they can be shown as copyable text."""
    try:
        from urllib.parse import urlparse
        headers = {}
        if (urlparse(str(url)).hostname or "").endswith("gshopt.com"):
            headers["Authorization"] = "Bearer " + str(bot_settings.get("guarante_shop_api_key", "") or "").strip()
        r = requests.get(str(url), headers=headers, timeout=15)
        r.raise_for_status()
        return [l.strip() for l in r.text.splitlines() if l.strip()][:5000]
    except Exception:
        return []

def _gshop_send_delivery(chat_id, ctx, order_id, lines, download_url=None, extra=""):
    if not lines and download_url:
        fetched = _gshop_fetch_lines(download_url)
        if fetched:
            lines, download_url = fetched, None
    full = _gshop_delivery_text(ctx, order_id, lines, download_url) + extra
    if len(lines) > 5 or len(full) > 3500:
        head = _gshop_delivery_text(ctx, order_id, [], download_url) + extra + "\n\n📁 All items are attached in the TXT file."
        send_message(chat_id, render_body_text(head), reply_markup=main_menu(chat_id))
        send_document(chat_id, f"{order_id}.txt", "\n".join(str(x) for x in lines))
    else:
        send_message(chat_id, render_body_text(full), reply_markup=main_menu(chat_id))

def _gshop_activity(kind, chat_id, ctx):
    """Activity-group notices for Guarantee Shop purchases."""
    uid = mask_activity_user_id(chat_id)
    name, plan = html.escape(str(ctx.get("name", ""))), html.escape(str(ctx.get("plan", "")))
    qty = ctx.get("qty", 1) or 1
    total = float(ctx.get("charged", 0) or 0)
    head = "━━━━━━━━━━━━━━━━━━\n"
    cat = ctx.get("cat")
    if cat == "VPN":
        if kind == "placed":
            title, tail = "⏳ <b>VPN ORDER PLACED</b>\n", "\nWaiting for delivery..."
        else:
            title, tail = "✅ <b>VPN DELIVERY SUCCESSFUL!</b>\n", ""
        text = (title + head + f"📍 <b>User ID:</b> <code>{uid}</code>\n"
                + ("🛒 <b>Category:</b> VPN\n" if kind != "placed" else "")
                + f"📦 <b>Package:</b> {name}\n📁 <b>Sub Pkg:</b> {plan}\n"
                f"🔢 <b>Quantity:</b> {qty}\n💰 <b>Total Cost:</b> {format_money(total)}" + tail)
    elif cat == "Mail":
        if kind == "placed":
            return
        text = ("📧 <b>MAIL PURCHASED</b>\n" + head + f"📍 <b>User ID:</b> <code>{uid}</code>\n"
                f"📦 <b>Mail:</b> {name}\n🔢 <b>Quantity:</b> {qty}\n"
                f"💸 <b>Price:</b> {format_money(total / qty)}\n💰 <b>Total Cost:</b> {format_money(total)}")
    else:
        if kind == "placed":
            return  # proxy is announced when it is delivered
        text = ("📱 <b>PROXY PURCHASED</b>\n" + head + f"📍 <b>User ID:</b> <code>{uid}</code>\n"
                f"🌐 <b>Proxy:</b> {name}\n💬 <b>Sub pkg:</b> {plan}\n📱 <b>Quantity:</b> {qty}\n"
                f"💸 <b>Price:</b> {format_money(total / qty)}\n💰 <b>Total Cost:</b> {format_money(total)}")
    _activity_group_notify(text)

_gshop_debug_seen = set()

def _gshop_debug_notify(item, sent, exc, target=None):
    """When the provider answers invalid_request, send the owner the exact catalogue entry and what was
    sent, so the mismatch can be fixed. Once per product/plan per run. Contains no API key."""
    try:
        k = _gshop_gkey(item) + "|" + str(item.get("plan"))
        if target is None:
            if k in _gshop_debug_seen:
                return
            _gshop_debug_seen.add(k)
        raw = json.dumps({"sent": sent, "catalog_item": item.get("raw"), "catalog_product": item.get("prod_raw")},
                         ensure_ascii=False, default=str)[:2500]
        send_message(target or OWNER_ID, "<b>GSHOP DEBUG</b> (" + html.escape(str(exc)[:120]) + ")\n<pre>"
                     + html.escape(raw) + "</pre>")
    except Exception as e:
        print("[GSHOP] debug notify failed:", e)

def _gshop_buy_mail(item, qty):
    """`buy` expects the exact catalogue product name. Try the name variants the catalogue
    exposes (first success wins); a failed buy is never charged by the provider."""
    raws = [item.get("raw") or {}, item.get("prod_raw") or {}]
    names, seen = [], set()
    for src in raws:
        for k in ("product", "product_name", "name", "title", "slug", "key", "id"):
            v = src.get(k) if isinstance(src, dict) else None
            if v is not None and not isinstance(v, (dict, list)) and str(v).strip() and str(v).strip() not in seen:
                seen.add(str(v).strip()); names.append(str(v).strip())
    for v in (item.get("name"), item.get("plan")):
        if v and str(v).strip() not in seen:
            seen.add(str(v).strip()); names.append(str(v).strip())
    last = None
    attempts = []
    def _soft(exc):
        code = str(getattr(exc, "api_code", "") or str(exc)).lower()
        return any(w in code for w in ("invalid", "not_found", "unavailable"))
    # Attempt list: (action, body). Name based `buy` first, then id based variants.
    plan = []
    for nm in names or [str(item.get("name", ""))]:
        for extra in ({"format": "txt"}, {}):
            body = {"product": nm, "qty": int(qty)}
            body.update(extra)
            plan.append(("buy", body))
    for action, body in plan:
        try:
            return _gshop_request(action, "POST", body)
        except RuntimeError as exc:
            last = exc
            attempts.append(f"{action}({','.join(body.keys())}): {str(exc)[:80]}")
            print(f"[GSHOP] {action} failed with {list(body.keys())}: {exc}")   # no API key is logged
            if not _soft(exc):
                raise  # real problem (balance, stock, rate limit...) - don't keep guessing
    if last is not None:
        print("[GSHOP] all buy attempts failed for", item.get("name"), "|", " || ".join(attempts)[:900])
    raise last or RuntimeError("buy failed")

def _gshop_buy(chat_id, idx, qty=1, expect=None):
    try:
        items = _gshop_catalog()
        item = items[int(idx)]
        qty = max(1, int(qty))
        if expect and (_gshop_gkey(item) != expect[0] or str(item.get("plan")) != expect[1]):
            raise RuntimeError("প্রোডাক্ট লিস্ট আপডেট হয়েছে, আবার সিলেক্ট করুন।")
        if not _gshop_is_enabled(item):
            raise RuntimeError("এই প্রোডাক্টটি বর্তমানে বন্ধ আছে।")
        price = item.get("price")
        is_mail = _gshop_guess_cat(item) == "mail"
        if (not item.get("id") and not is_mail) or not item.get("plan") or price is None or price <= 0:
            raise RuntimeError("এই প্রোডাক্টের product_id / plan / price API response-এ নেই; অর্ডার করা যাচ্ছে না।")
        total = round(_gshop_final_price(price) * qty, 2)
        balance = float(get_user(chat_id).get("balance", 0) or 0)
        if balance < total:
            send_message(chat_id, render_body_text(
                f"{PEM['no']} <b>পর্যাপ্ত ব্যালেন্স নেই</b>\n"
                f"প্রয়োজন: <b>{format_money(total)}</b>\n"
                f"বর্তমান ব্যালেন্স: <b>{format_money(balance)}</b>"
            ), reply_markup={"inline_keyboard": [
                [{"text": "Deposit", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "deposit_open", "style": "success"}],
                [{"text": "Back", "icon_custom_emoji_id": "5420618897898381296", "callback_data": "close_msg", "style": "danger"}]
            ]})
            return
        # Charge locally first; restore the balance if the provider rejects the order.
        update_balance(chat_id, -total)
        try:
            if is_mail:
                result = _gshop_buy_mail(item, qty)
            else:
                result = _gshop_request("buy_proxy", "POST", {"product_id": item["id"], "data": item["plan"], "qty": qty})
        except Exception as _exc:
            update_balance(chat_id, total)
            _st = item.get("stock")
            if is_mail and _st is not None and _st < qty and "invalid" in (str(getattr(_exc, "api_code", "")) + str(_exc)).lower():
                _gshop_catalog(force=True)
                raise RuntimeError("এই প্রোডাক্টের স্টক শেষ বা কম আছে (স্টক: %d)। পরে চেষ্টা করুন।" % _st)
            if "invalid" in (str(getattr(_exc, "api_code", "")) + str(_exc)).lower():
                _gshop_debug_notify(item, {"action": "buy" if is_mail else "buy_proxy", "product_id": item.get("id"),
                                           "data/plan": item.get("plan"), "name": item.get("name"), "qty": qty}, _exc,
                                   target=chat_id if is_admin(chat_id) else None)
            raise
        if not isinstance(result, dict):
            result = {}
        order_id = _gshop_text(result, ("order_id", "id"), "N/A")
        ctx = {"cat": _gshop_cat_label(item), "name": item["name"],
               "plan": item["plan"], "qty": qty, "charged": total}
        delivered = result.get("items") if isinstance(result.get("items"), list) else []
        download_url = result.get("download_url")
        if delivered or download_url:
            _gshop_send_delivery(chat_id, ctx, order_id, delivered, download_url)
            _gshop_activity("delivered", chat_id, ctx)
            msg = None
        else:
            orders = bot_settings.setdefault("gshop_orders", {})
            orders[str(order_id)] = {"chat_id": chat_id, "cat": ctx["cat"], "name": ctx["name"], "plan": ctx["plan"],
                                     "qty": qty, "charged": total, "provider_amount": price * qty, "created": time.time()}
            save_db()
            msg = _gshop_pending_text(ctx, order_id)
            _gshop_activity("placed", chat_id, ctx)
        if msg:
            send_message(chat_id, render_body_text(msg), reply_markup=main_menu(chat_id))
    except Exception as exc:
        send_message(chat_id, render_body_text("❌ অর্ডার সম্পন্ন হয়নি: " + html.escape(str(exc)[:250])), reply_markup=main_menu(chat_id))

def gshop_order_poller():
    """Follow pending Guarantee Shop orders; deliver the result or refund the user."""
    final_states = ("fulfilled", "completed", "partially_refunded", "refunded")
    while True:
        try:
            orders = bot_settings.get("gshop_orders") or {}
            if orders and str(bot_settings.get("guarante_shop_api_key", "") or "").strip():
                for oid, info in list(orders.items()):
                    try:
                        res = _gshop_request("get_order", params={"order_id": oid})
                    except Exception:
                        if time.time() - float(info.get("created", 0) or 0) > 7 * 86400:
                            orders.pop(oid, None); save_db()
                        time.sleep(1.2)
                        continue
                    o = res.get("order") if isinstance(res, dict) and isinstance(res.get("order"), dict) else res
                    if not isinstance(o, dict):
                        continue
                    state = str(o.get("state") or o.get("status") or "").lower()
                    if state not in final_states and not o.get("is_final"):
                        time.sleep(1.2)
                        continue
                    orders.pop(oid, None)
                    save_db()
                    ctx = {"cat": info.get("cat", "Proxy"), "name": info.get("name", ""), "plan": info.get("plan", ""),
                           "qty": info.get("qty", 1), "charged": info.get("charged", 0)}
                    lines = o.get("items") if isinstance(o.get("items"), list) else []
                    refund_local = 0.0
                    if state == "refunded":
                        refund_local = float(info.get("charged", 0) or 0)
                    elif state == "partially_refunded":
                        try:
                            pa = float(info.get("provider_amount") or 0)
                            ra = float(o.get("refunded_amount") or (o.get("refund") or {}).get("amount") or 0)
                            if pa > 0 and ra > 0:
                                refund_local = round(float(info.get("charged", 0)) * min(1.0, ra / pa), 2)
                        except Exception:
                            refund_local = 0.0
                    if info.get("api_user_id"):
                        api_uid = int(info["api_user_id"])
                        if refund_local > 0:
                            update_balance(api_uid, refund_local)
                        api_user = get_user(api_uid)
                        api_orders = api_user.get("api_orders", []) if isinstance(api_user.get("api_orders"), list) else []
                        for api_order in api_orders:
                            if str(api_order.get("order_id")) == str(oid):
                                api_order["status"] = "refunded" if state == "refunded" else (
                                    "partially_refunded" if state == "partially_refunded" else "completed")
                                api_order["items"] = lines
                                api_order["download_url"] = str(o.get("download_url") or api_order.get("download_url") or "")
                                api_order["refund_amount"] = refund_local
                                api_order["updated_at"] = datetime.now().isoformat(timespec="seconds")
                                break
                        api_user["api_orders"] = api_orders
                        db.collection("users").document(str(api_uid)).set({"api_orders": api_orders}, merge=True)
                        user_cache[api_uid] = api_user
                        save_db()
                        time.sleep(1.2)
                        continue

                    chat_id = info["chat_id"]
                    if refund_local > 0:
                        update_balance(chat_id, refund_local)
                    if state == "refunded":
                        msg = ("❌ <b>ORDER REFUNDED</b>\n───\n"
                               f"🧾 Invoice: {html.escape(str(oid))}\n"
                               f"📦 Package: {html.escape(ctx['name'])}\n"
                               f"📁 Sub Pkg: {html.escape(ctx['plan'])}\n"
                               f"💰 Refunded: {_gshop_tk(refund_local)}\n───\n"
                               "ডেলিভারি করা সম্ভব হয়নি, টাকা আপনার ব্যালেন্সে ফেরত দেওয়া হয়েছে।")
                    else:
                        extra = f"\n\n💰 Refunded: {_gshop_tk(refund_local)}" if refund_local > 0 else ""
                        msg = None
                        try:
                            _gshop_send_delivery(chat_id, ctx, oid, lines, o.get("download_url"), extra)
                        except Exception:
                            pass
                        _gshop_activity("delivered", chat_id, ctx)
                    if msg:
                        try:
                            send_message(chat_id, render_body_text(msg), reply_markup=main_menu(chat_id))
                        except Exception:
                            pass
                    time.sleep(1.2)
        except Exception:
            pass
        time.sleep(15)

KB_COLOR_BUTTONS = ["Get Number", "Buy Product", "Bulk Buy", "My Profile", "Deposit",
                    "Get API", "Support", "Refer & Earn", "Admin Panel"]
KB_COLOR_DEFAULTS = {"Get Number": "green", "Buy Product": "green", "Bulk Buy": "red", "My Profile": "blue",
                     "Deposit": "blue", "Get API": "blue", "Support": "blue", "Refer & Earn": "red", "Admin Panel": "red"}
KB_COLOR_STYLE = {"white": None, "blue": "primary", "green": "success", "red": "danger"}
KB_COLOR_LABEL = {"white": "⚪ White", "blue": "🔵 Blue", "green": "🟢 Green", "red": "🔴 Red"}

def _kb_color(text):
    name = (bot_settings.get("reply_keyboard_colors") or {}).get(text)
    return name if name in KB_COLOR_STYLE else KB_COLOR_DEFAULTS.get(text, "blue")

def keyboard_color_menu_keyboard():
    rows = []
    for i, t in enumerate(KB_COLOR_BUTTONS):
        name = _kb_color(t)
        b = {"text": f"{'Buy Number' if t == 'Get Number' else t} • {KB_COLOR_LABEL[name]}", "callback_data": f"kbc_sel:{i}"}
        if KB_COLOR_STYLE[name]:
            b["style"] = KB_COLOR_STYLE[name]
        rows.append([b])
    rows.append([{"text": "Reset Colors", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "kbc_reset", "style": "success"}])
    rows.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "primary"}])
    return {"inline_keyboard": rows}

def keyboard_color_pick_keyboard(idx):
    btns = []
    for name in ("white", "blue", "green", "red"):
        b = {"text": KB_COLOR_LABEL[name], "callback_data": f"kbc_set:{idx}:{name}"}
        if KB_COLOR_STYLE[name]:
            b["style"] = KB_COLOR_STYLE[name]
        btns.append(b)
    return {"inline_keyboard": [btns[:2], btns[2:],
            [{"text": "Default", "callback_data": f"kbc_set:{idx}:default", "style": "primary"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "kbc_menu", "style": "danger"}]]}

def main_menu(user_id):
    rk = bot_settings.get("reply_keyboard_emojis", {})
    default_ids = {
        "Get Number": "5337132498965010628",
        "Refer & Earn": "5420396762189831222",
        "My Profile": "5352861489541714456",
        "Bulk Buy": "5353001161878182134",
        "Deposit": "5190899072186831286",
        "Get API": "5197288647275071607",
        "Support": "5420145051336485498",
        "Admin Panel": "5420155432272438703",
        "Buy Product": "5352838545826420397",
    }
    def rb(text, style, label=None):
        b = {"text": label or text}
        if text in KB_COLOR_DEFAULTS:           # admin-set color (Menu Design -> Keyboard Color)
            style = KB_COLOR_STYLE.get(_kb_color(text), style)
        if style:                       # style=None -> Telegram's default (white) button
            b["style"] = style
        emoji_id = rk.get(text) or default_ids.get(text)
        if emoji_id and str(emoji_id).isdigit():
            b["icon_custom_emoji_id"] = str(emoji_id)
        return b
    kb = [
        [rb("Get Number", "success", label="Buy Number"), rb("Buy Product", "success")],
        [rb("Bulk Buy", "danger")],
        [rb("My Profile", "primary"), rb("Deposit", "primary")],
        [rb("Get API", "primary"), rb("Support", "primary")]
    ]
    if str(user_id) in {str(x) for x in bot_settings.get("refer_managers", {})}:
        kb.append([rb("Refer & Earn", "danger")])
    if is_admin(user_id):
        kb.append([rb("Admin Panel", "danger")])
    return {"keyboard": kb, "resize_keyboard": True}

def user_profile_keyboard():
    return {"inline_keyboard": [
        [{"text": "My Order", "icon_custom_emoji_id": "5352597830089347330", "callback_data": "my_orders_0", "style": "primary"},
         {"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
    ]}

def my_orders_page(user_id, page=0):
    orders = [r for r in paid_sessions.values() if str(r.get("user")) == str(user_id)]
    orders.sort(key=lambda r: float(r.get("time", 0) or 0), reverse=True)
    page_size = 5
    total_pages = max(1, (len(orders) + page_size - 1) // page_size)
    page = max(0, min(int(page), total_pages - 1))
    chunk = orders[page * page_size:(page + 1) * page_size]
    body = '<p><b><tg-emoji emoji-id="5352597830089347330">🚀</tg-emoji> MY ORDERS</b></p>'
    if not chunk:
        body += "<p>No orders found.</p>"
    for i, rec in enumerate(chunk, page * page_size + 1):
        num = str(rec.get("num", ""))
        if not num.startswith("+"):
            num = "+" + num
        service = str(rec.get("service") or "Unknown")
        country = str(rec.get("country") or "Unknown")
        otp = str(rec.get("otp") or "").strip()
        try:
            iso = resolve_number_iso(num, country)
            flag = get_premium_flag_html_by_iso(iso) if iso != "XX" else get_uploaded_country_flag_html(country)
        except Exception:
            flag = ""
        _app_name, app_icon = get_service_info_html(service)
        rows = [
            ("5352862640592949843", "🔢", "ORDER", f"<b>#{i}</b>"),
            ("5337132498965010628", "📱", "SERVICE", f"{app_icon or ''} <b>{html.escape(str(_app_name or service))}</b>"),
            ("5780471598922337683", "🌍", "COUNTRY", f"{flag} <b>{html.escape(country)}</b>"),
            ("5352861489541714456", "📞", "NUMBER", f"<code>{html.escape(num)}</code>"),
            ("5190899075968441286", "💰", "PRICE", f"<b>{format_money(rec.get('price', 0))}</b>"),
            ("5353022963132174959", "🔐", "OTP", f"<code>{html.escape(otp)}</code>" if otp else "Empty"),
            ("5352694861990501856", "✅", "STATUS", html.escape(str(rec.get("status", "unknown")).title())),
        ]
        body += _info_table_card("", rows)[len("__TELEGRAM_RICH_OTP__"):]
    body += f"<p><i>Page {page + 1}/{total_pages} • Total orders: {len(orders)}</i></p>"
    kb, nav = [], []
    if page > 0:
        nav.append({"text": "Previous", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"my_orders_{page-1}", "style": "primary"})
    if page + 1 < total_pages:
        nav.append({"text": "Next", "icon_custom_emoji_id": "5337132498965010628", "callback_data": f"my_orders_{page+1}", "style": "success"})
    if nav:
        kb.append(nav)
    kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    return "__TELEGRAM_RICH_OTP__" + body, {"inline_keyboard": kb}

def _is_refer_manager(user_id):
    return str(user_id) in {str(x) for x in bot_settings.get("refer_managers", {})}

def get_user_profile_text(user_id):
    u = get_user(user_id)
    name = u.get("profile_name") or "User"
    username = u.get("username") or "Not set"
    balance = float(u.get("balance", 0) or 0)
    total_otp = int(u.get("total_otps", 0) or 0)
    username_value = f"@{html.escape(str(username).lstrip('@'))}" if username != 'Not set' else 'Not set'
    rows = [
        ("5352861489541714456", "👤", "NAME", f"<b>{html.escape(str(name))}</b>"),
        ("5192739271886282680", "🔗", "USERNAME", username_value),
        ("5192739271886282680", "🆔", "USER ID", f"<code>{int(user_id)}</code>"),
        ("5190899075968441286", "💰", "BALANCE", f"<b>{format_money(balance)}</b>"),
        ("5352694861990501856", "✅", "TOTAL OTP", str(total_otp)),
    ]
    # Referral rows are only for users who have refer access.
    if _is_refer_manager(user_id):
        total_ref = int(u.get("total_refers", 0) or 0)
        ref_income = float(u.get("ref_income", total_ref * float(bot_settings.get("refer_reward", 0.0))) or 0)
        rows.append(("5352861489541714456", "👥", "TOTAL REFERRED", str(total_ref)))
        rows.append(("5190899075968441286", "💰", "REFERRAL INCOME", format_money(ref_income)))
    return _info_table_card("", rows, footer_html="<i>Your account information</i>")


def _phone_html(phone):
    """Escape a (possibly masked) number but keep premium <tg-emoji> mask tags intact."""
    parts = re.split(r'(<tg-emoji emoji-id="\d+">.*?</tg-emoji>)', str(phone or ""), flags=re.S)
    return "".join(p if p.startswith("<tg-emoji ") else html.escape(p) for p in parts)


def build_reference_otp_card(service, phone, iso, otp, group=False, charged=None, sms_text=""):
    """Build the same compact Rich Table layout used by the reference file."""
    service = str(service or "UNKNOWN")
    iso = str(iso or "XX").upper()
    phone = str(phone or "")
    if phone and not phone.startswith("+"):
        phone = "+" + phone
    service_html = html.escape(service).upper()
    flag_html = get_premium_flag_html_by_iso(iso)
    country_name = html.escape(str(get_flag_info_html(iso, return_full_name=True) or iso or "Unknown"))
    app_full_name, app_icon_html = get_service_info_html(service)
    app_html = app_icon_html or "📱"
    label_bg = "#DCEBFF"
    if group:
        def _pe(char):
            eid = GLOBAL_BODY_EMOJIS.get(char)
            return f'<tg-emoji emoji-id="{eid}">{char}</tg-emoji>' if eid else char
        otp_value = str(otp or "N/A")
        source_message = str(sms_text or "").strip()
        if source_message:
            source_message = re.sub(r"\s+", " ", source_message)
            if len(source_message) > 220:
                source_message = source_message[:217] + "..."
        else:
            source_message = f"Your code is {otp_value}"
        service_label = html.escape(service.upper())
        _lang_code = str(detect_language(sms_text) or "#EN").upper()
        _lang_name = LANG_MAP.get(_lang_code, _lang_code.lstrip("#"))
        gray = "#E6E6E6"
        return (
            "__TELEGRAM_RICH_OTP__"
            '<table bordered compact>'
            f'<tr><td bgcolor="{gray}"><b>{_pe("💎")} SERVICE</b></td><td>{app_icon_html or "📱"} <b>{service_label}</b></td></tr>'
            f'<tr><td bgcolor="{gray}"><b>{_pe("🌍")} COUNTRY</b></td><td>{flag_html} <b>{country_name.upper()}</b></td></tr>'
            f'<tr><td bgcolor="{gray}"><b>{_pe("📱")} NUMBER</b></td><td><b>{_phone_html(phone)}</b></td></tr>'
            f'<tr><td bgcolor="{gray}"><b>{_pe("🌐")} LANGUAGE</b></td><td><b>{html.escape(_lang_name.upper())}</b></td></tr>'
            f'<tr><td bgcolor="{gray}"><b>{_pe("🔢")} OTP</b></td><td><b>{html.escape(otp_value)}</b></td></tr>'
            '</table>'
            f'<blockquote>{_pe("💬")} <b>#{service_label}:</b> <span style="color:green">{html.escape(source_message)}</span></blockquote>'
        )
    return (
        "__TELEGRAM_RICH_OTP__"
        '<p><b><tg-emoji emoji-id="5352694861990501856">✅</tg-emoji> NEW OTP RECEIVED</b></p>'
        '<table bordered compact>'
        f'<tr><td bgcolor="{label_bg}"><tg-emoji emoji-id="5337132498965010628">📱</tg-emoji> <b>SERVICE</b></td><td>{app_html} <b>{service_html}</b></td></tr>'
        f'<tr><td bgcolor="{label_bg}"><tg-emoji emoji-id="5780471598922337683">🌍</tg-emoji> <b>COUNTRY</b></td><td>{flag_html} <b>{country_name.upper()}</b></td></tr>'
        f'<tr><td bgcolor="{label_bg}"><tg-emoji emoji-id="5352861489541714456">📞</tg-emoji> <b>NUMBER</b></td><td><code>{html.escape(phone)}</code></td></tr>'
        '</table>'
    )


def get_admin_text():
    users_count = len(all_known_users)
    total_files = len(number_batches)
    live = [b for b in number_batches.values() if b.get("numbers")]
    available_nums = sum(len(b["numbers"]) for b in live)
    services = {str(b.get("service", "")).strip().casefold() for b in live if str(b.get("service", "")).strip()}
    countries = {str(b.get("country", "")).strip().casefold() for b in live if str(b.get("country", "")).strip()}
    proxy_count = vpn_count = 0
    try:
        for product in _gshop_catalog():
            if not _gshop_is_enabled(product):
                continue
            cat = _gshop_guess_cat(product)
            if cat == "vpn":
                vpn_count += 1
            elif cat == "proxy":
                proxy_count += 1
    except Exception:
        pass
    ratio = (available_nums / total_uploaded_stats) if total_uploaded_stats else 0
    filled = max(0, min(10, int(round(ratio * 10))))
    bar = "█" * filled + "░" * (10 - filled)
    rows = [
        ("5352861489541714456", "👤", "USERS", f"<b>{users_count}</b>"),
        ("5337132498965010628", "📱", "SERVICE", f"<b>{len(services)}</b>"),
        ("5780471598922337683", "🌍", "COUNTRY", f"<b>{len(countries)}</b>"),
        ("5352862640592949843", "🔢", "NUMBERS", f"<b>{total_uploaded_stats}</b>"),
        ("5336972142066047577", "🌐", "PROXY", f"<b>{proxy_count}</b>"),
        ("5353022963132174959", "🔐", "VPN", f"<b>{vpn_count}</b>"),
        ("5352721946054268944", "📁", "FILES", f"<b>{total_files}</b>"),
        ("5352694861990501856", "✅", "ASSIGNED", f"<b>{total_assigned_stats}</b>"),
        ("5352597830089347330", "🚀", "AVAILABLE", f"<b>{available_nums}</b>"),
        ("5352877703043258544", "📊", "STOCK LEVEL", f"<code>{bar}</code> {available_nums} free"),
    ]
    table = _info_table_card("", rows)[len("__TELEGRAM_RICH_OTP__"):]
    return ("__TELEGRAM_RICH_OTP__"
            '<p><b><tg-emoji emoji-id="5353032893096567467">📊</tg-emoji> ADMIN CONTROL PANEL <tg-emoji emoji-id="5353032893096567467">📊</tg-emoji></b></p>'
            '<p><b><tg-emoji emoji-id="5352877703043258544">📊</tg-emoji> DATABASE OVERVIEW</b></p>'
            + table)

def send_file_document(chat_id, filename, file_bytes):
    url = f"{BASE_URL}/sendDocument"
    try:
        response = requests.post(url, data={"chat_id": chat_id},
                                 files={"document": (filename, file_bytes, "application/zip")},
                                 timeout=30)
        return response.ok and bool((response.json() or {}).get("ok"))
    except:
        return False

def create_database_backup():
    # Save the latest stock/settings snapshot before packaging both databases.
    save_db()
    mem = io.BytesIO()
    with db.lock:
        with zipfile.ZipFile(mem, "w", zipfile.ZIP_DEFLATED) as z:
            for filename in ["bot_data.json", "local_db.json", "users_list.json"]:
                if os.path.exists(filename):
                    z.write(filename, arcname=filename)
    mem.seek(0)
    return mem.getvalue()


def _admin_recipients():
    ids = {int(OWNER_ID)}
    for value in bot_settings.get("admins", []) or []:
        try:
            ids.add(int(value))
        except (TypeError, ValueError):
            pass
    return sorted(ids)


def build_admin_statistics_text():
    users = []
    try:
        users = [doc.to_dict() or {} for doc in db.collection("users").stream()]
    except Exception:
        users = list(user_cache.values())
    total_users = len(users) if users else len(all_known_users)
    total_balance = sum(float(u.get("balance", 0) or 0) for u in users)
    total_otps = sum(int(u.get("total_otps", 0) or 0) for u in users)
    total_refers = sum(int(u.get("total_refers", 0) or 0) for u in users)
    api_users = sum(1 for u in users if u.get("api_key") and u.get("api_enabled", True))
    api_orders = [o for u in users for o in (u.get("api_orders", []) if isinstance(u.get("api_orders"), list) else [])]
    available_numbers = sum(1 for b in number_batches.values() for n in b.get("numbers", [])
                             if isinstance(n, dict) and n.get("url") and not n.get("used_by") and not n.get("shares"))
    enabled_proxy = enabled_vpn = 0
    try:
        for product in _gshop_catalog():
            if not _gshop_is_enabled(product):
                continue
            if _gshop_guess_cat(product) == "vpn":
                enabled_vpn += 1
            elif _gshop_guess_cat(product) == "proxy":
                enabled_proxy += 1
    except Exception:
        pass
    pending_gshop = len(bot_settings.get("gshop_orders", {}) or {})
    ledger = db.data.get("collections", {}).get("securepay_transactions", {})
    deposits = [v for k, v in ledger.items() if not str(k).startswith("trx:") and isinstance(v, dict) and v.get("credited")]
    deposit_total = sum(float(x.get("amount", 0) or 0) for x in deposits)
    completed_api = sum(1 for x in api_orders if str(x.get("status", "")).lower() in ("completed", "fulfilled"))
    refunded_api = sum(1 for x in api_orders if "refund" in str(x.get("status", "")).lower())
    return render_body_text(
        f"{PEM['graph']} <b>BOT STATISTICS</b>\n━━━━━━━━━━━━━━━━━━\n"
        f"{PEM['user']} Total Users: <b>{total_users}</b>\n"
        f"{PEM['money']} Users Balance: <b>{format_money(total_balance)}</b>\n"
        f"{PEM['ok']} Total OTP: <b>{total_otps}</b>\n"
        f"{PEM['user']} Total Referrals: <b>{total_refers}</b>\n"
        f"{PEM['money']} Total Deposits: <b>{format_money(deposit_total)}</b> ({len(deposits)} credited)\n"
        f"{PEM['phone']} Uploaded Number Stock: <b>{total_uploaded_stats}</b>\n"
        f"{PEM['ok']} Assigned Numbers: <b>{total_assigned_stats}</b>\n"
        f"{PEM['rocket']} Available Numbers: <b>{available_numbers}</b>\n"
        f"{PEM['file']} Enabled Proxy Products: <b>{enabled_proxy}</b> | VPN: <b>{enabled_vpn}</b>\n"
        f"{PEM['lock']} Active API Users: <b>{api_users}</b>\n"
        f"{PEM['graph']} API Orders: <b>{len(api_orders)}</b> | Completed: <b>{completed_api}</b> | Refunded: <b>{refunded_api}</b>\n"
        f"{PEM['star']} Pending Provider Orders: <b>{pending_gshop}</b>\n"
        f"{PEM['file']} Number Batches: <b>{len(number_batches)}</b>"
    )


def _build_24h_summary_text():
    from datetime import timedelta, timezone
    now = datetime.now(timezone(timedelta(hours=6)))
    cutoff = now.timestamp() - 86400
    ledger = db.data.get("collections", {}).get("securepay_transactions", {})
    day_deposits = [x for k, x in ledger.items()
                    if not str(k).startswith("trx:") and isinstance(x, dict) and x.get("credited")
                    and float(x.get("credited_at_ts", 0) or 0) >= cutoff]
    users = []
    try:
        users = [doc.to_dict() or {} for doc in db.collection("users").stream()]
    except Exception:
        users = list(user_cache.values())
    orders = [o for u in users for o in (u.get("api_orders", []) if isinstance(u.get("api_orders"), list) else [])]
    day_orders = [o for o in orders if float(o.get("created_ts", 0) or 0) >= cutoff]
    return render_body_text(
        f"{PEM['graph']} <b>LAST 24 HOURS SUMMARY</b>\n"
        f"🗓 {now.strftime('%d %b %Y, %I:%M %p')} (Bangladesh Time)\n━━━━━━━━━━━━━━━━━━\n"
        f"{PEM['user']} Total Users: <b>{len(users) if users else len(all_known_users)}</b>\n"
        f"{PEM['money']} Deposits (24h): <b>{format_money(sum(float(x.get('amount', 0) or 0) for x in day_deposits))}</b>\n"
        f"{PEM['money']} Deposit Transactions: <b>{len(day_deposits)}</b>\n"
        f"{PEM['file']} API Orders (24h): <b>{len(day_orders)}</b>\n"
        f"{PEM['phone']} Total Numbers Uploaded: <b>{total_uploaded_stats}</b>\n"
        f"{PEM['ok']} Numbers Assigned: <b>{total_assigned_stats}</b>\n"
        f"{PEM['rocket']} Current Available Stock: <b>{sum(len(b.get('numbers', [])) for b in number_batches.values())}</b>"
    )


def automatic_daily_jobs():
    """Bangladesh-time schedule: 23:59 summary, 00:00 and 12:00 database backups."""
    from datetime import timedelta, timezone
    tz = timezone(timedelta(hours=6))
    while True:
        try:
            now = datetime.now(tz)
            date_key = now.strftime("%Y-%m-%d")
            jobs = bot_settings.setdefault("_automatic_job_runs", {})
            recipients = _admin_recipients()

            if now.hour == 23 and now.minute >= 59:
                job_key = "summary_" + date_key
                delivered = set(str(x) for x in jobs.get(job_key, []))
                body = _build_24h_summary_text()
                for admin_id in recipients:
                    if str(admin_id) in delivered:
                        continue
                    result = send_message(admin_id, body)
                    if result and result.get("ok"):
                        delivered.add(str(admin_id))
                        jobs[job_key] = sorted(delivered)
                        save_db()
                    time.sleep(0.25)

            if (now.hour == 0 and now.minute <= 4) or (now.hour == 12 and now.minute <= 4):
                stamp = now.strftime("%Y-%m-%d %H:00")
                job_key = "database_" + stamp
                delivered = set(str(x) for x in jobs.get(job_key, []))
                if len(delivered) < len(recipients):
                    backup = create_database_backup()
                    filename = f"database_backup_{now.strftime('%Y%m%d_%H%M')}.zip"
                    for admin_id in recipients:
                        if str(admin_id) in delivered:
                            continue
                        if send_file_document(admin_id, filename, backup):
                            delivered.add(str(admin_id))
                            jobs[job_key] = sorted(delivered)
                            save_db()
                        time.sleep(0.4)
        except Exception as exc:
            print(f"Automatic daily job error: {type(exc).__name__}: {exc}")
        time.sleep(20)


def database_keyboard():
    return {"inline_keyboard": [
        [{"text": "Download Database", "icon_custom_emoji_id": "5352721946054268944", "callback_data": "db_download", "style": "success"}],
        [{"text": "Upload Database", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "db_upload", "style": "primary"}],
        [{"text": "Clear All Data", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "db_clear_confirm", "style": "danger"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}]
    ]}

def reset_all_database_data():
    global db, bot_settings, number_batches, used_numbers_list
    global total_uploaded_stats, total_assigned_stats, recent_traffic
    global processed_otps, assigned_number_rates, all_known_users
    try:
        for filename in ["bot_data.json", "local_db.json", "users_list.json"]:
            if os.path.exists(filename):
                os.remove(filename)
    except:
        pass
    number_batches = {}
    used_numbers_list = []
    total_uploaded_stats = 0
    total_assigned_stats = 0
    recent_traffic = []
    processed_otps = set()
    assigned_number_rates = {}
    all_known_users = set()
    user_cache.clear()
    paid_sessions.clear()
    paid_user_current.clear()
    # Recreate the local store and restore default settings.
    db = LocalStore()
    bot_settings.clear()
    bot_settings.update({
        "admins": [OWNER_ID], "special_users": [], "fw_groups": [],
        "otp_link": "https://t.me/your_otp_group",
        "cooldown": 10, "num_req": 1, "num_share": 1,
        "support_link": "https://t.me/your_support", "support_button_name": "Support",
        "fj_on": False, "fj_channels": [], "console_otp": False,
        "deposit_gateways": [], "deposit_requests": [], "usd_to_bdt_rate": 125.0,
        "currency_mode": "BDT", "maintenance_mode": False,
        "maintenance_description": "The bot is currently under maintenance. Please try again later.",
        "deposit_referral_percent": 5.0,
        "country_prefix_map": {},
        "premium_flags": DEFAULT_PREMIUM_FLAGS.copy() if "DEFAULT_PREMIUM_FLAGS" in globals() else {},
        "premium_apps": DEFAULT_PREMIUM_APPS.copy() if "DEFAULT_PREMIUM_APPS" in globals() else {},
        "mask_emoji": {"id": "", "char": "DXA"},
        "custom_messages": DEFAULT_CUSTOM_MESSAGES.copy()
    })
    save_db()

def support_management_keyboard():
    return {"inline_keyboard": [
        [{"text": "EDIT SUPPORT LINK", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "support_edit_link", "style": "primary"}],
        [{"text": "EDIT SUPPORT BUTTON NAME", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "support_edit_name", "style": "success"}],
        [{"text": "BACK", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
    ]}

def support_management_text():
    link = bot_settings.get("support_link", "") or "Not set"
    name = bot_settings.get("support_button_name", "Support")
    return render_body_text(
        f"{PEM['msg']} <b>SUPPORT MANAGEMENT</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<b>Button Name:</b> {html.escape(str(name))}\n"
        f"<b>Support Link:</b> <code>{html.escape(str(link))}</code>\n\n"
        f"<i>Manage only the Support Center contact button name and its support link.</i>"
    )

def support_user_keyboard():
    kb = []
    link = bot_settings.get("support_link", "") or ""
    if link:
        kb.append([{"text": str(bot_settings.get("support_button_name", "CONTACT SUPPORT"))[:64], "icon_custom_emoji_id": "5337302974806922068", "url": link, "style": "success"}])
    kb.append([{"text": "SEND MESSAGE", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "support_start", "style": "primary"}])
    kb.append([{"text": "CLOSE", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
    return {"inline_keyboard": kb}

def support_ticket_keyboard(user_id):
    return {"inline_keyboard": [
        [{"text": "REPLY", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"support_reply_{user_id}", "style": "success"},
         {"text": "CLOSE", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"support_close_{user_id}", "style": "danger"}]
    ]}

def _activity_group_menu(chat_id, message_id=None):
    group_id = str(bot_settings.get("activity_group_id", "") or "").strip()
    status = f"<code>{html.escape(group_id)}</code>" if group_id else "<i>Not configured</i>"
    body = render_body_text(
        f"{PEM['graph']} <b>ACTIVITY GROUP</b>\n━━━━━━━━━━━━━━━━━━\n"
        f"{PEM['msg']} <b>Group ID:</b> {status}\n\n"
        "Deposit approve এবং Number purchase activity এই গ্রুপে পাঠানো হবে।"
    )
    kb = {"inline_keyboard": [
        [{"text": "Set / Change Group", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "activity_group_set", "style": "success"}],
        [{"text": "Remove Group", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "activity_group_remove", "style": "danger"}],
        [{"text": "Back to System", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}
    if message_id:
        return edit_message(chat_id, message_id, body, reply_markup=kb)
    return send_message(chat_id, body, reply_markup=kb)


def _activity_group_notify(text):
    group_id = str(bot_settings.get("activity_group_id", "") or "").strip()
    if not group_id:
        return
    try:
        target = int(group_id)
    except (TypeError, ValueError):
        return
    # Do not hold purchase/deposit locks while waiting for Telegram's network.
    def _send():
        try:
            send_message(target, render_body_text(text))
        except Exception as exc:
            print(f"Activity group notification failed: {exc}")
    threading.Thread(target=_send, daemon=True).start()


def _activity_user_label(user_id):
    try:
        user = get_user(int(user_id))
        username = str(user.get("username", "") or "").strip().lstrip("@")
        name = str(user.get("profile_name", "") or "User").strip()
        if username:
            return f"{html.escape(name)} (@{html.escape(username)})"
        return html.escape(name)
    except Exception:
        return "User"


def admin_panel_keyboard():
    return {"inline_keyboard": [
        [{"text": "Statistics", "icon_custom_emoji_id": "5192805934073685937", "callback_data": "admin_statistics", "style": "success"}],
        [{"text": "Upload Number", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "upload_num", "style": "primary"},
         {"text": "Delete files", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "delete_files", "style": "danger"}],
        [{"text": "Broadcast", "icon_custom_emoji_id": "5789428375261023681", "callback_data": "broadcast_msg", "style": "success"}],
        [{"text": "Refer Manager", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "refer_manager", "style": "primary"}],
        [{"text": "System", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "system_settings", "style": "primary"}],
        [{"text": "Database", "icon_custom_emoji_id": "5352721946054268944", "callback_data": "database_menu", "style": "danger"}],
        [{"text": "Used number", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "show_used", "style": "success"},
         {"text": "Canceled Number", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "show_rejected", "style": "danger"}],
        [{"text": "Unused number", "icon_custom_emoji_id": "5352597830089347330", "callback_data": "show_unused", "style": "success"}],
        [{"text": "Bulk Selled", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "bulk_selled", "style": "primary"},
         {"text": "Manage Bulk", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "bulk_manage", "style": "success"}],
        [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
    ]}

def system_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "Force Join System", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "manage_fj", "style": "primary"},
         {"text": "Admin Management", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "manage_admins", "style": "danger"}],
        [{"text": "Support Management", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "support_management", "style": "success"}],
        [{"text": "Guarante Shop API", "callback_data": "gshop_admin", "style": "primary"}],
        [{"text": "Price Manager", "icon_custom_emoji_id": "5352985330628730418", "callback_data": "price_manager", "style": "success"}],
        [{"text": f"No-OTP Refund ({int(bot_settings.get('paid_expiry_minutes', 720))}m)", "icon_custom_emoji_id": "5337172996211648018", "callback_data": "paid_expiry_set", "style": "primary"}],
        [{"text": f"Cancel Cooldown ({int(bot_settings.get('cancel_cooldown_minutes', 5))}m)", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "cancel_cooldown_set", "style": "danger"}],
        [{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "callback_data": "manage_otp_groups", "style": "danger"},
         {"text": "User Management", "icon_custom_emoji_id": "5193063022226086560", "callback_data": "user_management", "style": "primary"}],
        [{"text": "Deposit Management", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "dep:admin", "style": "success"}],
        [{"text": f"Currency: {get_currency_mode()}", "icon_custom_emoji_id": "5352985330628730418", "callback_data": "currency_settings", "style": "primary"},
         {"text": f"Maintenance: {'ON' if bot_settings.get('maintenance_mode') else 'OFF'}", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "maintenance_toggle", "style": "danger"}],
        [{"text": "Activity Group", "icon_custom_emoji_id": "5192805934073685937", "callback_data": "activity_group", "style": "primary"}],
        [{"text": "DXA Control", "icon_custom_emoji_id": "5193100774988617665", "callback_data": "dxa_control", "style": "primary"},
         {"text": "Premium Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "manage_emojis", "style": "success"}],
        [{"text": "Menu Design", "icon_custom_emoji_id": "5190751148704833975", "callback_data": "menu_design_list", "style": "primary"},
         {"text": "Test", "icon_custom_emoji_id": "5190781475468915802", "callback_data": "test_message_flow", "style": "primary"}], 
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
    ]}

def get_user_management_text():
    # 🌟 Fast & Free User Management Stats!
    total = len(all_known_users)
    
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    txt = f"""➖➖➖➖➖➖➖➖
《 👋 USER VIEW 》
➖➖➖➖➖➖➖➖
📊 LIVE STATISTICS:
➖➖➖➖➖➖➖➖
🫂 TOTAL USERS: {total}
✅ VERIFIED USERS: (Hidden to save DB Cost)
🚫 BANNED USERS: (Hidden to save DB Cost)
➖➖➖➖➖➖➖➖
⌛ UPDATED: {now_str}"""
    return render_body_text(txt)

def user_management_keyboard():
    return {"inline_keyboard": [
        [{"text": "Manage Balance", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "um_manage_balance", "style": "primary"},
         {"text": "Ban/Unban User", "icon_custom_emoji_id": "5334807341109908955", "callback_data": "um_ban_unban", "style": "danger"}],
        [{"text": "User Profile", "icon_custom_emoji_id": "5352861489541714456", "callback_data": "um_user_profile", "style": "success"}],
        [{"text": f"All Users ({len(all_known_users)})", "callback_data": "um_all_users", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def reply_keyboard_emoji_settings_keyboard():
    buttons = [
        ("Get Number", "primary"),
        ("My Profile", "primary"),
        ("Bulk Buy", "success"),
        ("Deposit", "success"),
        ("Get API", "primary"),
        ("Support", "danger"),
        ("Admin Panel", "danger")
    ]
    rk = bot_settings.get("reply_keyboard_emojis", {})
    rows = []
    for text, style in buttons:
        defaults = {"Get Number": "5337132498965010628", "My Profile": "5352861489541714456",
                    "Bulk Buy": "5353001161878182134", "Deposit": "5190899075968441286",
                    "Get API": "5197288647275071607", "Support": "5420145051336485498",
                    "Admin Panel": "5420155432272438703"}
        eid = rk.get(text) or defaults.get(text, "Not set")
        label = f"{'Buy Number' if text == 'Get Number' else text} • {eid}"
        rows.append([{"text": label, "icon_custom_emoji_id": str(eid) if str(eid).isdigit() else "5420130255174145507", "callback_data": "rkemoji_set:" + text, "style": style}])
    rows.append([{"text": "Back to Menu Design", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "primary"}])
    return {"inline_keyboard": rows}

def menu_design_list_keyboard():
    return {"inline_keyboard": [
        [{"text": "Edit /start Menu", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "md_edit_start", "style": "primary"}],
        [{"text": "Edit BUY NUMBER", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "md_edit_get_number", "style": "success"},
         {"text": "Edit NEW NUMBER", "icon_custom_emoji_id": "5337132498965010628", "callback_data": "md_edit_new_number", "style": "success"}],
        [{"text": "Edit Select Country", "icon_custom_emoji_id": "5336972142066047577", "callback_data": "md_edit_select_country", "style": "primary"}],
        [{"text": "Edit Refer", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "md_edit_refer", "style": "primary"}],
        [{"text": "Reply Keyboard Emoji", "icon_custom_emoji_id": "6298790803414189709", "callback_data": "reply_keyboard_emoji_settings", "style": "success"}],
        [{"text": "Keyboard Color", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "kbc_menu", "style": "primary"}],
        [{"text": "Reset Defaults", "icon_custom_emoji_id": "5192812028632274956", "callback_data": "md_reset_defaults", "style": "success"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
    ]}

def menu_edit_options_keyboard(menu_key):
    return {"inline_keyboard": [
        [{"text": "Edit Body (Text)", "icon_custom_emoji_id": "5395444784611480792", "callback_data": f"md_text_{menu_key}", "style": "primary"}],
        [{"text": "Edit Inline Buttons", "icon_custom_emoji_id": "5420155432272438703", "callback_data": f"md_btns_{menu_key}", "style": "success"}],
        [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]
    ]}

def menu_buttons_list_keyboard(menu_key):
    kb = []
    btns = bot_settings["custom_messages"].get(menu_key, {}).get("buttons", [])
    for idx, btn in enumerate(btns):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"md_delbtn_{menu_key}_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"md_addbtn_{menu_key}", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{menu_key}", "style": "primary"}])
    return {"inline_keyboard": kb}

def emoji_settings_keyboard():
    return {"inline_keyboard": [
        [{"text": "Upload Flags (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_flags_txt", "style": "primary"},
         {"text": "Download Flags", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_flags_txt", "style": "success"}],
        [{"text": "Upload Services (TXT)", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "up_apps_txt", "style": "primary"},
         {"text": "Download Services", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_apps_txt", "style": "success"}],
        [{"text": "Delete All Flags", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "del_all_flags", "style": "danger"},
         {"text": "Add Single Emoji", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_single_emoji", "style": "success"}],
        [{"text": "Set Number Mask Emoji", "icon_custom_emoji_id": "5352552689983067014", "callback_data": "set_mask_emoji", "style": "primary"}],
        [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}

def fj_settings_keyboard():
    status_text = 'ON' if bot_settings['fj_on'] else 'OFF'
    status_icon = "5352694861990501856" if bot_settings['fj_on'] else "5318840353510408444"
    kb = [[{"text": f"STATUS: {status_text}", "icon_custom_emoji_id": status_icon, "callback_data": "toggle_fj", "style": "primary"}]]
    for idx, ch in enumerate(bot_settings["fj_channels"]):
        kb.append([{"text": f"Delete: {ch}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fj_{idx}", "style": "danger"}])
    kb.append([{"text": "Add Channel", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fj", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def admin_settings_keyboard():
    kb = []
    for idx, adm in enumerate(bot_settings["admins"]):
        text_btn = f"Owner: {adm}" if adm == OWNER_ID else f"Delete: {adm}"
        icon_id = "5353032893096567467" if adm == OWNER_ID else "5420130255174145507"
        cb_data = "ignore" if adm == OWNER_ID else f"del_adm_{idx}"
        kb.append([{"text": text_btn, "icon_custom_emoji_id": icon_id, "callback_data": cb_data, "style": "danger" if adm != OWNER_ID else "primary"}])
    kb.append([{"text": "Add Admin", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_adm", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}])
    return {"inline_keyboard": kb}

def otp_groups_list_keyboard():
    kb = [[{"text": "Edit OTP Button Link", "icon_custom_emoji_id": "5420517437885943844", "callback_data": "edit_otp_link", "style": "primary"}]]
    for idx, fg in enumerate(bot_settings["fw_groups"]):
        kb.append([{"text": f"Group: {fg['chat_id']}", "icon_custom_emoji_id": "5193063022226086560", "callback_data": f"manage_fw_{idx}", "style": "primary"}])
    kb.append([{"text": "Add Forward Group", "icon_custom_emoji_id": "5420323438508155202", "callback_data": "add_fw", "style": "success"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}




def specific_fw_group_keyboard(idx):
    group = bot_settings["fw_groups"][idx]
    kb = []
    for b_idx, btn in enumerate(group.get("buttons", [])):
        kb.append([{"text": f"Del: {btn['text']}", "icon_custom_emoji_id": "5420130255174145507", "callback_data": f"del_fwbtn_{idx}_{b_idx}", "style": "danger"}])
    
    kb.append([{"text": "Add Inline Button", "icon_custom_emoji_id": "5420323438508155202", "callback_data": f"add_fwbtn_{idx}", "style": "success"}])
    kb.append([{"text": "Delete Entire Group", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_fw_{idx}", "style": "danger"}])
    kb.append([{"text": "Back to Groups", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "primary"}])
    return {"inline_keyboard": kb}

def dxa_control_keyboard():
    bot_settings["num_req"] = 1
    return {"inline_keyboard": [
        [{"text": f"OTP REWARD: {bot_settings['otp_reward']}", "icon_custom_emoji_id": "5190576863226933563", "callback_data": "dxa_otp_r", "style": "primary"}],
        [{"text": f"REFER REWARD: {bot_settings['refer_reward']}", "icon_custom_emoji_id": "5420396762189831222", "callback_data": "dxa_ref_r", "style": "success"},
         {"text": f"COOLDOWN: {bot_settings['cooldown']}s", "icon_custom_emoji_id": "5337172996211648018", "callback_data": "dxa_cool", "style": "primary"}],
        [{"text": f"NUM/SHARE: {bot_settings['num_share']}", "icon_custom_emoji_id": "5352862640592949843", "callback_data": "dxa_num_share", "style": "primary"}],
        [{"text": "BACK", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
    ]}



def build_traffic_ui():
    """Show OTP traffic grouped by service/country using the compact premium layout."""
    global recent_traffic
    current_time = time.time()
    try:
        window_minutes = max(1, int(bot_settings.get("traffic_window_minutes", 30)))
    except Exception:
        window_minutes = 30
    window = window_minutes * 60

    recent_traffic = [
        t for t in recent_traffic
        if current_time - t.get("time", 0) <= window
    ]

    # Traffic source modes:
    # off  = only bot-originated OTP traffic
    # on   = only Console/Auto traffic
    # all  = both sources
    mode = str(bot_settings.get("console_traffic_mode", "on")).lower()
    if mode not in ("off", "on", "all"):
        # Backward compatibility with the old boolean setting.
        mode = "on" if bot_settings.get("console_traffic", True) else "off"
    if mode == "off":
        recent_traffic = [t for t in recent_traffic if t.get("source", "bot") != "console"]
    elif mode == "on":
        recent_traffic = [t for t in recent_traffic if t.get("source", "bot") == "console"]
    # mode == all: keep both sources

    stats = {}
    for t in recent_traffic:
        srv = t.get("service", "Unknown") or "Unknown"
        iso = t.get("iso", "XX") or "XX"
        flag = t.get("flag", "🌍")
        stats.setdefault(srv, {})
        stats[srv].setdefault(iso, {"count": 0, "flag": flag})
        stats[srv][iso]["count"] += 1

    traffic_emoji = '<tg-emoji emoji-id="5203993413346680064">📊</tg-emoji>'
    txt = f"{traffic_emoji} <b>TRAFFIC</b>\n\n"

    if not stats:
        txt += f"<i>No OTP received in the last {window_minutes} minutes.</i>\n"
        return render_body_text(txt), None

    srv_totals = []
    for srv, countries in stats.items():
        total = sum(c["count"] for c in countries.values())
        srv_totals.append((srv, total, countries))
    srv_totals.sort(key=lambda x: x[1], reverse=True)

    for index, (srv, total, countries) in enumerate(srv_totals):
        app_full_name, prem_app_html = get_service_info_html(srv)
        txt += f"{prem_app_html} <b>{html.escape(app_full_name.upper())}</b>\n"

        c_list = sorted(countries.items(), key=lambda x: x[1]["count"], reverse=True)
        max_count = c_list[0][1]["count"] if c_list else 0

        for iso, c_data in c_list:
            count = c_data["count"]
            prem_flag_html = get_flag_info_html(iso)
            c_name = iso
            for code, fdata in bot_settings.get("premium_flags", {}).items():
                if fdata.get("iso") == iso:
                    c_name = fdata.get("name", iso)
                    break

            ratio = (count / max_count) if max_count else 0
            if ratio >= 0.60:
                status_emoji = '<tg-emoji emoji-id="6113685078825505075">🟢</tg-emoji>'
            elif ratio >= 0.30:
                status_emoji = '<tg-emoji emoji-id="5350512473143273043">🟡</tg-emoji>'
            else:
                status_emoji = '<tg-emoji emoji-id="5215313353706057331">🔴</tg-emoji>'

            txt += (
                f"│ {prem_flag_html} <b>{html.escape(str(c_name).upper())}</b>"
                f"    <b>{count}</b> {status_emoji}\n"
            )

        # Premium-looking separator after every service.
        txt += "└────────────────────\n"
        if index < len(srv_totals) - 1:
            txt += "\n"

    now = datetime.now().strftime("%I:%M %p")
    txt += f'\n<tg-emoji emoji-id="5336983442125001376">🕒</tg-emoji> <i>Updated {now} • Last {window_minutes} minutes</i>\n'

    # Traffic is intentionally display-only: no inline buttons.
    return render_body_text(txt), None

# ==========================================
# 💰 PAID NUMBER SYSTEM (number + API URL OTP)
# ==========================================
OTP_API_HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
paid_busy = set()
_OTP_API_RE = re.compile(r'^\s*(yes|no)\b\s*[|:：]?\s*(.*)$', re.I | re.S)
_URL_RE = re.compile(r'https?://\S+', re.I)
_PHONE_RE = re.compile(r'\+?\d[\d\s().\-]{3,20}\d')


def parse_number_url_lines(text):
    """Parse lines like:  +13438839116 http://host/api/sms/record?key=...
    Returns (pairs, skipped_count, duplicate_count)."""
    existing = set()
    with purchase_lock:
        for b in number_batches.values():
            for n in b.get("numbers", []):
                existing.add(re.sub(r"\D", "", str(n.get("num", ""))))
    pairs, seen = [], set()
    skipped = dupes = 0
    for line in str(text).replace("\x00", " ").splitlines():
        line = line.strip()
        if not line:
            continue
        m = _URL_RE.search(line)
        if not m:
            skipped += 1
            continue
        url = m.group(0).rstrip(",;")
        rest = line[:m.start()] + " " + line[m.end():]
        pm = _PHONE_RE.search(rest)
        num = _normalize_uploaded_number(pm.group(0)) if pm else None
        if not num:
            skipped += 1
            continue
        digits = num[1:]
        if digits in seen:      # same number twice inside one file; numbers already in stock are allowed
            dupes += 1
            continue
        seen.add(digits)
        pairs.append((num, url))
    return pairs, skipped, dupes


def parse_otp_api_response(text):
    """Returns (has_otp, display_text, message_body).
    'NO|暂无短信验证码(...)'            -> (False, raw text, '')
    'YES|Your code: 525-589 ...'        -> (True, 'yes Your code: 525-589 ...', 'Your code: 525-589 ...')"""
    t = (text or "").strip().lstrip("\ufeff")
    if not t:
        return False, "", ""
    if t[:1] in "{[":
        try:
            data = json.loads(t)
            cands = []

            def walk(x):
                if isinstance(x, dict):
                    for v in x.values():
                        walk(v)
                elif isinstance(x, list):
                    for v in x:
                        walk(v)
                elif isinstance(x, str):
                    cands.append(x.strip())
            walk(data)
            for c in cands:
                if _OTP_API_RE.match(c):
                    t = c
                    break
        except Exception:
            pass
    m = _OTP_API_RE.match(t)
    if not m:
        return False, t[:500], ""
    flag, body = m.group(1).lower(), m.group(2).strip()
    if flag == "yes" and body:
        body = body[:1000]
        return True, f"yes {body}", body
    return False, t[:500], ""


def fetch_paid_otp(url):
    try:
        r = requests.get(url, headers=OTP_API_HEADERS, timeout=10)
        raw = r.content or b""
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            text = raw.decode("gb18030", errors="replace")
        return parse_otp_api_response(text)
    except Exception:
        return False, "", ""


def paid_min_price(service, country):
    prices = [get_effective_batch_price(b) for b in number_batches.values()
              if b.get("service") == service and b.get("country") == country
              and any(n.get("url") for n in b.get("numbers", []))]
    return min(prices) if prices else None


def paid_stock_count(service, country):
    return sum(1 for b in number_batches.values()
               if b.get("service") == service and b.get("country") == country
               for n in b.get("numbers", []) if n.get("url"))


def _price_pair_key(service, country):
    return f"{str(service or '').strip().casefold()}::{str(country or '').strip().casefold()}"

def get_effective_batch_price(batch):
    overrides = bot_settings.setdefault("service_country_prices", {})
    key = _price_pair_key(batch.get("service"), batch.get("country"))
    try:
        if key in overrides:
            return float(overrides[key])
    except Exception:
        pass
    return float(batch.get("price", 0) or 0)

def _price_manager_pairs():
    pairs = {}
    for batch in number_batches.values():
        service = str(batch.get("service") or "").strip()
        country = str(batch.get("country") or "").strip()
        if not service or not country:
            continue
        key = _price_pair_key(service, country)
        current_price = get_effective_batch_price(batch)
        if key not in pairs:
            pairs[key] = {"service": service, "country": country, "price": current_price}
        else:
            pairs[key]["price"] = min(float(pairs[key]["price"]), current_price)
    return sorted(pairs.values(), key=lambda x: (x["service"].casefold(), x["country"].casefold()))

def price_manager_keyboard():
    kb = []
    for i, item in enumerate(_price_manager_pairs()):
        kb.append([{"text": f"{item['service']} - {item['country']}", "icon_custom_emoji_id": "5337302974806922068", "callback_data": f"pm_sel_{i}", "style": "primary"}])
    kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}])
    return {"inline_keyboard": kb}

def _price_manager_show(chat_id, msg_id):
    pairs = _price_manager_pairs()
    body = f"{PEM['money']} <b>PRICE MANAGER</b>\n━━━━━━━━━━━━━━━━━━\nSelect a service and country to update its number price."
    if not pairs:
        body += "\n\nNo uploaded service/country stock found."
    edit_message(chat_id, msg_id, render_body_text(body), reply_markup=price_manager_keyboard())

def try_buy_local(chat_id, service=None, country=None, prefix=None, kind="service", change_cb="", country_cb=""):
    """Pick the cheapest matching uploaded number, charge the user and register it for OTP polling.
    Returns ("ok", rec) | ("no_balance", {"price","balance"}) | ("empty", None)."""
    global total_assigned_stats
    with purchase_lock:
        cands = []
        for b_id, b in number_batches.items():
            if service is not None and b.get("service") != service:
                continue
            if country is not None and b.get("country") != country:
                continue
            price = get_effective_batch_price(b)
            for n in b.get("numbers", []):
                if not n.get("url"):
                    continue
                if chat_id in n.get("used_by", []):
                    continue
                if prefix and not str(n["num"]).replace("+", "").startswith(prefix):
                    continue
                cands.append((price, random.random(), b_id, n))
        if not cands:
            return "empty", None
        cands.sort(key=lambda x: (x[0], x[1]))
        price, _, b_id, n = cands[0]
        balance = float(get_user(chat_id).get("balance", 0) or 0)
        if balance + 1e-9 < price:
            return "no_balance", {"price": price, "balance": balance}
        update_balance(chat_id, -price)
        b = number_batches[b_id]
        for _ob in number_batches.values():
            _ob["numbers"] = [x for x in _ob.get("numbers", []) if x.get("num") != n["num"]]
        # A paid API number is NOT used merely because it was assigned.
        # It becomes used only after an OTP is actually received.
        total_assigned_stats += 1
        if kind == "search":
            change_cb = f"paid_new:{b.get('service', '')}:{b.get('country', '')}"
        rec = {
            "num": n["num"], "url": n["url"], "user": chat_id, "price": price,
            "service": b.get("service", ""), "country": b.get("country", ""),
            "msg_id": None, "time": time.time(), "status": "waiting",
            "last_text": "", "otp": "", "otp_count": 0, "seen": [],
            "kind": kind, "change_cb": change_cb, "country_cb": country_cb
        }
        paid_sessions[n["num"]] = rec
        paid_user_current[chat_id] = n["num"]
        save_db()
        display_number = str(n["num"])
        if not display_number.startswith("+"):
            display_number = "+" + display_number
        _activity_group_notify(
            f"{PEM['phone']} <b>NUMBER PURCHASED</b>\n━━━━━━━━━━━━━━━━━━\n"
            f"{PEM['pin']} <b>User ID:</b> <code>{mask_activity_user_id(chat_id)}</code>\n"
            f"{PEM['world']} <b>Country:</b> {html.escape(str(b.get('country', '')))}\n"
            f"{PEM['msg']} <b>Service:</b> {html.escape(str(b.get('service', '')))}\n"
            f"{PEM['phone']} <b>Number:</b> <code>{mask_activity_number(display_number)}</code>\n"
            f"{PEM['money']} <b>Price:</b> <b>{format_money(price)}</b>"
        )
        return "ok", rec


def _premium_user_inline_button(button_data):
    """Normalize user-facing inline buttons: strip ordinary emoji glyphs and ensure a premium icon."""
    item = dict(button_data or {})
    raw_text = str(item.get("text", "Button"))
    item["text"] = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF]\uFE0F?|\u200D", "", raw_text).strip() or "Open"
    if not str(item.get("icon_custom_emoji_id", "")).isdigit():
        item["icon_custom_emoji_id"] = "5420155432272438703"
    item.setdefault("style", "primary")
    return item


def _strip_button_icons(kb):
    """Number-provide buttons carry no premium emoji."""
    out = []
    for row in kb:
        out.append([{k: v for k, v in b.items() if k != "icon_custom_emoji_id"} for b in row])
    return out


def build_paid_number_view(rec, final=False):
    num = str(rec.get("num", ""))
    display_num = num if num.startswith("+") else f"+{num}"
    service = str(rec.get("service", ""))
    country = str(rec.get("country", ""))
    # Uploaded stock country is authoritative. Phone prefix +1 is ambiguous and
    # must not override the country explicitly selected by the admin.
    iso = resolve_number_iso(num, country)
    flag_emoji_id = "5780471598922337683"
    for _code, fdata in bot_settings.get("premium_flags", {}).items():
        if iso != "XX" and iso == fdata.get("iso") and fdata.get("id"):
            flag_emoji_id = fdata["id"]
            break
    flag_html = get_premium_flag_html_by_iso(iso) if iso != "XX" else get_uploaded_country_flag_html(country)
    app_full_name, service_icon_html = get_service_info_html(service)
    service_icon_html = service_icon_html or "📱"
    app_emoji_id = "5337302974806922068"
    for app_key, app_data in bot_settings.get("premium_apps", {}).items():
        if service and (service.upper() == app_key or service.upper() in app_key or app_key in service.upper()):
            if app_data.get("id"):
                app_emoji_id = app_data["id"]
                break

    kb = []
    kb.append([{"text": display_num, "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "success"}])
    otp = rec.get("otp")

    text_numbers, extra_kb = render_new_number_message(flag_html, country, app_full_name)
    price = float(rec.get("price", 0) or 0)
    label_bg = "#DCEBFF"
    otp_cell = f"<code>{html.escape(str(otp))}</code>" if otp else "<b>Waiting For OTP...</b>"
    text = (
        "__TELEGRAM_RICH_OTP__"
        '<p><b><tg-emoji emoji-id="5352694861990501856">✅</tg-emoji> NUMBER PURCHASED SUCCESSFULLY</b></p>'
        '<table bordered compact>'
        f'<tr><td bgcolor="{label_bg}"><tg-emoji emoji-id="5780471598922337683">🌍</tg-emoji> <b>COUNTRY</b></td><td>{flag_html} <b>{html.escape(str(country))}</b></td></tr>'
        f'<tr><td bgcolor="{label_bg}"><tg-emoji emoji-id="5337132498965010628">📱</tg-emoji> <b>SERVICE</b></td><td>{service_icon_html} <b>{html.escape(str(app_full_name)).upper()}</b></td></tr>'
        f'<tr><td bgcolor="{label_bg}"><tg-emoji emoji-id="5352861489541714456">📞</tg-emoji> <b>NUMBER</b></td><td><code>{html.escape(display_num)}</code></td></tr>'
        f'<tr><td bgcolor="{label_bg}"><tg-emoji emoji-id="5190576863226933563">💰</tg-emoji> <b>PRICE</b></td><td><b>{format_money(price)}</b></td></tr>'
        f'<tr><td bgcolor="{label_bg}"><tg-emoji emoji-id="5337172996211648018">⏳</tg-emoji> <b>OTP</b></td><td>{otp_cell}</td></tr>'
        '</table>'
    )
    if rec.get("status") == "refunded":
        text += f"\n\n↩️ <b>Refunded:</b> {format_money(price)}"

    if final:
        kb.append([{"text": "Number Expired", "callback_data": "ignore", "style": "danger"}])
        return text, _strip_button_icons(kb)

    row = []
    if rec.get("change_cb") and rec.get("status") in ("waiting", "done"):
        row.append({"text": "Buy New One", "icon_custom_emoji_id": "5465368548702446780", "callback_data": rec["change_cb"], "style": "normal"})
    if rec.get("country_cb"):
        row.append({"text": "Change Provider", "icon_custom_emoji_id": "5305517382138112561", "callback_data": rec["country_cb"], "style": "normal"})
    if row:
        kb.append(row)
    menu_key = "search_number" if rec.get("kind") == "search" else "get_number"
    c_btns = []
    for c_b in bot_settings.get("custom_messages", {}).get(menu_key, {}).get("buttons", []):
        b_copy = _premium_user_inline_button(c_b)
        c_btns.append(b_copy)
    for i in range(0, len(c_btns), 2):
        kb.append(c_btns[i:i + 2])
    kb.append([{"text": "View OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings.get("otp_link", ""), "style": "primary"}])
    kb.extend(extra_kb)
    return text, _strip_button_icons(kb)


def show_paid_number(chat_id, msg_id, rec, final=False):
    text, kb = build_paid_number_view(rec, final=final)
    # Rich tables are sent as a fresh Rich Message; remove the previous
    # progress message only after the new card has been accepted by Telegram.
    result = send_message(chat_id, text, reply_markup={"inline_keyboard": kb})
    new_id = (result or {}).get("result", {}).get("message_id")
    if new_id and msg_id and int(msg_id) != int(new_id):
        try:
            delete_message(chat_id, msg_id)
        except Exception:
            pass
    with purchase_lock:
        rec["msg_id"] = new_id or msg_id
        save_db()


def notify_no_balance(chat_id, payload, msg_id=None):
    txt = render_body_text(
        f"{PEM['no']} <b>Insufficient balance!</b>\n\n"
        f"💰 <b>Price:</b> {format_money(payload['price'])}\n"
        f"💳 <b>Your balance:</b> {format_money(payload['balance'])}\n\n"
        f"Please deposit first and try again."
    )
    kb = {"inline_keyboard": [
        [{"text": "Deposit", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "deposit_open", "style": "success"}],
        [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
    ]}
    send_message(chat_id, txt, reply_markup=kb)


def finalize_paid_session(num, reason="timeout"):
    refunded = False
    with purchase_lock:
        rec = paid_sessions.get(num)
        if not rec or rec.get("status") not in ("waiting", "done", "cancel_pending"):
            return
        if (rec.get("status") == "cancel_pending" or (rec["status"] == "waiting" and not rec.get("otp_count"))):
            update_balance(rec["user"], float(rec.get("price", 0) or 0))
            rec["status"] = "refunded"
            _upsert_number_record(rejected_numbers_list, num, rec.get("url", ""))
            # Rejected numbers must never be counted as used.
            used_numbers_list[:] = [x for x in used_numbers_list if (x.get("num") if isinstance(x, dict) else str(x)) != str(num)]
            refunded = True
        else:
            rec["status"] = "closed"
        rec["closed_at"] = time.time()
        if paid_user_current.get(rec["user"]) == num:
            paid_user_current.pop(rec["user"], None)
        save_db()
    try:
        if rec.get("msg_id"):
            show_paid_number(rec["user"], rec.get("msg_id"), rec, final=True)
        if refunded:
            if reason == "timeout":
                _t_id, _t_ch, _t_txt = "5336944168944047463", "⚠️", "Number expired without OTP."
            elif reason == "user_reject":
                _t_id, _t_ch, _t_txt = "5420130255174145507", "❌", "Number canceled successfully."
            else:
                _t_id, _t_ch, _t_txt = "5352694861990501856", "✅", "Number canceled."
            balance_now = float(get_user(rec["user"]).get("balance", 0) or 0)
            display_refund_num = str(rec.get("num", ""))
            if not display_refund_num.startswith("+"):
                display_refund_num = "+" + display_refund_num
            refund_message = _info_table_card(
                f'<tg-emoji emoji-id="{_t_id}">{_t_ch}</tg-emoji> {_t_txt}',
                [("5337132498965010628", "📱", "NUMBER", f"<code>{html.escape(display_refund_num)}</code>"),
                 ("5348469219761626211", "💸", "REFUND", f"<b>{format_money(rec.get('price', 0))}</b>"),
                 ("5190899075968441286", "💰", "BALANCE", f"<b>{format_money(balance_now)}</b>")],
                footer_html='<i><tg-emoji emoji-id="5352694861990501856">✅</tg-emoji> Amount has been returned to your balance.</i>')
            send_message(rec["user"], refund_message)
    except Exception as e:
        print(f"finalize_paid_session UI warning: {e}")


def _paid_otp_context(rec, body):
    num = str(rec["num"])
    display_num = num if num.startswith("+") else f"+{num}"
    iso = resolve_number_iso(num, rec.get("country", ""))
    _, prem_app_html = get_service_info_html(rec.get("service", ""), body)
    _fl = get_premium_flag_html_by_iso(iso) if iso != "XX" else get_uploaded_country_flag_html(rec.get("country", ""))
    return display_num, iso, _fl, prem_app_html, detect_language(body)


def notify_paid_otp(rec, body):
    try:
        otp = rec.get("otp") or ""
        display_num, iso, flag_html, prem_app_html, lang = _paid_otp_context(rec, body)
        service_name, _ = get_service_info_html(rec.get("service", ""), body)
        txt = build_reference_otp_card(service_name, display_num, iso, otp, group=False, charged=float(rec.get("price", 0) or 0))
        kb = {"inline_keyboard": [[{"text": str(otp), "icon_custom_emoji_id": "5353022963132174959", "copy_text": {"text": str(otp)}, "style": "success"}]]} if otp else None
        send_message(rec["user"], txt, reply_markup=kb)
    except Exception as e:
        print(f"notify_paid_otp warning: {e}")


def forward_paid_otp_to_groups(rec, body):
    otp = rec.get("otp") or ""
    if not otp:
        return
    try:
        display_num, iso, flag_html, prem_app_html, lang = _paid_otp_context(rec, body)
        service_name, _ = get_service_info_html(rec.get("service", ""), body)
        masked = mask_number(display_num)
        msg_text = build_reference_otp_card(service_name, masked, iso, otp, group=True, sms_text=body)
        for fw in bot_settings.get("fw_groups", []):
            kb = [[{"text": str(otp), "icon_custom_emoji_id": "5296369303661067030", "copy_text": {"text": str(otp)}, "style": "success"}]]
            temp_row = []
            styles = ["danger", "success", "primary"]
            for i, btn in enumerate(fw.get("buttons", [])):
                b_obj = {"text": btn["text"], "url": btn["url"], "style": styles[i % 3]}
                if "icon_custom_emoji_id" in btn:
                    b_obj["icon_custom_emoji_id"] = btn["icon_custom_emoji_id"]
                temp_row.append(b_obj)
                if len(temp_row) == 2:
                    kb.append(temp_row)
                    temp_row = []
            if temp_row:
                kb.append(temp_row)
            send_message(fw["chat_id"], msg_text, reply_markup={"inline_keyboard": kb})
    except Exception as e:
        print(f"forward_paid_otp_to_groups warning: {e}")


def process_paid_record(rec):
    num = rec["num"]
    # A user-canceled number enters a pending-refund state. The configured
    # no-OTP refund window starts when the user requests cancellation.
    if rec.get("status") == "cancel_pending":
        refund_window = int(bot_settings.get("paid_expiry_minutes", 720) or 720) * 60
        cancel_at = float(rec.get("cancel_requested_at", rec.get("time", 0)) or 0)
        if time.time() - cancel_at >= refund_window:
            finalize_paid_session(num, "user_cancel_refund")
        return

    # Keep polling even if its original message was replaced by a newer order.
    # The configured no-OTP expiry controls the backend timer.
    expiry_seconds = int(bot_settings.get("paid_expiry_minutes", 720) or 720) * 60
    if time.time() - float(rec.get("time", 0)) >= expiry_seconds:
        finalize_paid_session(num, "timeout")
        return
    has_otp, disp, body = fetch_paid_otp(rec["url"])
    if not disp:
        return
    if rec.get("status") == "done" and not has_otp:
        return  # keep showing the OTP we already delivered
    new_otp = bool(has_otp and body and body not in rec.get("seen", []))
    if disp == rec.get("last_text") and not new_otp:
        return
    with purchase_lock:
        if rec.get("status") not in ("waiting", "done"):
            return
        rec["last_text"] = disp
        if new_otp:
            _upsert_number_record(used_numbers_list, num, rec.get("url", ""))
            # If a prior record exists in rejected due to legacy data, keep lists exclusive.
            rejected_numbers_list[:] = [x for x in rejected_numbers_list if (x.get("num") if isinstance(x, dict) else str(x)) != str(num)]
            rec.setdefault("seen", []).append(body)
            rec["seen"] = rec["seen"][-20:]
            rec["otp"] = extract_otp_code(body) or ""
            rec["otp_count"] = int(rec.get("otp_count", 0)) + 1
            rec["status"] = "done"
        save_db()
    # The card no longer shows live status text, so re-send it only when a new
    # OTP arrives (prevents the card vanishing/reappearing a second after purchase).
    # Refresh the card only when a new OTP arrives: the OTP row replaces
    # "Waiting For OTP..." (status-only changes never re-send the card).
    if new_otp and rec.get("msg_id"):
        show_paid_number(rec["user"], rec.get("msg_id"), rec)
    if new_otp:
        notify_paid_otp(rec, body)
        forward_paid_otp_to_groups(rec, body)
        uid = rec["user"]
        try:
            if db:
                db.collection('users').document(str(uid)).update({"total_otps": Increment(1)})
                if uid in user_cache:
                    user_cache[uid]["total_otps"] = user_cache[uid].get("total_otps", 0) + 1
        except Exception:
            pass


def _run_paid_record(rec):
    try:
        process_paid_record(rec)
    except Exception as e:
        print(f"Paid OTP poll error: {e}")
    finally:
        with purchase_lock:
            paid_busy.discard(rec.get("num"))


bulk_busy = set()
bulk_next_poll = {}

def _bulk_watch_due():
    """Bulk-bought numbers stay under API monitoring for the number-memory period."""
    now = time.time()
    horizon = _number_memory_seconds()
    due = []
    with purchase_lock:
        for sale in list(bulk_sales.values()):
            if not sale.get("watch") or now - float(sale.get("time", 0) or 0) > horizon:
                continue
            for n in sale.get("numbers", []):
                num, url = str(n.get("num", "")), n.get("url")
                if not num or not url:
                    continue
                key = f"{id(sale)}:{num}"
                if key in bulk_busy or bulk_next_poll.get(key, 0) > now:
                    continue
                bulk_busy.add(key)
                bulk_next_poll[key] = now + 8
                due.append((key, sale, n))
    return due

def _run_bulk_number(key, sale, n):
    try:
        has_otp, disp, body = fetch_paid_otp(n["url"])
        if not (has_otp and body):
            return
        seen = n.setdefault("seen", [])
        if body in seen:
            return
        otp = extract_otp_code(body) or ""
        with purchase_lock:
            seen.append(body)
            n["seen"] = seen[-20:]
            n["otp"] = otp
            n["otp_count"] = int(n.get("otp_count", 0) or 0) + 1
            _upsert_number_record(used_numbers_list, n["num"], n.get("url", ""))
            save_db()
        forward_paid_otp_to_groups(
            {"num": n["num"], "service": sale.get("service", ""), "country": sale.get("country", ""),
             "otp": otp, "price": n.get("price", 0)}, body)
    except Exception as e:
        print(f"Bulk OTP poll error: {e}")
    finally:
        with purchase_lock:
            bulk_busy.discard(key)

def paid_otp_poller():
    pool = ThreadPoolExecutor(max_workers=30)
    last_prune = 0
    while True:
        try:
            for key, sale, n in _bulk_watch_due():
                pool.submit(_run_bulk_number, key, sale, n)
        except Exception as e:
            print(f"Bulk OTP poller warning: {e}")
        try:
            with purchase_lock:
                active = [r for r in paid_sessions.values()
                          if r.get("status") in ("waiting", "done", "cancel_pending") and r.get("num") not in paid_busy]
                for r in active:
                    paid_busy.add(r["num"])
            for r in active:
                pool.submit(_run_paid_record, r)
        except Exception as e:
            print(f"Paid OTP poller warning: {e}")
        time.sleep(4)



# ==========================================
# Bought-number recall: a user who already bought a number can send it to the bot
# again; the bot opens that number's API URL and shows the message/OTP. No charge.
# ==========================================
def _digits_only(v):
    return re.sub(r"\D", "", str(v or ""))

def _number_memory_seconds():
    try:
        days = float(bot_settings.get("number_memory_days", 3) or 3)
    except Exception:
        days = 3.0
    return max(0.1, days) * 86400

def _find_bought_number(chat_id, digits):
    """Find a number this user bought. Refunded / expired-session numbers still count:
    the buyer keeps access for `number_memory_days` (default 3) days from the purchase time.
    Returns None, or a dict with 'expired' set when the 3 days are over."""
    best = None
    for num, rec in list(paid_sessions.items()):
        if str(rec.get("user")) == str(chat_id) and rec.get("url") and _digits_only(num) == digits:
            cand = {"num": str(num), "url": rec["url"], "service": rec.get("service", ""),
                    "country": rec.get("country", ""), "seen": list(rec.get("seen", [])),
                    "time": float(rec.get("time", 0) or 0)}
            if not best or cand["time"] > best["time"]:
                best = cand
    for sale in list(bulk_sales.values()):
        if str(sale.get("user")) != str(chat_id):
            continue
        for n in sale.get("numbers", []):
            if n.get("url") and _digits_only(n.get("num")) == digits:
                cand = {"num": str(n["num"]), "url": n["url"], "service": sale.get("service", ""),
                        "country": sale.get("country", ""), "seen": list(n.get("seen", [])),
                        "time": float(sale.get("time", 0) or 0)}
                if not best or cand["time"] > best["time"]:
                    best = cand
    if best:
        best["expired"] = (time.time() - best["time"]) > _number_memory_seconds()
    return best

_bn_last_view = {}

def _send_bought_number_view(chat_id, digits, old_msg_id=None):
    """Open the number's API URL and show the result with a Refresh button (+ OTP copy button).
    Returns 'ok', 'none' (not this user's number), 'expired' or 'wait'. Never touches the balance."""
    rec = _find_bought_number(chat_id, digits)
    if not rec:
        return "none"
    if rec["expired"]:
        return "expired"
    now = time.time()
    if now - _bn_last_view.get(chat_id, 0) < 1.5:
        return "wait"
    _bn_last_view[chat_id] = now
    has_otp, disp, body = fetch_paid_otp(rec["url"])
    shown_num = rec["num"] if rec["num"].startswith("+") else "+" + rec["num"]
    if not has_otp and rec["seen"]:
        body, has_otp = rec["seen"][-1], True      # URL shows nothing new: keep the last message we received
    otp = (extract_otp_code(body) or "") if has_otp else ""
    # Show exactly what the number's API URL returned; never a placeholder sentence.
    msg_text = (body if has_otp else str(disp or "").strip())[:700] or "—"
    left_days = max(0.0, (rec["time"] + _number_memory_seconds() - now) / 86400)
    status_text = "OTP Found.!" if otp else "Waiting For OTP..."
    try:
        service_name, app_icon = get_service_info_html(rec["service"], body if has_otp else "")
        iso = resolve_number_iso(rec["num"], rec["country"])
        flag = get_premium_flag_html_by_iso(iso)
        country_name = html.escape(str(get_flag_info_html(iso, return_full_name=True) or rec["country"] or ""))
        rows = [("5337132498965010628", "📱", "NUMBER", f"<code>{html.escape(shown_num)}</code>"),
                ("5352838545826420397", "📦", "SERVICE", f"{app_icon or ''} <b>{html.escape(str(service_name or rec['service']))}</b>"),
                ("5780471598922337683", "🌍", "COUNTRY", f"{flag} <b>{country_name}</b>")]
        if otp:
            rows.append(("5353022963132174959", "🔐", "OTP CODE", f"<code>{html.escape(otp)}</code>"))
        rows.append(("5337302974806922068", "💬", "MESSAGE", html.escape(msg_text)))
        rows.append(("5352694861990501856" if otp else "5337172996211648018", "✅" if otp else "⏳", "STATUS", f"<b>{status_text}</b>"))
        card = _info_table_card("", rows, footer_html=f"⏳ {left_days:.1f} দিন বাকি • কোনো অতিরিক্ত চার্জ নেই")
    except Exception:
        card = render_body_text(
            f"{PEM['phone']} <code>{html.escape(shown_num)}</code>\n💬 {html.escape(msg_text)}\n"
            f"{PEM['ok'] if otp else '⏳'} {status_text}"
            + (f"\n🔐 OTP: <code>{html.escape(otp)}</code>" if otp else ""))
    kb_rows = [[{"text": "Refresh", "icon_custom_emoji_id": "5465368548702446780",
                 "callback_data": "bn_ref:" + digits, "style": "primary"}]]
    if otp:
        kb_rows.append([{"text": "COPY OTP", "icon_custom_emoji_id": "5353022963132174959",
                         "copy_text": {"text": str(otp)}, "style": "success"}])
    result = send_message(chat_id, card, reply_markup={"inline_keyboard": kb_rows})
    new_id = (result or {}).get("result", {}).get("message_id")
    if old_msg_id and new_id and int(old_msg_id) != int(new_id):
        try:
            delete_message(chat_id, old_msg_id)
        except Exception:
            pass
    return "ok"

def _handle_bought_number_lookup(chat_id, text):
    """True if the text was a number this user bought (reply sent)."""
    raw = str(text or "").strip()
    if not re.fullmatch(r"\+?[\d\s\-().]{7,22}", raw):
        return False
    digits = _digits_only(raw)
    if not (7 <= len(digits) <= 15):
        return False
    status = _send_bought_number_view(chat_id, digits)
    if status == "expired":
        send_message(chat_id, render_body_text(
            f"{PEM['warn']} এই নাম্বারের {int(_number_memory_seconds() // 86400)} দিনের মেয়াদ শেষ হয়ে গেছে।"))
        return True
    return status in ("ok", "wait")

# ==========================================
# Message Handler
# ==========================================
def handle_message(msg):
    global total_uploaded_stats
    chat_id = msg["chat"]["id"]
    chat_type = msg["chat"].get("type", "private")
    
    if chat_type != "private":
        return
        
    text = msg.get("text", "")
    # Capture whether this Telegram account already had a database profile
    # BEFORE get_user() creates a profile for first-time users.
    referral_new_user = False
    if text.startswith("/start") and db:
        try:
            referral_new_user = not db.collection("users").document(str(chat_id)).get().exists
        except Exception:
            referral_new_user = False
    register_user_local(chat_id) # 🌟 Save User locally for Free Broadcasts!
    try:
        frm = msg.get("from", {})
        profile_name = " ".join([x for x in [frm.get("first_name", ""), frm.get("last_name", "")] if x]).strip() or "User"
        username = frm.get("username", "")
        u = get_user(chat_id)
        if db and (u.get("profile_name") != profile_name or u.get("username", "") != username):
            db.collection("users").document(str(chat_id)).set({"profile_name": profile_name, "username": username}, merge=True)
            u.update({"profile_name": profile_name, "username": username})
            user_cache[chat_id] = u
    except:
        pass

    if is_user_banned(chat_id):
        send_message(chat_id, render_body_text("🚫 <b>You are banned from using this bot!</b>\nIf you think this is a mistake, please contact support."))
        return
    if bot_settings.get("maintenance_mode", False) and not is_admin(chat_id):
        maintenance_text = str(bot_settings.get("maintenance_description") or "The bot is currently under maintenance. Please try again later.")
        send_message(chat_id, render_body_text(f"🛠️ <b>MAINTENANCE MODE</b>\n\n{html.escape(maintenance_text)}"))
        return
    
    # --- Save a first-time referral before Force Join; get_user() above may
    # already have created the user's database document. ---
    if text.startswith("/start") and referral_new_user and db:
        parts = text.split()
        if len(parts) > 1 and parts[1].isdigit():
            inviter = int(parts[1])
            if inviter != chat_id and str(inviter) in {str(x) for x in bot_settings.get("refer_managers", {})}:
                try:
                    db.collection("users").document(str(chat_id)).update({"referred_by": inviter, "ref_paid": False})
                    user_cache.setdefault(chat_id, {}).update({"user_id": chat_id, "referred_by": inviter, "ref_paid": False})
                except Exception as exc:
                    print(f"Refer Manager referral link save warning: {exc}")
                        
    if not check_force_join(chat_id):
        send_force_join_msg(chat_id)
        return
        
    MAIN_MENU_CMDS = ["Get Number", "Bulk Buy", "Buy Product", "Get API", "Deposit", "Refer & Earn", "My profile", "My Profile", "Support", "Admin panel", "Admin Panel", "GET NUMBER", "SUPPORT", "Buy Number", "BUY NUMBER"]
    
    is_main_cmd = False
    if text in MAIN_MENU_CMDS or text.startswith("/start"):
        # Repeated Deposit menu taps must not erase an active deposit flow and
        # create a second prompt. Other main-menu commands still reset the flow.
        deposit_states = ("deposit_wait_amount", "deposit_wait_gateway", "deposit_wait_reference")
        keep_active_deposit = text in ("Deposit", "DEPOSIT") and user_states.get(chat_id) in deposit_states
        if not keep_active_deposit:
            if chat_id in user_states: del user_states[chat_id]
            if chat_id in temp_data: del temp_data[chat_id]
        bulk_contexts.pop(chat_id, None)
        is_main_cmd = True
    
    if text and chat_id not in user_states and not is_main_cmd and not text.startswith("/"):
        try:
            if _handle_bought_number_lookup(chat_id, text):
                return
        except Exception as exc:
            print(f"bought number lookup warning: {exc}")

    if chat_id in user_states and not is_main_cmd:
        state = user_states[chat_id]

        if state == "securepay_wait_trx" and text:
            _securepay_manual_trx(chat_id, text)
            return

        if state == "gshop_wait_key" and text:
            key = text.strip()
            if len(key) < 8 or len(key) > 500:
                send_message(chat_id, "সঠিক API Key দিন।", reply_markup=get_cancel_kb())
                return
            bot_settings["guarante_shop_api_key"] = key
            save_db()
            user_states.pop(chat_id, None)
            send_message(chat_id, render_body_text("✅ Guarantee Shop API Key সংরক্ষণ হয়েছে।"), reply_markup=system_settings_keyboard())
            return

        if state == "gshop_wait_search" and text:
            category = _gshop_pm_search_cat.pop(chat_id, "proxy")
            _gshop_pm_query[(chat_id, category)] = text.strip()[:60]
            user_states.pop(chat_id, None)
            _gshop_pm_show(chat_id, None, category, 0)
            return

        if state == "gshop_wait_bulk_qty" and text:
            ctx, item = _bulk_gshop_item(chat_id)
            if not item:
                user_states.pop(chat_id, None)
                _gshop_bulk_ctx.pop(chat_id, None)
                send_message(chat_id, render_body_text("❌ Session expired. Please select the product again."), reply_markup=main_menu(chat_id))
                return
            minq, maxq = _bulk_gshop_range(item)
            try:
                qty = int(text.strip())
                if qty < minq or qty > maxq:
                    raise ValueError
            except ValueError:
                send_message(chat_id, render_body_text(f"❌ Enter a valid quantity from {minq} to {maxq}."), reply_markup=get_cancel_kb())
                return
            _bulk_gshop_stepper_view(chat_id, None, qty)
            return

        if state == "gshop_wait_markup" and text:
            try:
                pct = float(text.strip().replace("%", ""))
                if pct < 0 or pct > 500:
                    raise ValueError
            except ValueError:
                send_message(chat_id, "০ থেকে ৫০০ এর মধ্যে একটি percentage দিন।", reply_markup=get_cancel_kb())
                return
            bot_settings["guarante_shop_markup_percent"] = pct
            save_db()
            user_states.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"✅ Markup/Commission {pct:g}% সেট হয়েছে।"), reply_markup=system_settings_keyboard())
            return

        # ================= REFER MANAGER MANAGEMENT =================
        if state == "rm_wait_promote_user" and text:
            if not text.strip().isdigit() or int(text.strip()) <= 0:
                send_message(chat_id, "Send a valid numeric Telegram User ID.", reply_markup=get_cancel_kb())
                return
            temp_data[chat_id] = {"refer_manager_uid": str(int(text.strip()))}
            user_states[chat_id] = "rm_wait_promote_pct"
            send_message(chat_id, "Send commission percentage for this Refer Manager (0–100):", reply_markup=get_cancel_kb())
            return

        if state == "rm_wait_promote_pct" and text:
            try:
                pct = float(text.strip().replace("%", ""))
                if not 0 <= pct <= 100: raise ValueError
            except ValueError:
                send_message(chat_id, "Enter a valid commission percentage from 0 to 100.", reply_markup=get_cancel_kb())
                return
            uid = temp_data.get(chat_id, {}).get("refer_manager_uid")
            if not uid:
                user_states.pop(chat_id, None)
                return send_message(chat_id, "Promotion session expired.")
            bot_settings.setdefault("refer_managers", {})[str(uid)] = pct
            save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"{PEM['ok']} User <code>{uid}</code> promoted as Refer Manager with <b>{pct:g}%</b> deposit commission."), reply_markup=main_menu(chat_id))
            send_message(int(uid), render_body_text(
                f"{PEM['gift']} <b>You have been promoted as a Refer Manager.</b>\n"
                f"Your deposit referral commission is <b>{pct:g}%</b>. Use the Refer & Earn button to get your link."
            ), reply_markup=main_menu(int(uid)))
            return

        if state == "rm_wait_edit_user" and text:
            uid = str(int(text.strip())) if text.strip().isdigit() else ""
            if not uid or uid not in bot_settings.get("refer_managers", {}):
                send_message(chat_id, "This User ID is not a Refer Manager. Send a valid manager ID.", reply_markup=get_cancel_kb())
                return
            temp_data[chat_id] = {"refer_manager_uid": uid}
            user_states[chat_id] = "rm_wait_edit_pct"
            send_message(chat_id, f"Current commission: {bot_settings['refer_managers'][uid]}%. Send the new percentage (0–100):", reply_markup=get_cancel_kb())
            return

        if state == "rm_wait_edit_pct" and text:
            try:
                pct = float(text.strip().replace("%", ""))
                if not 0 <= pct <= 100: raise ValueError
            except ValueError:
                send_message(chat_id, "Enter a valid commission percentage from 0 to 100.", reply_markup=get_cancel_kb())
                return
            uid = temp_data.get(chat_id, {}).get("refer_manager_uid")
            if not uid:
                user_states.pop(chat_id, None)
                return send_message(chat_id, "Edit session expired.")
            bot_settings.setdefault("refer_managers", {})[uid] = pct
            save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Commission for <code>{uid}</code> updated to <b>{pct:g}%</b>."), reply_markup=main_menu(chat_id))
            return

        if state == "rm_wait_remove_user" and text:
            uid = str(int(text.strip())) if text.strip().isdigit() else ""
            managers = bot_settings.setdefault("refer_managers", {})
            if not uid or uid not in managers:
                send_message(chat_id, "This User ID is not a Refer Manager.", reply_markup=get_cancel_kb())
                return
            managers.pop(uid, None)
            save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Refer Manager <code>{uid}</code> removed. Their Refer & Earn button will no longer appear."), reply_markup=main_menu(chat_id))
            send_message(int(uid), render_body_text(f"{PEM['warn']} Your Refer Manager access has been removed."), reply_markup=main_menu(int(uid)))
            return

        # ================= STORE-STYLE BULK BUY QUANTITY =================
        if state == "wait_for_bulk_qty" and text:
            _ctx = bulk_contexts.get(chat_id) or {}
            _lo, _hi = _bulk_limits("number")
            try:
                qty = int(text.strip())
                if qty < _lo or qty > _hi:
                    raise ValueError
            except ValueError:
                send_message(chat_id, render_body_text(f"❌ Enter a valid quantity from {_lo} to {_hi}."), reply_markup=get_cancel_kb())
                return
            _svc, _cty = _ctx.get("service"), _ctx.get("country")
            _avail = len(_bulk_stock_entries(_svc, _cty)) if _svc and _cty else 0
            if qty > _avail:
                send_message(chat_id, render_body_text(f"❌ Not enough unused stock. Available: <b>{_avail}</b>."), reply_markup=get_cancel_kb())
                return
            _bulk_stepper_view(chat_id, None, qty)
            return

        if state == "bulk_limit_input" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None)
                return
            info = temp_data.get(chat_id, {})
            scope, field = info.get("bm_scope"), info.get("bm_field")
            try:
                val = int(text.strip())
                if val < 1 or val > 1000:
                    raise ValueError
            except ValueError:
                send_message(chat_id, render_body_text("❌ Enter a number from 1 to 1000."), reply_markup=get_cancel_kb())
                return
            if scope == "all":
                _bulk_set_limit("__all__", field, val)
            else:
                try:
                    _bulk_set_limit(BULK_CATS[int(scope)][0], field, val)
                except Exception:
                    user_states.pop(chat_id, None)
                    _bulk_manage_home(chat_id)
                    return
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"✅ Bulk {field} quantity updated to <b>{val}</b>."))
            _bulk_manage_service(chat_id, scope)
            return

        # ================= DEPOSIT INPUT STATES =================
        if state == "activity_group_wait_id":
            if not is_admin(chat_id):
                user_states.pop(chat_id, None)
                return
            candidate = text.strip()
            if not re.fullmatch(r"-100\d{5,15}", candidate):
                send_message(chat_id, "সঠিক Telegram Supergroup ID দিন। উদাহরণ: <code>-1001234567890</code>")
                return
            bot_settings["activity_group_id"] = candidate
            save_db()
            user_states.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Activity Group successfully set: <code>{html.escape(candidate)}</code>"), reply_markup=main_menu(chat_id))
            return

        if state in {
            "deposit_wait_reference", "deposit_wait_amount", "deposit_wait_gateway",
            "dep_admin_gateway_name", "dep_admin_gateway_account",
            "dep_admin_gateway_description", "dep_admin_gateway_min",
            "dep_admin_gateway_max", "dep_admin_gateway_edit", "dep_admin_gateway_confirm",
            "dep_admin_rate", "dep_admin_commission", "dep_admin_help_video",
            "dep_admin_api_key", "dep_admin_public_url"
        }:
            if text.lower() in ("/cancel", "cancel"):
                user_states.pop(chat_id, None)
                temp_data.pop(chat_id, None)
                send_message(chat_id, "Deposit operation cancelled.", reply_markup=main_menu(chat_id))
                return
            if state.startswith("dep_admin_") and not is_admin(chat_id):
                user_states.pop(chat_id, None)
                temp_data.pop(chat_id, None)
                return
            if _deposit_handle_text(chat_id, state, text, msg.get("message_id")): 
                return

        # ================= SUPPORT USER MESSAGE =================
        if state == "support_wait_message" and (text or msg.get("caption")):
            support_text = text or msg.get("caption", "")
            u = get_user(chat_id)
            uname = u.get("username") or msg.get("from", {}).get("username") or "Not set"
            full_name = u.get("profile_name") or msg.get("from", {}).get("first_name") or "User"
            ticket = render_body_text(
                f"{PEM['msg']} <b>NEW SUPPORT MESSAGE</b>\n"
                f"━━━━━━━━━━━━━━━━━━\n"
                f"<b>User:</b> <a href='tg://user?id={chat_id}'>{html.escape(str(full_name))}</a>\n"
                f"<b>Username:</b> @{html.escape(str(uname).lstrip('@'))}\n"
                f"<b>User ID:</b> <code>{chat_id}</code>\n\n"
                f"<b>Message:</b>\n{html.escape(str(support_text))}"
            )
            delivered = 0
            for admin_id in bot_settings.get("admins", [OWNER_ID]):
                try:
                    r = send_message(admin_id, ticket, reply_markup=support_ticket_keyboard(chat_id))
                    if r and r.get("ok"): delivered += 1
                except Exception as e:
                    print(f"Support delivery error: {e}")
            if delivered:
                send_message(chat_id, render_body_text(f"{PEM['ok']} <b>Message sent to Support.</b>\n\nPlease wait for an admin reply."), reply_markup=main_menu(chat_id))
            else:
                send_message(chat_id, render_body_text(f"{PEM['warn']} <b>Support is temporarily unavailable.</b>\nPlease try again later."), reply_markup=main_menu(chat_id))
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            return

        # ================= SUPPORT ADMIN SETTINGS / REPLY =================
        if state == "support_admin_link" and text:
            link = text.strip()
            if not (link.startswith("https://t.me/") or link.startswith("http://t.me/") or link.startswith("https://telegram.me/") or link.startswith("http://telegram.me/")):
                send_message(chat_id, render_body_text(f"{PEM['warn']} <b>Invalid support link.</b>\nPlease send a valid Telegram link."))
                return
            bot_settings["support_link"] = link
            save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            send_message(chat_id, support_management_text(), reply_markup=support_management_keyboard())
            return

        if state == "support_admin_name" and text:
            name = text.strip()[:40]
            if not name:
                return
            bot_settings["support_button_name"] = name
            save_db()
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            send_message(chat_id, support_management_text(), reply_markup=support_management_keyboard())
            return

        if state == "support_admin_reply" and (text or msg.get("caption")):
            target = str(temp_data.get(chat_id, {}).get("target_user", ""))
            reply_text = text or msg.get("caption", "")
            if target and str(target).isdigit():
                target_id = int(target)
                r = send_message(target_id, render_body_text(f"{PEM['msg']} <b>SUPPORT REPLY</b>\n━━━━━━━━━━━━━━━━━━\n{html.escape(str(reply_text))}"), reply_markup=main_menu(target_id))
                if r and r.get("ok"):
                    old_msg = temp_data.get(chat_id, {}).get("msg_id")
                    if old_msg:
                        edit_message(chat_id, old_msg, render_body_text(f"{PEM['ok']} <b>SUPPORT REPLIED</b>\n\n<b>User ID:</b> <code>{html.escape(target)}</code>\n<b>Reply:</b> {html.escape(str(reply_text))}"), reply_markup=None)
                else:
                    send_message(chat_id, render_body_text(f"{PEM['warn']} <b>Could not deliver the reply.</b>"))
            user_states.pop(chat_id, None); temp_data.pop(chat_id, None)
            return

        # 🌟 Auto Captcha Panel Setup Flow 
        if False:
            pass
            
            
            
            
            
            
            

        # --- Admin configuration flows ---
        elif state == "maintenance_wait_description" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None)
                return
            description = text.strip()
            if not description:
                send_message(chat_id, "Please send a non-empty maintenance description.", reply_markup=get_cancel_kb())
                return
            bot_settings["maintenance_description"] = description[:3500]
            bot_settings["maintenance_mode"] = True
            save_db()
            user_states.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Maintenance mode enabled.\n\nUser notice:\n{html.escape(description[:3500])}"), reply_markup=main_menu(chat_id))
            return

        elif state == "currency_wait_rate" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None)
                return
            try:
                rate = float(text.replace(",", "").strip())
                if rate <= 0 or rate > 1000000:
                    raise ValueError
            except ValueError:
                send_message(chat_id, "Send a valid exchange rate greater than zero (1 USD = how many BDT?).", reply_markup=get_cancel_kb())
                return
            bot_settings["usd_to_bdt_rate"] = rate
            save_db()
            user_states.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Exchange rate saved: 1 USD = BDT {rate:,.4f}. Current currency: {get_currency_mode()}"), reply_markup=main_menu(chat_id))
            return

        # --- User Management Flows ---
        elif state == "wait_for_um_bal_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID! Please send a numeric User ID."), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc = db.collection('users').document(str(target_uid)).get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                current_bal = doc.to_dict().get('balance', 0.0)
                temp_data[chat_id]["target_uid"] = target_uid
                user_states[chat_id] = "wait_for_um_bal_amt"
                send_message(chat_id, render_body_text(f"✅ User found!\n💰 Current Balance: {format_money(current_bal)}\n\n📝 Send the amount to ADD (e.g. 50) or REMOVE (e.g. -50) in {get_currency_mode()}:"), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_bal_amt" and text:
            try:
                amt = amount_to_bdt(float(text.replace(",", "").strip()))
                target_uid = temp_data[chat_id]["target_uid"]
                update_balance(target_uid, amt)
                send_message(chat_id, render_body_text(f"{PEM['ok']} Balance updated successfully for {target_uid}!"), reply_markup=main_menu(chat_id))
                send_message(target_uid, render_body_text(f"🔔 Your balance has been adjusted by <b>{format_money(amt)}</b> by an Admin."))
                del user_states[chat_id]
                del temp_data[chat_id]
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid amount! Please send a number."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_um_ban_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc_ref = db.collection('users').document(str(target_uid))
                doc = doc_ref.get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                current_status = doc.to_dict().get("banned", False)
                new_status = not current_status
                doc_ref.update({"banned": new_status})
                
                user_banned_cache[target_uid] = {'banned': new_status, 'time': time.time()}
                
                status_text = "BANNED 🚫" if new_status else "UNBANNED ✅"
                send_message(chat_id, render_body_text(f"✅ User {target_uid} has been {status_text}!"), reply_markup=main_menu(chat_id))
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        elif state == "wait_for_um_prof_uid" and text:
            target_uid_str = text.strip()
            if not target_uid_str.isdigit():
                send_message(chat_id, render_body_text("❌ Invalid ID!"), reply_markup=get_cancel_kb())
                return
            target_uid = int(target_uid_str)
            if db:
                doc = db.collection('users').document(str(target_uid)).get()
                if not doc.exists:
                    send_message(chat_id, render_body_text("❌ User not found in database!"), reply_markup=get_cancel_kb())
                    return
                data = doc.to_dict()
                is_verified = True if data.get('total_otps', 0) > 0 else data.get('verified', False)
                prof_text = f"""➖➖➖➖➖➖➖➖
👤 <b>USER PROFILE</b>
➖➖➖➖➖➖➖➖
🆔 ID: <code>{target_uid}</code>
💰 Balance: {format_money(data.get('balance', 0.0))}
🤝 Total Refers: {data.get('total_refers', 0)}
🔐 Total OTPs: {data.get('total_otps', 0)}
✅ Verified: {is_verified}
🚫 Banned: {data.get('banned', False)}
➖➖➖➖➖➖➖➖"""
                kb = {"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "user_management", "style": "primary"}]]}
                send_message(chat_id, render_body_text(prof_text), reply_markup=kb)
                del user_states[chat_id]
                del temp_data[chat_id]
            return

        elif state == "wait_for_traffic_time" and text:
            try:
                minutes = int(text.strip())
                if minutes < 1 or minutes > 1440:
                    raise ValueError
                bot_settings["traffic_window_minutes"] = minutes
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"📊 <b>Traffic time updated</b>\n\nLast <b>{minutes} minutes</b> of OTP traffic will now be counted."), reply_markup={"inline_keyboard": [[{"text": "Back to Traffic Settings", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "md_edit_traffic", "style": "primary"}], [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]]})
            except Exception:
                send_message(chat_id, render_body_text("❌ Invalid time. Send a whole number from 1 to 1440."))
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return

        # --- Reply Keyboard Emoji Settings ---
        elif state == "wait_for_reply_keyboard_emoji" and text:
            try:
                button_name = temp_data[chat_id]["reply_button"]
                emoji_id = None
                for ent in msg.get("entities", []):
                    if ent.get("type") == "custom_emoji" and ent.get("custom_emoji_id"):
                        emoji_id = str(ent.get("custom_emoji_id"))
                        break
                raw = text.strip()
                if emoji_id is None and raw.isdigit():
                    emoji_id = raw
                if not emoji_id:
                    send_message(chat_id, render_body_text("<b>Invalid Premium Emoji</b>\n\nSend a Premium Custom Emoji, or send its Custom Emoji ID."), reply_markup=get_cancel_kb())
                    return
                bot_settings.setdefault("reply_keyboard_emojis", {})[button_name] = emoji_id
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"{PEM['ok']} <b>Reply Keyboard Emoji Updated</b>\n\n<b>Button:</b> {html.escape(button_name)}\n<b>Emoji ID:</b> <code>{emoji_id}</code>"), reply_markup=reply_keyboard_emoji_settings_keyboard())
            except Exception as e:
                send_message(chat_id, render_body_text(f"{PEM['no']} Error: {html.escape(str(e))}"), reply_markup=get_cancel_kb())
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return

        # --- Menu Design Flow ---
        elif state == "wait_for_menu_text" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                formatted_html_text = extract_premium_html(msg)
                
                bot_settings["custom_messages"][menu_key]["text"] = formatted_html_text
                save_db()
                
                delete_message(chat_id, msg["message_id"])
                
                preview_text = render_body_text(formatted_html_text)
                success_text = f"{PEM['ok']} <b>Message Body Updated successfully!</b>\n\n🎨 <b>Editing: {menu_key.upper()}</b>\n\nPreview of current Text:\n{preview_text}"
                edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(success_text), reply_markup=menu_edit_options_keyboard(menu_key))
            except Exception as e:
                send_message(chat_id, f"❌ Error saving text: {e}")
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return
            
        elif state == "wait_for_menu_btn" and text:
            try:
                menu_key = temp_data[chat_id]["menu_key"]
                if "-" in text:
                    parts = text.split("-", 1)
                    btn_text = parts[0].strip()
                    btn_url = parts[1].strip()
                    
                    emoji_id = None
                    emoji_char = ""
                    for ent in msg.get("entities", []):
                        if ent.get("type") == "custom_emoji":
                            emoji_id = ent.get("custom_emoji_id")
                            offset = ent.get("offset", 0)
                            length = ent.get("length", 0)
                            b_text = text.encode('utf-16-le')
                            emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                            break
                            
                    if emoji_char:
                        btn_text = btn_text.replace(emoji_char, "").strip()
                        
                    btn_data = {"text": btn_text, "url": btn_url, "style": "primary"}
                    if emoji_id:
                        btn_data["icon_custom_emoji_id"] = emoji_id
                        
                    bot_settings["custom_messages"][menu_key]["buttons"].append(btn_data)
                    save_db()
                    delete_message(chat_id, msg["message_id"])
                    edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"{PEM['gear']} <b>Edit Inline Buttons: {menu_key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(menu_key))
                else:
                    send_message(chat_id, render_body_text(f"{PEM['no']} Invalid format. Use <code>Button Text - https://link.com</code>"))
            except Exception as e:
                 pass
            finally:
                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
            return

        elif state == "wait_for_test_service" and text:
            temp_data[chat_id]["service"] = text.strip()
            user_states[chat_id] = "wait_for_test_number"
            send_message(chat_id, render_body_text("📝 Send the full international number (example: +14165551234). Country will be detected from its prefix."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_test_number" and text:
            number = _normalize_uploaded_number(text.strip())
            iso = resolve_number_iso(number or "")
            if not number or iso == "XX":
                send_message(chat_id, render_body_text("❌ Could not detect the country. Send a valid number with its international prefix, e.g. +14165551234."), reply_markup=get_cancel_kb())
                return
            temp_data[chat_id]["number"] = number
            temp_data[chat_id]["iso"] = iso
            user_states[chat_id] = "wait_for_test_message"
            country = country_full_name(iso)
            flag_html = get_premium_flag_html_by_iso(iso)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Detected country: {flag_html} <b>{html.escape(country)}</b>\n\n📝 Now send the complete SMS message. OTP and language will be detected automatically."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_test_message" and text:
            message = text.strip()
            otp = extract_otp_code(message)
            if not otp:
                send_message(chat_id, render_body_text("❌ Could not detect an OTP in that message. Please send the complete SMS message again."), reply_markup=get_cancel_kb())
                return
            ctx = temp_data.get(chat_id, {})
            ctx.update({"message": message, "otp": otp, "language": detect_language(message)})
            temp_data[chat_id] = ctx
            iso = ctx.get("iso", "XX")
            flag_html = get_premium_flag_html_by_iso(iso)
            confirm_text = (
                f"🧪 <b>CONFIRM TEST OTP</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"📦 Service: <b>{html.escape(ctx.get('service', ''))}</b>\n"
                f"🌍 Country: {flag_html} <b>{html.escape(country_full_name(iso))}</b>\n"
                f"📱 Number: <code>{html.escape(ctx.get('number', ''))}</code>\n"
                f"🔢 Detected OTP: <code>{html.escape(otp)}</code>\n"
                f"🌐 Detected language: <b>{html.escape(ctx['language'])}</b>\n"
                f"💬 Message: <code>{html.escape(message[:700])}</code>\n━━━━━━━━━━━━━━━━━━\n"
                "Confirm করলে এই OTP বর্তমান Inbox ও Group template-এ পাঠানো হবে।"
            )
            user_states[chat_id] = "wait_for_test_confirm"
            send_message(chat_id, render_body_text(confirm_text), reply_markup={"inline_keyboard": [
                [{"text": "Confirm & Send", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "test_otp_confirm", "style": "success"}],
                [{"text": "Cancel", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "test_otp_cancel", "style": "danger"}]
            ]})
            return

        elif state == "wait_for_mask_emoji":
            entities = msg.get("entities", [])
            custom_emoji_id = None
            emoji_text = ""
            for ent in entities:
                if ent.get("type") == "custom_emoji":
                    custom_emoji_id = ent.get("custom_emoji_id")
                    offset = ent.get("offset", 0)
                    length = ent.get("length", 0)
                    b_text = msg.get("text", "").encode("utf-16-le")
                    emoji_text = b_text[offset*2:(offset+length)*2].decode("utf-16-le")
                    break
            if custom_emoji_id:
                bot_settings["mask_emoji"] = {"id": custom_emoji_id, "char": emoji_text}
            else:
                literal_mask = str(msg.get("text", "")).strip()
                if not literal_mask or len(literal_mask) > 16 or "\n" in literal_mask:
                    send_message(chat_id, render_body_text(f"{PEM['no']} Send one Premium Emoji or a short text mask such as <code>ABC12</code> or <code>DXA</code>."), reply_markup=emoji_settings_keyboard())
                    return
                bot_settings["mask_emoji"] = {"id": "", "char": literal_mask}
            save_db()
            edit_id = temp_data.get(chat_id, {}).get("msg_id")
            if edit_id:
                edit_message(chat_id, edit_id, render_body_text(f"{PEM['ok']} Number mask updated successfully: <code>{html.escape(str(bot_settings['mask_emoji'].get('char', '')))}</code>"), reply_markup=emoji_settings_keyboard())
            else:
                send_message(chat_id, render_body_text(f"{PEM['ok']} Number mask updated successfully."), reply_markup=emoji_settings_keyboard())
            delete_message(chat_id, msg.get("message_id"))
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            return

        elif state == "wait_for_emoji_extract":
            entities = msg.get("entities", [])
            custom_emoji_id = None
            emoji_text = ""
            for ent in entities:
                if ent.get("type") == "custom_emoji":
                    custom_emoji_id = ent.get("custom_emoji_id")
                    offset = ent.get("offset", 0)
                    length = ent.get("length", 0)
                    b_text = msg.get("text", "").encode('utf-16-le')
                    emoji_text = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                    break
            
            if custom_emoji_id:
                temp_data[chat_id] = {"id": custom_emoji_id, "char": emoji_text}
                user_states[chat_id] = "wait_for_emoji_details"
                send_message(chat_id, render_body_text(f"{PEM['ok']} Emoji ID পাওয়া গেছে: <code>{custom_emoji_id}</code>\n\n📌 এখন এটি সেভ করার জন্য টাইপ এবং নাম লিখুন।\n\n<b>ফরমেট:</b>\n`FLAG | 880 | BD | Bangladesh`\nঅথবা\n`APP | WhatsApp`"), reply_markup=get_cancel_kb())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} কোনো Premium Emoji পাওয়া যায়নি! দয়া করে Custom Emoji সেন্ড করুন।"), reply_markup=get_cancel_kb())
            return
            
        elif state == "wait_for_emoji_details" and text:
            parts = [p.strip() for p in text.split("|")]
            mode = parts[0].upper()
            eid = temp_data[chat_id]["id"]
            char = temp_data[chat_id]["char"]
            
            if mode == "FLAG" and len(parts) == 4:
                code, iso, name = parts[1], parts[2], parts[3]
                store_premium_flag(code, iso, {"char": char, "iso": iso.upper(), "name": name, "id": eid})
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} Flag Emoji সেভ হয়েছে!\nCode: {code} | Name: {name}"), reply_markup=emoji_settings_keyboard())
            elif mode == "APP" and len(parts) == 2:
                name = parts[1]
                bot_settings["premium_apps"][name.upper()] = {"char": char, "id": eid, "name": name.title()}
                save_db()
                send_message(chat_id, render_body_text(f"{PEM['ok']} App Emoji সেভ হয়েছে!\nName: {name}"), reply_markup=emoji_settings_keyboard())
            else:
                send_message(chat_id, render_body_text(f"{PEM['no']} ফরম্যাট ভুল!\n\nসঠিক ফরম্যাট:\n`FLAG | 880 | BD | Bangladesh`\n`APP | WhatsApp`"))
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state in ["wait_for_flag_txt", "wait_for_app_txt"] and "document" in msg:
            doc = msg["document"]
            if not doc["file_name"].endswith(".txt"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a .txt file only."))
                return
            file_id = doc["file_id"]
            file_info = requests.get(f"{BASE_URL}/getFile?file_id={file_id}").json()
            file_path = file_info["result"]["file_path"]
            content = requests.get(f"{FILE_URL}{file_path}").text
            
            mode = "flags" if state == "wait_for_flag_txt" else "apps"
            count = 0
            
            _flag_upload_seen = set()
            if mode == "flags":
                bot_settings["country_prefix_map"] = {}
                for line in content.splitlines():
                    json_match = re.search(r'(\{.*\})', line)
                    if json_match:
                        try:
                            data = json.loads(json_match.group(1))
                            char = data.get("emoji")
                            eid = data.get("id")
                            
                            prefix_str = line[:json_match.start()].strip()
                            code_match = re.search(r'\((\d+)\)', prefix_str)
                            iso_match = re.search(r'\(([A-Za-z]+)\)', prefix_str)
                            
                            if code_match and iso_match and char and eid:
                                code = code_match.group(1)
                                iso = iso_match.group(1).upper()
                                name = prefix_str.replace(f"({code})", "").replace(f"({iso_match.group(1)})", "").replace(char, "").strip()
                                prefixes = data.get("prefixes")
                                if not isinstance(prefixes, list):
                                    prefixes = [code]
                                store_premium_flag(code, iso, {"char": char, "iso": iso, "name": name, "id": eid, "prefixes": prefixes}, fresh=_flag_upload_seen)
                                prefix_map = bot_settings.setdefault("country_prefix_map", {})
                                for raw_prefix in prefixes:
                                    prefix = re.sub(r"\D", "", str(raw_prefix or ""))
                                    if not prefix:
                                        continue
                                    if prefix == code:
                                        prefix_map.setdefault(prefix, iso)
                                    else:
                                        prefix_map[prefix] = iso
                                count += 1
                        except: pass
            else:
                premium_apps = bot_settings.setdefault("premium_apps", {})
                if not isinstance(premium_apps, dict):
                    premium_apps = {}; bot_settings["premium_apps"] = premium_apps
                invalid_lines = 0
                for raw_line in content.splitlines():
                    line = raw_line.strip().lstrip("\ufeff")
                    if not line or line.startswith("#"): continue
                    try:
                        match = re.search(r"(\{.*\})\s*$", line)
                        if match:
                            data = json.loads(match.group(1))
                            prefix = line[:match.start()].strip()
                            name = str(data.get("name") or data.get("service") or prefix).strip()
                            prefix_emoji = data.get("emoji") or data.get("char") or data.get("symbol") or ""
                            if not data.get("name") and not data.get("service") and prefix_emoji:
                                name = name.replace(str(prefix_emoji), "").strip()
                        else:
                            parts = [x.strip() for x in line.split("|")]
                            if len(parts) >= 4 and parts[0].upper() in ("APP", "SERVICE"):
                                name = parts[1]; data = {"emoji": parts[2], "id": parts[3]}
                            else:
                                invalid_lines += 1; continue
                        char = str(data.get("emoji") or data.get("char") or data.get("symbol") or "").strip()
                        eid = str(data.get("id") or data.get("custom_emoji_id") or data.get("emoji_id") or "").strip()
                        aliases = data.get("aliases", [])
                        if isinstance(aliases, str): aliases = [x.strip() for x in re.split(r"[,;]", aliases) if x.strip()]
                        if not isinstance(aliases, list): aliases = []
                        name = str(name or "").strip()
                        if not name or not char or not eid.isdigit():
                            invalid_lines += 1; continue
                        record = {"char": char, "id": eid, "name": name,
                                  "aliases": [str(x).strip() for x in aliases if str(x).strip()]}
                        premium_apps[name.upper()] = record
                        for alias in record["aliases"]: premium_apps.setdefault(alias.upper(), dict(record))
                        count += 1
                    except (ValueError, TypeError, AttributeError, json.JSONDecodeError):
                        invalid_lines += 1

            save_db()
            if mode == "apps":
                if count:
                    status = f"{PEM['ok']} Successfully loaded {count} Service Premium Emojis!"
                    if invalid_lines: status += f"\n{invalid_lines} invalid/unsupported line(s) skipped."
                else:
                    status = f"{PEM['no']} কোনো valid Service Premium Emoji পাওয়া যায়নি। TXT format/Emoji ID চেক করুন।"
            else:
                status = f"{PEM['ok']} Successfully loaded {count} Emojis!"
            send_message(chat_id, render_body_text(status), reply_markup=emoji_settings_keyboard())
            del user_states[chat_id]
            return

        elif state == "wait_for_broadcast":
            msg_id = msg["message_id"]
            status_res = send_message(chat_id, render_body_text(f"{PEM['ok']} Broadcast started..."))
            status_msg_id = None
            try:
                if status_res and status_res.get("ok") and status_res.get("result"):
                    status_msg_id = status_res["result"].get("message_id")
            except Exception:
                pass
            threading.Thread(target=broadcast_copymessage, args=(chat_id, msg_id, status_msg_id), daemon=True).start()
            del user_states[chat_id]
            return

        elif state == "wait_for_database_upload" and "document" in msg:
            doc = msg["document"]
            filename = doc.get("file_name", "")
            if not filename.lower().endswith(".zip"):
                send_message(chat_id, render_body_text(f"{PEM['no']} Please upload a <b>.zip</b> database backup."))
                return
            try:
                file_id = doc["file_id"]
                file_info_res = requests.get(f"{BASE_URL}/getFile?file_id={file_id}", timeout=15).json()
                if not file_info_res.get("ok"):
                    raise ValueError("Telegram could not locate the uploaded backup")
                file_path = file_info_res["result"]["file_path"]
                download_res = requests.get(f"{FILE_URL}{file_path}", timeout=60)
                download_res.raise_for_status()
                raw = download_res.content

                # Validate the complete backup BEFORE replacing any live database files.
                with zipfile.ZipFile(io.BytesIO(raw), "r") as z:
                    names = set(z.namelist())
                    required = {"bot_data.json", "local_db.json"}
                    if not required.issubset(names):
                        raise ValueError("Backup must contain bot_data.json and local_db.json")
                    restored_files = {}
                    for name in ("bot_data.json", "local_db.json", "users_list.json"):
                        if name in names:
                            payload = z.read(name)
                            if name.endswith(".json"):
                                parsed = json.loads(payload.decode("utf-8"))
                                if not isinstance(parsed, dict if name != "users_list.json" else list):
                                    raise ValueError(f"Invalid structure in {name}")
                            restored_files[name] = payload

                # Atomically replace each file, then reload BOTH data stores.
                for name, payload in restored_files.items():
                    tmp_name = name + ".restore.tmp"
                    with open(tmp_name, "wb") as out:
                        out.write(payload)
                        out.flush()
                        os.fsync(out.fileno())
                    os.replace(tmp_name, name)

                # Critical fix: LocalStore was initialized before upload. Reload its
                # in-memory collections so restored user balances/history are visible.
                with db.lock:
                    db._load()
                load_db()  # reload stock, sessions, settings and other bot_data.json state
                user_cache.clear()  # discard stale zero-balance user cache
                
                # Rebuild the broadcast/user index from the restored user collection.
                restored_user_ids = set()
                for user_doc in db.collection("users").select([]).stream():
                    restored_user_ids.add(str(user_doc.id))
                if "users_list.json" in restored_files:
                    try:
                        restored_user_ids.update(str(x) for x in json.loads(restored_files["users_list.json"].decode("utf-8")))
                    except Exception:
                        pass
                all_known_users.clear()
                all_known_users.update(restored_user_ids)
                _save_users_list()

                if chat_id in user_states: del user_states[chat_id]
                if chat_id in temp_data: del temp_data[chat_id]
                send_message(chat_id, render_body_text(
                    f"{PEM['ok']} <b>Database restored successfully.</b>\n\n"
                    f"👤 Users restored: <b>{len(restored_user_ids)}</b>\n"
                    f"💰 User balances and histories reloaded from local_db.json."
                ), reply_markup=main_menu(chat_id))
            except Exception as e:
                print(f"Database restore error: {e}")
                send_message(chat_id, render_body_text(
                    f"{PEM['no']} <b>Database restore failed.</b>\n"
                    "The backup is invalid or corrupted. Existing database files were not intentionally cleared."
                ), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_special_users" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None)
                return
            ids = []
            for token in re.split(r"[,\s]+", text.strip()):
                if token.isdigit():
                    try:
                        uid = int(token)
                        if uid > 0 and uid not in ids:
                            ids.append(uid)
                    except ValueError:
                        pass
            if not ids:
                send_message(chat_id, render_body_text("<b>Invalid User ID.</b>\nPlease send one or more numeric Telegram user IDs."), reply_markup=get_cancel_kb())
                return
            bot_settings["special_users"] = ids
            save_db()
            user_states.pop(chat_id, None)
            send_message(chat_id, special_user_management_text(), reply_markup={"inline_keyboard": [
                [{"text": "Set Special User", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "special_users", "style": "success"}],
                [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}]
            ]})
            return

        elif state == "wait_for_paid_expiry" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None)
                temp_data.pop(chat_id, None)
                return
            try:
                val = int(text.strip())
                if not (1 <= val <= 43200):
                    raise ValueError
                bot_settings["paid_expiry_minutes"] = val
                save_db()
            except ValueError:
                send_message(chat_id, render_body_text("Invalid value. Enter 1–43200 minutes."), reply_markup=get_cancel_kb())
                return
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"No-OTP refund time updated to {val} minutes."), reply_markup=system_settings_keyboard())
            return

        elif state == "wait_for_cancel_cooldown" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None)
                return
            try:
                val = int(text.strip())
                if not (1 <= val <= 1440):
                    raise ValueError
                bot_settings["cancel_cooldown_minutes"] = val
                save_db()
            except ValueError:
                send_message(chat_id, render_body_text("Invalid value. Enter 1–1440 minutes."), reply_markup=get_cancel_kb())
                return
            user_states.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"Cancel cooldown updated to {val} minutes."), reply_markup=system_settings_keyboard())
            return

        elif state == "wait_for_service_country_price" and text:
            if not is_admin(chat_id):
                user_states.pop(chat_id, None)
                temp_data.pop(chat_id, None)
                return
            info = temp_data.get(chat_id, {})
            service, country = info.get("price_service"), info.get("price_country")
            if not service or not country:
                user_states.pop(chat_id, None)
                temp_data.pop(chat_id, None)
                send_message(chat_id, render_body_text("Service/country selection expired. Open Price Manager again."))
                return
            try:
                entered = float(text.replace(",", "").strip())
                if not (0 <= entered <= 100000000):
                    raise ValueError
                new_price = amount_to_bdt(entered)
            except ValueError:
                send_message(chat_id, render_body_text("Invalid price. Enter a number 0 or greater."), reply_markup=get_cancel_kb())
                return
            bot_settings.setdefault("service_country_prices", {})[_price_pair_key(service, country)] = new_price
            save_db()
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            send_message(chat_id, render_body_text(f"Price updated successfully.\n<b>{html.escape(service)} - {html.escape(country)}</b>\nNew price: <b>{format_money(new_price)}</b>"), reply_markup=system_settings_keyboard())
            return

        # ================= NUMBER UPLOAD (number + API URL, with price) =================
        elif state == "wait_for_txt" and "document" in msg:
            doc = msg["document"]
            filename = doc.get("file_name", "numbers.txt")
            file_id = doc["file_id"]
            try:
                file_info = requests.get(f"{BASE_URL}/getFile", params={"file_id": file_id}, timeout=15).json()
                if not file_info.get("ok"): raise ValueError("Telegram could not prepare the file")
                file_path = file_info["result"]["file_path"]
                raw_file = requests.get(f"{FILE_URL}{file_path}", timeout=60).content
                file_text = None
                for enc in ("utf-8-sig", "utf-16", "gb18030", "latin-1"):
                    try:
                        file_text = raw_file.decode(enc)
                        break
                    except Exception:
                        continue
                pairs, skipped, dupes = parse_number_url_lines(file_text or "")
                if not pairs:
                    send_message(chat_id, render_body_text(
                        f"{PEM['no']} <b>No valid lines found.</b>\n\nEach line must be:\n"
                        f"<code>+13438839116 http://www.smstx.top/api/sms/record?key=XXXX</code>"), reply_markup=get_cancel_kb())
                    return
                temp_data[chat_id] = {"pairs": pairs, "numbers": [p[0] for p in pairs], "filename": filename}
                user_states[chat_id] = "wait_for_service"
                extra = ""
                if skipped or dupes:
                    extra = f"\n⚠️ Skipped invalid lines: <b>{skipped}</b> | Duplicates: <b>{dupes}</b>"
                send_message(chat_id, render_body_text(
                    f"{PEM['ok']} <b>File received successfully.</b>\n\n📁 File: <code>{html.escape(filename)}</code>\n"
                    f"🔢 Numbers found: <b>{len(pairs)}</b>{extra}\n\n📌 Enter the service name (e.g., WHATSAPP):"), reply_markup=get_cancel_kb())
            except Exception as e:
                print(f"Number file parse error ({filename}): {e}")
                send_message(chat_id, render_body_text(f"{PEM['no']} <b>Could not read this file.</b>\nPlease upload a .txt file."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_service" and text:
            temp_data[chat_id]["service"] = text.strip().upper()
            user_states[chat_id] = "wait_for_file_rate"
            send_message(chat_id, render_body_text(
                f"{PEM['ok']} Service saved: <b>{html.escape(temp_data[chat_id]['service'])}</b>\n\n"
                f"🌍 Country will be detected automatically from each number's international prefix.\n"
                f"💰 Enter the <b>price ({get_currency_mode()})</b> per number. You can use <code>0</code> for free numbers."), reply_markup=get_cancel_kb())
            return

        elif state == "wait_for_file_rate" and text:
            try:
                entered_price = float(text.replace(",", "").strip())
                if not (0 <= entered_price <= 100000000):
                    raise ValueError
                price = amount_to_bdt(entered_price)
            except ValueError:
                send_message(chat_id, render_body_text("❌ Invalid price! Please enter a number 0 or greater."), reply_markup=get_cancel_kb())
                return

            service = temp_data[chat_id]["service"]
            pairs = temp_data[chat_id]["pairs"]
            country_groups = {}
            unknown = []
            for n, u in pairs:
                iso = resolve_number_iso(n)
                if iso == "XX":
                    unknown.append(n)
                    continue
                country = country_full_name(iso)
                country_groups.setdefault((iso, country), []).append((n, u))
            if not country_groups:
                send_message(chat_id, render_body_text(
                    "❌ Country could not be detected from the uploaded numbers. Please upload numbers with full international prefixes, such as +14165551234."), reply_markup=get_cancel_kb())
                return

            added_total = 0
            notices = []
            with purchase_lock:
                for (iso, country), group_pairs in country_groups.items():
                    batch_id = str(uuid.uuid4())[:8]
                    number_batches[batch_id] = {
                        "filename": temp_data[chat_id]["filename"],
                        "service": service,
                        "country": country,
                        "country_iso": iso,
                        "price": price,
                        "numbers": [{"num": n, "url": u, "shares": 0, "used_by": []} for n, u in group_pairs]
                    }
                    added_total += len(group_pairs)
                    app_full_name, prem_app_html = get_service_info_html(service)
                    prem_flag_html = get_premium_flag_html_by_iso(iso)
                    _qty = f"{len(group_pairs):02d}"
                    _btn_cb = f"g_s_{service}"
                    if len(_btn_cb.encode("utf-8")) > 64:
                        _btn_cb = "back_to_services"
                    notices.append((_info_table_card(
                        f"{prem_app_html} {html.escape(service)} New Numbers Added! {prem_flag_html}",
                        [("5352838545826420397", "📦", "SERVICE", f"{prem_app_html} <b>{html.escape(service.upper())}</b>"),
                         ("5780471598922337683", "🌍", "COUNTRY", f"{prem_flag_html} <b>{html.escape(country.upper())}</b>"),
                         ("5190899075968441286", "💰", "PRICE", f"<b>{format_money(price)}</b>"),
                         ("5352862640592949843", "🔢", "QUANTITY", f"<b>{_qty}</b>")]
                    ), {"inline_keyboard": [[{"text": "Buy Number", "icon_custom_emoji_id": "5337132498965010628",
                                              "callback_data": _btn_cb, "style": "success"}]]}))
                bot_settings["number_country"] = {}
                total_uploaded_stats += added_total
                save_db()

            extra = f"\nUnrecognized numbers skipped: <b>{len(unknown)}</b>" if unknown else ""
            status_res = send_message(chat_id, render_body_text(
                f"{PEM['ok']} <b>Numbers added to stock.</b>\nAdded: <b>{added_total}</b>\nCountries detected: <b>{len(country_groups)}</b>\n"
                f"Price: <b>{format_money(price)}</b> per number{extra}\n\nStarting broadcast..."))
            status_msg_id = None
            try:
                if status_res and status_res.get("ok") and status_res.get("result"):
                    status_msg_id = status_res["result"].get("message_id")
            except Exception:
                pass

            def simple_broadcast():
                for u_id in list(all_known_users):
                    for notice, notice_kb in notices:
                        try:
                            send_message(u_id, notice, reply_markup=notice_kb)
                        except Exception as e:
                            print(f"New number broadcast failed for {u_id}: {e}")
                        time.sleep(0.035)
                if status_msg_id:
                    try:
                        delete_message(chat_id, status_msg_id)
                    except Exception:
                        pass
            threading.Thread(target=simple_broadcast, daemon=True).start()
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            return

















        elif state == "wait_for_add_fj" and text:
            bot_settings["fj_channels"].append(parse_chat_id(text))
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🔗 <b>FORCE JOIN SYSTEM</b>\nManage channels below:\n<i>(Note: For private links, use numeric IDs like -100...)</i>"), reply_markup=fj_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_add_adm" and text:
            if text.isdigit():
                bot_settings["admins"].append(int(text))
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("👥 <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return

        elif state == "wait_for_add_fw_id" and text:
            bot_settings["fw_groups"].append({"chat_id": text.strip(), "buttons": []})
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_add_fw_btn" and text:
            fw_idx = temp_data[chat_id]["fw_idx"]
            if "-" in text:
                parts = text.split("-", 1)
                btn_text = parts[0].strip()
                btn_url = parts[1].strip()
                
                emoji_id = None
                emoji_char = ""
                for ent in msg.get("entities", []):
                    if ent.get("type") == "custom_emoji":
                        emoji_id = ent.get("custom_emoji_id")
                        offset = ent.get("offset", 0)
                        length = ent.get("length", 0)
                        b_text = text.encode('utf-16-le')
                        emoji_char = b_text[offset*2:(offset+length)*2].decode('utf-16-le')
                        break
                
                if emoji_char:
                    btn_text = btn_text.replace(emoji_char, "").strip()
                    
                btn_data = {"text": btn_text, "url": btn_url}
                if emoji_id:
                    btn_data["icon_custom_emoji_id"] = emoji_id
                    
                bot_settings["fw_groups"][fw_idx]["buttons"].append(btn_data)
                save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][fw_idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(fw_idx))
            del user_states[chat_id]
            del temp_data[chat_id]
            return
            
        elif state == "wait_for_otp_link" and text:
            bot_settings["otp_link"] = text.strip()
            save_db()
            delete_message(chat_id, msg["message_id"])
            edit_message(chat_id, temp_data[chat_id]["msg_id"], render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return






        elif state == "set_dxa":
            msg_id = temp_data[chat_id]["msg_id"]
            key = temp_data[chat_id]["key"]
            try:
                if key in ["otp_reward", "refer_reward"]: bot_settings[key] = float(text)
                elif key in ["cooldown", "num_req", "num_share"]: bot_settings[key] = int(text)
                else: bot_settings[key] = text
                save_db()
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text("🕹 <b>DXA CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard())
            except:
                delete_message(chat_id, msg["message_id"])
                edit_message(chat_id, msg_id, render_body_text("🕹 <b>DXA CONTROL PANEL</b>\n\n❌ Invalid value!"), reply_markup=dxa_control_keyboard())
            del user_states[chat_id]
            del temp_data[chat_id]
            return


    # --- Regular Commands ---
    if text.startswith("/start"):
        get_user(chat_id)
        
        # --- PROCESS PENDING REFERRAL ---
        if db:
            doc = db.collection('users').document(str(chat_id)).get()
            if doc.exists:
                u_data = doc.to_dict()
                if u_data.get("referred_by") and not u_data.get("ref_paid") and str(u_data.get("referred_by")) in {str(x) for x in bot_settings.get("refer_managers", {})}:
                    inviter = u_data["referred_by"]
                    db.collection('users').document(str(chat_id)).update({"ref_paid": True})
                    db.collection('users').document(str(inviter)).update({"total_refers": Increment(1)})
                    if inviter in user_cache:
                        user_cache[inviter]["total_refers"] = user_cache[inviter].get("total_refers", 0) + 1
                    send_message(inviter, render_body_text(
                        f"{PEM['gift']} <b>New referral joined!</b>\nUser ID: <code>{chat_id}</code>\n"
                        "Commission will be credited after an approved deposit."
                    ))
                    
        c_msg = bot_settings["custom_messages"].get("start", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['hi']} Welcome!"))
        kb = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        
        if kb:
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})
            send_message(chat_id, render_body_text(f"{PEM['gear']} Navigation Menu:"), reply_markup=main_menu(chat_id))
        else:
            send_message(chat_id, txt, reply_markup=main_menu(chat_id))
            
    elif text in ("Admin Panel", "Admin panel"):
        if not is_admin(chat_id):
            send_message(chat_id, render_body_text(f"{PEM['no']} You are not authorized to open the Admin Panel."), reply_markup=main_menu(chat_id))
            return
        send_message(chat_id, get_admin_text(), reply_markup=admin_panel_keyboard())

    elif text == "Buy Product":
        _gshop_home_menu(chat_id, None, "<b>BUY PRODUCT</b>\nকোন ধরনের প্রোডাক্ট দেখতে চান?")

    elif text in ("Deposit", "DEPOSIT"):
        show_deposit(chat_id, chat_id)

    elif text == "Refer & Earn":
        managers = bot_settings.get("refer_managers", {})
        pct = managers.get(str(chat_id))
        if pct is None:
            send_message(chat_id, render_body_text(f"{PEM['no']} Refer & Earn is available only to promoted Refer Managers."), reply_markup=main_menu(chat_id))
        else:
            link = f"https://t.me/{BOT_USERNAME}?start={chat_id}" if BOT_USERNAME else f"/start {chat_id}"
            u = get_user(chat_id)
            send_message(chat_id, render_body_text(
                f"{PEM['gift']} <b>REFER & EARN</b>\n━━━━━━━━━━━━━━━━━━\n"
                f"{PEM['link']} Your referral link:\n<code>{html.escape(link)}</code>\n"
                f"{PEM['user']} Total Refers: <b>{int(u.get('total_refers', 0) or 0)}</b>\n"
                f"{PEM['money']} Referral Income: <b>{format_money(u.get('ref_income', 0))}</b>\n"
                f"{PEM['graph']} Deposit Commission: <b>{float(pct):g}%</b>\n"
                "You earn commission whenever a referred user's deposit is approved."
            ), reply_markup=main_menu(chat_id))

    elif text == "Bulk Buy":
        _gshop_bulk_home(chat_id, None)

    elif text == "Get API":
        user_data = get_user(chat_id)
        api_key = str(user_data.get("api_key", "") or "")
        if not api_key or not user_data.get("api_enabled", True):
            api_key = "nb_" + secrets.token_urlsafe(32)
            db.collection("users").document(str(chat_id)).set({"api_key": api_key, "api_enabled": True}, merge=True)
            user_data["api_key"] = api_key
            user_data["api_enabled"] = True
            user_cache[chat_id] = user_data
        api_text = (
            f"{PEM['world']} <b>YOUR NUMBER STOCK API</b>\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"{PEM['user']} <b>User ID:</b> <code>{chat_id}</code>\n"
            f"{PEM['lock']} <b>API Key:</b> <code>{html.escape(api_key)}</code>\n\n"
            f"{PEM['rocket']} আপনিও যদি চান নিজের একটা টেলিগ্রাম বট হোক সেখানে আপনি আমাদের থেকে নম্বর নিয়ে Resell করতে পারবেন। তাহলে আজই আমাদের থেকে সাব বট হোস্ট করে নিতে পারেন।\n\n"
            f"{PEM['star']} <b>সুবিধা সমূহ:</b>\n"
            f"1️⃣ আপনার টাকা খরচ করে নম্বর স্টক করতে হবে না। API থেকে সরাসরি আপনার বট এ নম্বর চলে যাবে।\n\n"
            f"2️⃣ আপনি আপনার পছন্দ মতো নম্বর price সেট করতে পারবেন। এতে আপনার কমিশন আপনি নিজেই ম্যানেজ করতে পারতেসেন।\n\n"
            f"3️⃣ Non-OTP Automatic Refund ব্যবস্থা।\n"
            f"{PEM['ok']} সম্পূর্ণ Admin Panel আপনার নিজের কন্ট্রোলে।\n\n"
            f"{PEM['msg']} <b>Resell নিতে এডমিন এর সাথে যোগাযোগ করুন।</b>\n\n"
            f"{PEM['warn']} <i>আপনার API Key গোপন রাখুন। এই Key ব্যবহার করে আপনার Main Bot wallet থেকে নম্বর কেনার টাকা কাটা হবে।</i>"
        )
        contact_url = str(bot_settings.get("support_link", "") or "").strip()
        if not contact_url or "your_support" in contact_url:
            contact_url = f"tg://user?id={OWNER_ID}"
        api_kb = {"inline_keyboard": [
            [{"text": "Revoke API Key", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "api_revoke", "style": "danger"}],
            [{"text": "Contact Admin", "icon_custom_emoji_id": "5337302974806922068", "url": contact_url, "style": "primary"}],
            [{"text": "Download API Documents", "icon_custom_emoji_id": "5352721946054268944", "callback_data": "api_download_docs", "style": "success"}],
            [{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]
        ]}
        send_message(chat_id, render_body_text(api_text), reply_markup=api_kb)

    elif text in ("My profile", "My Profile"):
        # Keep profile identity current from Telegram's message metadata.
        frm = msg.get("from", {})
        profile_name = " ".join([x for x in [frm.get("first_name", ""), frm.get("last_name", "")] if x]).strip() or "User"
        username = frm.get("username", "")
        u_data = get_user(chat_id)
        updates = {}
        if u_data.get("profile_name") != profile_name:
            updates["profile_name"] = profile_name
        if u_data.get("username", "") != username:
            updates["username"] = username
        if updates and db:
            try:
                db.collection("users").document(str(chat_id)).set(updates, merge=True)
                u_data.update(updates)
                user_cache[chat_id] = u_data
            except:
                pass
        send_message(chat_id, get_user_profile_text(chat_id), reply_markup=user_profile_keyboard())



    elif text in ["Get Number", "GET NUMBER", "Buy Number", "BUY NUMBER"]:
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        all_services = local_srvs
        
        if not all_services:
            send_message(chat_id, render_body_text(f"{PEM['no']} No numbers or services available!"))
        else:
            c_msg = bot_settings["custom_messages"].get("get_number", {})
            txt = render_body_text(c_msg.get("text", f"{PEM['pin']} Select Service"))
            
            kb = []
            service_buttons = []
            for s in sorted(all_services, key=lambda x: str(x).lower()):
                emoji_id = _service_emoji_id(s)
                service_buttons.append({"text": f"{s}", "icon_custom_emoji_id": emoji_id, "callback_data": f"g_s_{s}", "style": "primary"})
            for i in range(0, len(service_buttons), 2):
                kb.append(service_buttons[i:i + 2])
            
            custom_buttons = []
            for b in c_msg.get("buttons", []): 
                b_copy = b.copy()
                if "style" not in b_copy: b_copy["style"] = "primary"
                custom_buttons.append(b_copy)
            for i in range(0, len(custom_buttons), 2):
                kb.append(custom_buttons[i:i + 2])
            kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
            
            send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text == "Search Number":
        user_states[chat_id] = "wait_for_search"
        c_msg = bot_settings["custom_messages"].get("search_number", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['num']} Search Number"))
        kb = [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_state", "style": "danger"}]]
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        send_message(chat_id, txt, reply_markup={"inline_keyboard": kb})

    elif text in ["Support", "SUPPORT"]:
        txt = render_body_text(
            f"{PEM['msg']} <b>SUPPORT CENTER</b>\n"
            f"━━━━━━━━━━━━━━━━━━\n"
            f"Need help? Send your message to our support team.\n\n"
            f"<i>Write your issue and our admin will reply here.</i>"
        )
        send_message(chat_id, txt, reply_markup=support_user_keyboard())

def render_new_number_message(country_emoji_html, country="", service=""):
    """Render the user-facing NEW NUMBER message from Admin > Menu Design."""
    c_msg = bot_settings.get("custom_messages", {}).get("new_number", {})
    raw_txt = c_msg.get("text", "{flag} NEW NUMBER")
    raw_txt = str(raw_txt).replace("{flag}", str(country_emoji_html))
    raw_txt = raw_txt.replace("{country}", str(country)).replace("{service}", str(service))
    txt = render_body_text(raw_txt)
    # Optional custom buttons for the NEW NUMBER message.
    kb = []
    btns = []
    for b in c_msg.get("buttons", []):
        b_copy = _premium_user_inline_button(b)
        btns.append(b_copy)
    for i in range(0, len(btns), 2):
        kb.append(btns[i:i + 2])
    return txt, kb

def expire_previous_number(chat_id):
    """Detach the previous number's screen without canceling its backend session.

    Each purchased number is an independent activation, like the SMSBower order
    flow in V8_3: requesting another number must not cancel/refund the previous
    activation. Its OTP polling and original no-OTP expiry timer continue in
    paid_otp_poller(); only the message card is detached from the user's current
    screen. A refund is issued only when that activation reaches its configured
    expiry (or the user explicitly cancels it).
    """
    with purchase_lock:
        _cur = paid_user_current.get(chat_id)
        if _cur:
            previous_rec = paid_sessions.get(_cur)
            if previous_rec and previous_rec.get("user") == chat_id:
                # Do not call finalize_paid_session here: that would immediately
                # refund the old number and mark it rejected before its timer.
                previous_rec["msg_id"] = None
            if paid_user_current.get(chat_id) == _cur:
                paid_user_current.pop(chat_id, None)
            save_db()
    if chat_id in user_active_sessions:
        prev_data = user_active_sessions[chat_id]
        prev_msg_id = prev_data["msg_id"]
        nums = prev_data["nums"]
        
        # API সিস্টেম থেকে রিমুভ করা যাতে ইনবক্সে আর মেসেজ না যায়
        
        # আগের মেসেজ ইডিট করে Expired বাটন বসানো
        kb = [[{"text": "Number Expired", "icon_custom_emoji_id": "5336997731481193790", "callback_data": "ignore", "style": "danger"}]]
        try:
            edit_message(chat_id, prev_msg_id, "NEW NUMBER\n", reply_markup={"inline_keyboard": kb})
        except:
            pass
        del user_active_sessions[chat_id]

# ==========================================
# Callback Query Handler
# ==========================================
def handle_callback(call):
    global total_assigned_stats
    chat_id = call["message"]["chat"]["id"]
    chat_type = call["message"]["chat"].get("type", "private")
    data = call.get("data", "")
    msg_id = call["message"]["message_id"]
    callback_id = str(call.get("id", ""))

    # Ignore duplicate deliveries and rapid repeated taps on the same inline button.
    # The old eager async acknowledgement raced with branch-specific answers and
    # could answer one callback twice. Each branch now owns its single response.
    now = time.time()
    action_key = (str(chat_id), str(msg_id), str(data))
    with callback_guard_lock:
        if callback_id and callback_id in callback_seen_ids:
            return
        if callback_id:
            callback_seen_ids.add(callback_id)
        previous_action = callback_action_times.get(action_key, 0)
        if now - previous_action < 1.5:
            if len(callback_seen_ids) > 5000:
                callback_seen_ids.clear()
            answer_callback(call.get("id", ""), "Please wait, this action is already processing.")
            return
        callback_action_times[action_key] = now
        # Keep the in-memory guard bounded during long-running bot sessions.
        if len(callback_action_times) > 5000:
            cutoff = now - 30
            for old_key, old_time in list(callback_action_times.items()):
                if old_time < cutoff:
                    callback_action_times.pop(old_key, None)
        if len(callback_seen_ids) > 5000:
            callback_seen_ids.clear()
            if callback_id:
                callback_seen_ids.add(callback_id)

    if chat_type != "private" and not (data.startswith("wapp_") or data.startswith("wrej_")):
        return

    if chat_type == "private":
        if is_user_banned(chat_id):
            answer_callback(call["id"], "🚫 You are banned from using this bot!", show_alert=True)
            return
        if bot_settings.get("maintenance_mode", False) and not is_admin(chat_id):
            answer_callback(call["id"], str(bot_settings.get("maintenance_description") or "Bot is under maintenance."), show_alert=True)
            return

        if not check_force_join(chat_id) and data != "check_fj":
            send_force_join_msg(chat_id)
            return

    if data == "check_fj":
        if check_force_join(chat_id):
            delete_message(chat_id, msg_id)
            send_message(chat_id, render_body_text(f"{PEM['ok']} Thanks for joining! You can now use the bot."), reply_markup=main_menu(chat_id))
            
            # --- PROCESS PENDING REFERRAL ---
            if db:
                doc = db.collection('users').document(str(chat_id)).get()
                if doc.exists:
                    u_data = doc.to_dict()
                    if u_data.get("referred_by") and not u_data.get("ref_paid") and str(u_data.get("referred_by")) in {str(x) for x in bot_settings.get("refer_managers", {})}:
                        inviter = u_data["referred_by"]
                        db.collection('users').document(str(chat_id)).update({"ref_paid": True})
                        db.collection("users").document(str(inviter)).update({"total_refers": Increment(1)})
                        if inviter in user_cache:
                            user_cache[inviter]["total_refers"] = user_cache[inviter].get("total_refers", 0) + 1
                        send_message(inviter, render_body_text(
                            f"{PEM['gift']} <b>New referral joined!</b>\nUser ID: <code>{chat_id}</code>\n"
                            "Commission will be credited after an approved deposit."
                        ))
        else:
            answer_callback(call["id"], "❌ You haven't joined all channels yet!", show_alert=True)
        return

    # Admin-only global currency and maintenance controls.
    if data == "maintenance_toggle":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only", show_alert=True)
            return
        if bot_settings.get("maintenance_mode", False):
            bot_settings["maintenance_mode"] = False
            save_db()
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} <b>Maintenance mode disabled.</b> Users can use the bot again."), reply_markup=system_settings_keyboard())
        else:
            user_states[chat_id] = "maintenance_wait_description"
            edit_message(chat_id, msg_id, render_body_text("🛠️ <b>Enable Maintenance Mode</b>\n\nSend the message/description users should receive when they start the bot. Maintenance will turn ON after you send it."), reply_markup=get_cancel_kb())
        answer_callback(call["id"])
        return

    if data == "currency_settings":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only", show_alert=True)
            return
        edit_message(chat_id, msg_id, render_body_text(
            f"💱 <b>CURRENCY SETTINGS</b>\n\nCurrent mode: <b>{get_currency_mode()}</b>\n"
            f"Exchange rate: <b>1 USD = BDT {currency_rate():,.4f}</b>\n\n"
            "Wallet balances and stock prices remain stored in BDT internally. User-facing amount displays and new number prices use the selected currency."),
            reply_markup={"inline_keyboard": [
                [{"text": "Use BDT", "icon_custom_emoji_id": "5352985330628730418", "callback_data": "currency_set_BDT", "style": "success"},
                 {"text": "Use USD", "icon_custom_emoji_id": "5352985330628730418", "callback_data": "currency_set_USD", "style": "primary"}],
                [{"text": "Set USD/BDT Rate", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "currency_rate_set", "style": "primary"}],
                [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]
            ]})
        answer_callback(call["id"])
        return

    if data in ("currency_set_BDT", "currency_set_USD"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only", show_alert=True)
            return
        bot_settings["currency_mode"] = data.rsplit("_", 1)[1]
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} Currency mode changed to <b>{get_currency_mode()}</b>. Exchange rate: 1 USD = BDT {currency_rate():,.4f}."), reply_markup=system_settings_keyboard())
        answer_callback(call["id"])
        return

    if data == "currency_rate_set":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only", show_alert=True)
            return
        user_states[chat_id] = "currency_wait_rate"
        edit_message(chat_id, msg_id, render_body_text("Send the exchange rate: how many BDT equal 1 USD? Example: <code>125</code>."), reply_markup=get_cancel_kb())
        answer_callback(call["id"])
        return

    # ================= COMPLETE DEPOSIT SYSTEM =================
    if data == "deposit_open":
        answer_callback(call["id"])
        return show_deposit(chat_id, chat_id)
    if data.startswith("dep:"):
        parts = data.split(":")
        action = parts[1] if len(parts) > 1 else ""
        if action in ("admin", "gateways", "gateway", "gateway_add", "gateway_add_confirm",
                      "gateway_add_cancel", "gateway_edit_menu", "gateway_toggle",
                      "gateway_delete", "gateway_remove_confirm", "gateway_remove_yes", "gateway_edit", "pending", "approve", "reject", "set_rate", "set_commission",
                      "select", "choose_gateway", "history", "cancel", "zini_create", "zverify", "sp_create", "sp_verify", "set_help_video", "help_video",
                      "api_conn", "api_key_set", "api_url_set", "api_key_off", "api_url_off"):
            if action in ("admin", "gateways", "gateway", "gateway_add", "gateway_add_confirm",
                          "gateway_add_cancel", "gateway_edit_menu", "gateway_toggle",
                          "gateway_delete", "gateway_remove_confirm", "gateway_remove_yes", "gateway_edit", "pending", "approve", "reject", "set_rate", "set_commission", "set_help_video",
                          "api_conn", "api_key_set", "api_url_set", "api_key_off", "api_url_off"):
                if not is_admin(chat_id):
                    answer_callback(call["id"], "Only admins can manage deposits.", show_alert=True)
                    return
            if action == "admin":
                return _deposit_admin_menu(chat_id, msg_id)
            if action == "api_conn":
                user_states.pop(chat_id, None)
                return _deposit_api_conn_menu(chat_id, msg_id)
            if action == "api_key_set":
                user_states[chat_id] = "dep_admin_api_key"
                return edit_message(chat_id, msg_id, render_body_text(
                    "🔑 SecurePay <b>API Key</b> পাঠান।\n\nSecurePay Dashboard → Websites / Brands → API Key।\n"
                    "নিরাপত্তার জন্য key পাঠানোর পর message-টি bot delete করে দেবে।"), reply_markup=get_cancel_kb())
            if action == "api_url_set":
                user_states[chat_id] = "dep_admin_public_url"
                return edit_message(chat_id, msg_id, render_body_text(
                    "🌐 <b>Public Base URL</b> পাঠান।\n\nExample: <code>https://your-app.up.railway.app</code>"),
                    reply_markup=get_cancel_kb())
            if action in ("api_key_off", "api_url_off"):
                bot_settings["securepay_api_key" if action == "api_key_off" else "securepay_public_base_url"] = ""
                _deposit_save()
                answer_callback(call["id"], "Removed.")
                return _deposit_api_conn_menu(chat_id, msg_id)
            if action == "gateways":
                return edit_message(chat_id, msg_id, render_body_text(
                    f"{PEM['money']} <b>PAYMENT GATEWAYS</b>\nSelect a gateway to manage:"
                ), reply_markup=_deposit_gateway_list_keyboard())
            if action == "select" and len(parts) == 3:
                return _deposit_start_gateway(chat_id, chat_id, parts[2], msg_id)
            if action == "choose_gateway":
                return edit_message(chat_id, msg_id, render_body_text(
                    f"{PEM['money']} <b>SELECT PAYMENT GATEWAY</b>\n"
                    f"Deposit Amount: <b>{format_money(temp_data.get(chat_id, {}).get('requested_amount', 0))}</b>\n"
                    "একটি active gateway নির্বাচন করুন।"
                ), reply_markup=_deposit_gateway_choice_keyboard())
            if action == "history":
                return _deposit_history(chat_id, chat_id)
            if action in ("zini_create", "sp_create"):
                amount = temp_data.get(chat_id, {}).get("requested_amount", 0)
                pay_amount = temp_data.get(chat_id, {}).get("payable_amount")
                return _securepay_create_invoice(chat_id, amount, pay_amount)
            if action in ("zverify", "sp_verify") and len(parts) == 3:
                return _securepay_verify_deposit(chat_id, parts[2])
            if action == "cancel":
                user_states.pop(chat_id, None)
                temp_data.pop(chat_id, None)
                return delete_message(chat_id, msg_id)
            if action == "gateway" and len(parts) == 3:
                return _deposit_gateway_detail(chat_id, msg_id, parts[2])
            if action == "gateway_add":
                user_states[chat_id] = "dep_admin_gateway_name"
                temp_data[chat_id] = {}
                return edit_message(chat_id, msg_id, "Send the new Payment Gateway name:", reply_markup=get_cancel_kb())
            if action == "gateway_add_cancel":
                user_states.pop(chat_id, None)
                temp_data.pop(chat_id, None)
                return _deposit_admin_menu(chat_id, msg_id)
            if action == "gateway_add_confirm":
                data_new = temp_data.get(chat_id, {}).get("new_deposit_gateway", {})
                if not data_new:
                    return _deposit_admin_menu(chat_id, msg_id)
                _deposit_defaults()
                new_id = max([int(g.get("id", 0)) for g in bot_settings["deposit_gateways"]
                              if isinstance(g, dict)] + [0]) + 1
                data_new.update({"id": new_id, "enabled": True, "created_at": datetime.now().isoformat(timespec="seconds")})
                bot_settings["deposit_gateways"].append(data_new)
                _deposit_save()
                user_states.pop(chat_id, None)
                temp_data.pop(chat_id, None)
                return edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} Gateway added successfully."),
                                    reply_markup=_deposit_gateway_list_keyboard())
            if action == "gateway_edit_menu" and len(parts) == 3:
                gid = int(parts[2])
                g = _deposit_gateway(gid)
                if not g:
                    return edit_message(chat_id, msg_id, "Gateway not found.", reply_markup=_deposit_gateway_list_keyboard())
                kb = {"inline_keyboard": [
                    [{"text": "Gateway Name", "callback_data": f"dep:gateway_edit:{gid}:name", "style": "primary"}],
                    [{"text": "Account Number", "callback_data": f"dep:gateway_edit:{gid}:account_number", "style": "primary"}],
                    [{"text": "Description", "callback_data": f"dep:gateway_edit:{gid}:description", "style": "primary"}],
                    [{"text": "Minimum Limit", "callback_data": f"dep:gateway_edit:{gid}:min_limit", "style": "primary"},
                     {"text": "Maximum Limit", "callback_data": f"dep:gateway_edit:{gid}:max_limit", "style": "primary"}],
                    [{"text": "Back", "callback_data": f"dep:gateway:{gid}", "style": "danger"}]
                ]}
                return edit_message(chat_id, msg_id, "Select the gateway field to edit:", reply_markup=kb)
            if action == "gateway_edit" and len(parts) == 4:
                gid, field = int(parts[2]), parts[3]
                if not _deposit_gateway(gid) or field not in ("name", "account_number", "description", "min_limit", "max_limit"):
                    return answer_callback(call["id"], "Invalid gateway field.", show_alert=True)
                user_states[chat_id] = "dep_admin_gateway_edit"
                temp_data[chat_id] = {"edit_gateway_id": gid, "edit_gateway_field": field}
                return edit_message(chat_id, msg_id, f"Send the new {field.replace('_', ' ')}:",
                                    reply_markup=get_cancel_kb())
            if action == "gateway_toggle" and len(parts) == 3:
                g = _deposit_gateway(parts[2])
                if not g:
                    return answer_callback(call["id"], "Gateway not found.", show_alert=True)
                g["enabled"] = not bool(g.get("enabled", True))
                _deposit_save()
                return _deposit_gateway_detail(chat_id, msg_id, parts[2])
            if action == "gateway_remove_confirm" and len(parts) == 3:
                gid = int(parts[2])
                gateway = _deposit_gateway(gid)
                if not gateway:
                    return _deposit_gateway_list_keyboard()
                return edit_message(chat_id, msg_id, render_body_text(
                    f"{PEM['warn']} <b>REMOVE PAYMENT GATEWAY?</b>\n\n"
                    f"Gateway: <b>{html.escape(str(gateway.get('name', 'Gateway')))}</b>\n"
                    "এটি Remove করলে User আর এই Gateway দিয়ে Deposit করতে পারবে না।"
                ), reply_markup={"inline_keyboard": [
                    [{"text": "Yes, Remove", "callback_data": f"dep:gateway_remove_yes:{gid}", "style": "danger"}],
                    [{"text": "Cancel", "callback_data": f"dep:gateway:{gid}", "style": "primary"}]
                ]})
            if action in ("gateway_remove_yes", "gateway_delete") and len(parts) == 3:
                gid = int(parts[2])
                bot_settings["deposit_gateways"] = [g for g in bot_settings["deposit_gateways"]
                                                    if int(g.get("id", -1)) != gid]
                _deposit_save()
                return edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} Gateway removed successfully."),
                                    reply_markup=_deposit_gateway_list_keyboard())
            if action == "pending":
                page = int(parts[2]) if len(parts) > 2 else 0
                return _deposit_pending_page(chat_id, msg_id, page)
            if action in ("approve", "reject") and len(parts) == 3:
                return _deposit_review(chat_id, msg_id, parts[2], action == "approve")
            if action == "set_rate":
                user_states[chat_id] = "dep_admin_rate"
                return edit_message(chat_id, msg_id, "Send the USD to BDT exchange rate (e.g. 125):",
                                    reply_markup=get_cancel_kb())
            if action == "set_commission":
                user_states[chat_id] = "dep_admin_commission"
                return edit_message(chat_id, msg_id, "Send deposit referral commission percentage (0–100):",
                                    reply_markup=get_cancel_kb())
            if action == "set_help_video":
                user_states[chat_id] = "dep_admin_help_video"
                current = str(bot_settings.get("deposit_help_video_url", "")).strip()
                prompt = "Deposit help video-এর URL পাঠান (YouTube, Telegram বা অন্য https link)। Link সরাতে OFF লিখুন."
                if current:
                    prompt += "\n\nবর্তমান link: " + html.escape(current)
                return edit_message(chat_id, msg_id, render_body_text(prompt), reply_markup=get_cancel_kb())
            if action == "help_video":
                current = str(bot_settings.get("deposit_help_video_url", "")).strip()
                if current.startswith(("https://", "http://")):
                    return send_message(chat_id, render_body_text("🎬 <b>কিভাবে টাকা add করবেন</b>\nনিচের link-এ ভিডিওটি দেখুন:"),
                                        reply_markup={"inline_keyboard": [[{"text": "ভিডিও দেখুন", "url": current, "style": "success"}]]})
                return send_message(chat_id, "Deposit করার নিয়মের ভিডিও এখনো Admin সেট করেননি।")
        return

    if data == "activity_group":
        if not is_admin(chat_id):
            return answer_callback(call["id"], "Only admins can manage Activity Group.", show_alert=True)
        return _activity_group_menu(chat_id, msg_id)
    if data == "activity_group_set":
        if not is_admin(chat_id):
            return answer_callback(call["id"], "Only admins can manage Activity Group.", show_alert=True)
        user_states[chat_id] = "activity_group_wait_id"
        return edit_message(chat_id, msg_id, render_body_text(
            f"{PEM['msg']} <b>SEND ACTIVITY GROUP ID</b>\n\n"
            "Bot-কে ওই গ্রুপে Admin করুন এবং Group ID পাঠান।\n"
            "Example: <code>-1001234567890</code>"
        ), reply_markup=get_cancel_kb())
    if data == "activity_group_remove":
        if not is_admin(chat_id):
            return answer_callback(call["id"], "Only admins can manage Activity Group.", show_alert=True)
        bot_settings["activity_group_id"] = ""
        save_db()
        return _activity_group_menu(chat_id, msg_id)

    if data.startswith("my_orders_"):
        try:
            page = int(data[len("my_orders_"):])
        except ValueError:
            page = 0
        body, markup = my_orders_page(chat_id, page)
        _bulk_update_rich(chat_id, msg_id, body, markup)

    elif data == "close_msg":
        delete_message(chat_id, msg_id)
        
    elif data == "cancel_state":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        bulk_contexts.pop(chat_id, None)
        delete_message(chat_id, msg_id)

    # ================= PAID NUMBER REJECTION =================
    elif data.startswith("reject_num_"):
        num = data[len("reject_num_"):]
        rec = paid_sessions.get(num)
        if not rec or rec.get("user") != chat_id or rec.get("status") != "waiting":
            answer_callback(call["id"], "This number is no longer cancelable.", show_alert=True)
            return
        wait_seconds = max(0, int(bot_settings.get("cancel_cooldown_minutes", 5) or 5) * 60 - (time.time() - float(rec.get("time", 0) or 0)))
        if wait_seconds > 0:
            answer_callback(call["id"], f"Cancel is available in {wait_seconds // 60}m {wait_seconds % 60}s.", show_alert=True)
            return
        refund_minutes = max(1, int(bot_settings.get("paid_expiry_minutes", 720) or 720))
        display_num = str(rec.get("num", ""))
        if not display_num.startswith("+"):
            display_num = "+" + display_num
        with purchase_lock:
            # Do not refund immediately. Start the configured no-OTP refund
            # countdown from the cancellation request time.
            rec["status"] = "cancel_pending"
            rec["cancel_requested_at"] = time.time()
            rec["cancel_refund_minutes"] = refund_minutes
            rec["closed_at"] = rec["cancel_requested_at"]
            if paid_user_current.get(chat_id) == num:
                paid_user_current.pop(chat_id, None)
            save_db()
        if rec.get("msg_id"):
            cancel_text = (
                "❌ <b>Number canceled successfully.</b>\n\n"
                f"🎊 <b>Number:</b> <code>{html.escape(display_num)}</code>\n"
                f"✅ Amount will return to your balance within <b>{refund_minutes} minutes</b>."
            )
            cancel_kb = {"inline_keyboard": [[{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}]]}
            edit_message(chat_id, rec["msg_id"], render_body_text(cancel_text), reply_markup=cancel_kb)
        answer_callback(call["id"], "Number canceled. Refund is pending.", show_alert=True)

    elif data.startswith("bn_ref:"):
        _digits = _digits_only(data.split(":", 1)[1])
        _st = _send_bought_number_view(chat_id, _digits, msg_id)
        if _st == "ok":
            answer_callback(call["id"], "Refreshed")
        elif _st == "wait":
            answer_callback(call["id"], "একটু অপেক্ষা করুন...")
        elif _st == "expired":
            answer_callback(call["id"], "এই নাম্বারের মেয়াদ শেষ হয়ে গেছে।", show_alert=True)
        else:
            answer_callback(call["id"], "Number not found.", show_alert=True)

    elif data.startswith("paid_new:"):
        if time.time() - user_cooldowns.get(chat_id, 0) < bot_settings.get("cooldown", 10):
            left = int(bot_settings.get("cooldown", 10) - (time.time() - user_cooldowns.get(chat_id, 0)))
            answer_callback(call["id"], f"Please wait {max(1, left)}s.", show_alert=True)
            return
        user_cooldowns[chat_id] = time.time()
        parts = data[len("paid_new:"):].split(":", 1)
        if len(parts) != 2:
            answer_callback(call["id"], "Invalid service/country selection.", show_alert=True)
            return
        service, country = parts
        st, payload = try_buy_local(chat_id, service=service, country=country, kind="service", change_cb=data, country_cb=f"g_s_{service}")
        if st == "ok":
            answer_callback(call["id"])
            previous_msg_id = msg_id
            for old_num, old_rec in paid_sessions.items():
                if old_num != payload.get("num") and old_rec.get("user") == chat_id and old_rec.get("msg_id") == previous_msg_id:
                    old_rec["msg_id"] = None
            show_paid_number(chat_id, previous_msg_id, payload)
        elif st == "no_balance":
            answer_callback(call["id"], f"Insufficient balance! Price: {format_money(payload['price'])} | Balance: {format_money(payload['balance'])}.", show_alert=True)
            notify_no_balance(chat_id, payload)
        else:
            answer_callback(call["id"], "No more numbers available for this service and country.", show_alert=True)

    elif data == "paid_expiry_set":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_paid_expiry"
        edit_message(chat_id, msg_id, render_body_text("Send no-OTP refund time in minutes (1–43200). Default: 720 minutes / 12 hours."), reply_markup=get_cancel_kb())

    elif data == "cancel_cooldown_set":
        if not is_admin(chat_id):
            return
        user_states[chat_id] = "wait_for_cancel_cooldown"
        edit_message(chat_id, msg_id, render_body_text("Send cancel cooldown in minutes (1–1440). Default: 5 minutes. A number can be canceled after this waiting period."), reply_markup=get_cancel_kb())

    elif data == "cancel_dxa_edit":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>DXA CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard())
        
    elif data == "dummy_alert":
        answer_callback(call["id"], "This feature will be added later!", show_alert=True)
        
    elif data == "refresh_traffic":
        txt, markup = build_traffic_ui()
        edit_message(chat_id, msg_id, txt, reply_markup=markup)
        answer_callback(call["id"], "✅ Traffic Refreshed!", show_alert=False)

    elif data.startswith("exp_rng_"):
        srv_query = data.replace("exp_rng_", "")
        
        country_stats = {}
        current_time = time.time()
        for t in recent_traffic:
            if current_time - t.get("time", 0) <= 3600:
                if t.get("service", "").startswith(srv_query):
                    iso = t.get("iso", "XX")
                    flag = t.get("flag", "🌍")
                    if iso not in country_stats:
                        country_stats[iso] = {"count": 0, "flag": flag}
                    country_stats[iso]["count"] += 1
        
        if not country_stats:
            answer_callback(call["id"], "❌ No recent traffic found for this service!", show_alert=True)
            return
            
        kb = []
        for iso, c_data in sorted(country_stats.items(), key=lambda x: x[1]["count"], reverse=True):
            count = c_data["count"]
            c_name = iso
            emoji_id = "5780471598922337683"
            for code, fdata in bot_settings.get("premium_flags", {}).items():
                if fdata.get("iso") == iso:
                    c_name = fdata.get("name", iso)
                    if "id" in fdata: emoji_id = fdata["id"]
                    break
            
            btn_text = f"{c_name} ({iso}) - {count} OTP"
            kb.append([{"text": btn_text, "icon_custom_emoji_id": emoji_id, "callback_data": f"exp_c_{srv_query}_{iso}", "style": "primary"}])
            
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "refresh_traffic", "style": "danger"}])
        
        app_full_name, prem_app_html = get_service_info_html(srv_query)
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Explore Service: {prem_app_html} {app_full_name}</b>\n\nSelect a country to view available ranges:"), reply_markup={"inline_keyboard": kb})
        answer_callback(call["id"])


    # --- User Management Flows Integration ---
    elif data == "user_management":
        edit_message(chat_id, msg_id, get_user_management_text(), reply_markup=user_management_keyboard())

    elif data == "um_manage_balance":
        user_states[chat_id] = "wait_for_um_bal_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Manage Balance:"), reply_markup=get_cancel_kb())
        
    elif data == "um_ban_unban":
        user_states[chat_id] = "wait_for_um_ban_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to Ban or Unban:"), reply_markup=get_cancel_kb())

    elif data == "um_user_profile":
        user_states[chat_id] = "wait_for_um_prof_uid"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID to View Profile:"), reply_markup=get_cancel_kb())

    elif data == "um_all_users":
        if not is_admin(chat_id): return
        rows = []
        for uid_s in sorted(all_known_users, key=lambda x: int(x) if str(x).isdigit() else 0):
            try:
                uid = int(uid_s)
                u = get_user(uid)
                uname = str(u.get("username") or "Not set")
                username = ("@" + uname.lstrip("@")) if uname != "Not set" else "Not set"
                rows.append(
                    f"{PEM['user']} <b>{html.escape(username)}</b>  |  {PEM['num']} <code>{uid}</code>\n"
                    f"{PEM['money']} <b>{format_money(u.get('balance', 0))}</b>  |  "
                    f"{PEM['gift']} Ref: <b>{int(u.get('total_refers', 0) or 0)}</b>  |  "
                    f"{PEM['msg']} OTP: <b>{int(u.get('total_otps', 0) or 0)}</b>"
                )
            except Exception:
                continue
        if not rows:
            rows = [f"{PEM['warn']} No users found."]
        header = (
            f"{PEM['admin']} <b>ALL USERS</b>\n━━━━━━━━━━━━━━━━━━\n"
            f"{PEM['user']} Username  |  {PEM['num']} User ID\n"
            f"{PEM['money']} Balance  |  {PEM['gift']} Refer  |  {PEM['msg']} OTP\n"
            f"━━━━━━━━━━━━━━━━━━\n\n"
        )
        for start_idx in range(0, len(rows), 20):
            send_message(chat_id, render_body_text(header + "\n━━━━━━━━━━━━━━━━━━\n".join(rows[start_idx:start_idx+20])))
        answer_callback(call["id"])

    # --- Menu Design Integration ---
    elif data == "menu_design_list":
        edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Menu Design Editor</b>\n\nSelect a menu block to edit its Body Text and Inline Buttons. You can use Premium Emojis too!"), reply_markup=menu_design_list_keyboard())

    elif data == "md_reset_defaults":
        bot_settings["custom_messages"] = DEFAULT_CUSTOM_MESSAGES.copy()
        save_db()
        answer_callback(call["id"], "✅ Resetted to Premium Defaults!", show_alert=True)

    elif data == "reply_keyboard_emoji_settings":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Not authorized", show_alert=True)
            return
        edit_message(chat_id, msg_id, render_body_text("🎨 <b>Reply Keyboard Emoji</b>\n\nSelect a button to change its Premium Custom Emoji.\nSend the Premium Emoji itself, or send its Custom Emoji ID."), reply_markup=reply_keyboard_emoji_settings_keyboard())
        answer_callback(call["id"])

    elif data == "kbc_menu" or data.startswith("kbc_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "Not authorized", show_alert=True)
            return
        _kbc_head = ("🎨 <b>Keyboard Color</b>\n\nএকটি বাটনে চাপ দিয়ে তার রঙ সেট করুন।\n"
                     "নতুন রঙ ইউজার পরের বার /start দিলে (বা মেনু নতুন করে এলে) দেখবে।")
        if data == "kbc_menu":
            edit_message(chat_id, msg_id, render_body_text(_kbc_head), reply_markup=keyboard_color_menu_keyboard())
            answer_callback(call["id"])
        elif data.startswith("kbc_sel:"):
            try:
                _i = int(data.split(":", 1)[1]); _t = KB_COLOR_BUTTONS[_i]
            except Exception:
                answer_callback(call["id"], "Invalid", show_alert=True); return
            edit_message(chat_id, msg_id, render_body_text(
                f"🎨 <b>{html.escape(_t)}</b>\nCurrent: {KB_COLOR_LABEL[_kb_color(_t)]}\n\nনতুন রঙ নির্বাচন করুন:"),
                reply_markup=keyboard_color_pick_keyboard(_i))
            answer_callback(call["id"])
        elif data.startswith("kbc_set:"):
            try:
                _, _i, _c = data.split(":"); _t = KB_COLOR_BUTTONS[int(_i)]
            except Exception:
                answer_callback(call["id"], "Invalid", show_alert=True); return
            _colors = bot_settings.setdefault("reply_keyboard_colors", {})
            if _c == "default":
                _colors.pop(_t, None)
            elif _c in KB_COLOR_STYLE:
                _colors[_t] = _c
            save_db()
            edit_message(chat_id, msg_id, render_body_text(_kbc_head), reply_markup=keyboard_color_menu_keyboard())
            answer_callback(call["id"], f"{_t}: {KB_COLOR_LABEL[_kb_color(_t)]}")
        elif data == "kbc_reset":
            bot_settings.pop("reply_keyboard_colors", None)
            save_db()
            edit_message(chat_id, msg_id, render_body_text(_kbc_head), reply_markup=keyboard_color_menu_keyboard())
            answer_callback(call["id"], "Colors reset")
        else:
            answer_callback(call["id"])

    elif data.startswith("rkemoji_set:"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "Not authorized", show_alert=True)
            return
        button_name = data.split(":", 1)[1]
        user_states[chat_id] = "wait_for_reply_keyboard_emoji"
        temp_data[chat_id] = {"msg_id": msg_id, "reply_button": button_name}
        edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Set Emoji: {html.escape(button_name)}</b>\n\nSend the Premium Custom Emoji now, or send its Custom Emoji ID."), reply_markup=get_cancel_kb())
        answer_callback(call["id"])

    elif data == "md_edit_traffic":
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        try:
            current_window = max(1, int(bot_settings.get("traffic_window_minutes", 30)))
        except Exception:
            current_window = 30
        mode = str(bot_settings.get("console_traffic_mode", "on")).lower()
        if mode not in ("off", "on", "all"):
            mode = "on" if bot_settings.get("console_traffic", True) else "off"
        mode_style = {"on": "success", "off": "primary", "all": "danger"}.get(mode, "success")
        traffic_kb = {"inline_keyboard": [
            [{"text": "Consol Traffic", "icon_custom_emoji_id": "5203993413346680064", "callback_data": "console_traffic_cycle", "style": mode_style}],
            [{"text": "Set Traffic Time", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "traffic_time_custom", "style": "primary"}],
            [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Edit TRAFFIC</b>\n\nCurrent traffic window: <b>{current_window} minutes</b>\n\nConsol Traffic mode is selected by the button color."), reply_markup=traffic_kb)
        answer_callback(call["id"])

    elif data == "traffic_time_custom":
        user_states[chat_id] = "wait_for_traffic_time"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📊 <b>Set Custom Traffic Time</b>\n\nSend the number of minutes. Example: <code>15</code> or <code>45</code>\n\nMinimum: 1 minute."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "md_edit_traffic", "style": "danger"}]]})
        answer_callback(call["id"])

    elif data.startswith("md_edit_"):
        answer_callback(call["id"])
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_edit_", "")
        cm_text = render_body_text(bot_settings["custom_messages"].get(key, {}).get("text", "..."))
        try:
            edit_message(chat_id, msg_id, render_body_text(f"🎨 <b>Editing: {key.upper()}</b>\n\nPreview of current Text:\n{cm_text}"), reply_markup=menu_edit_options_keyboard(key))
        except: pass

    elif data.startswith("md_text_"):
        key = data.replace("md_text_", "")
        user_states[chat_id] = "wait_for_menu_text"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"📝 <b>Edit Body: {key.upper()}</b>\n\nSend the new text. You can use Premium Emojis directly here.\n(Use standard HTML like <b>bold</b>, <i>italic</i> for formatting)"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_edit_{key}", "style": "danger"}]]})

    elif data.startswith("md_btns_"):
        answer_callback(call["id"]) 
        if chat_id in user_states: del user_states[chat_id] 
        if chat_id in temp_data: del temp_data[chat_id]
        key = data.replace("md_btns_", "")
        try:
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))
        except: pass

    elif data.startswith("md_addbtn_"):
        key = data.replace("md_addbtn_", "")
        user_states[chat_id] = "wait_for_menu_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "menu_key": key}
        edit_message(chat_id, msg_id, render_body_text(f"➕ <b>Add Button: {key.upper()}</b>\n\nSend custom button in this format:\n<code>Button Text - https://link.com</code>\n\n<i>(Only normal Emojis supported here!)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"md_btns_{key}", "style": "danger"}]]})

    elif data.startswith("md_delbtn_"):
        parts = data.split("_")
        key = parts[2]
        b_idx = int(parts[3])
        if b_idx < len(bot_settings["custom_messages"][key]["buttons"]):
            del bot_settings["custom_messages"][key]["buttons"][b_idx]
            save_db()
            answer_callback(call["id"], "✅ Button Deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"⚙️ <b>Edit Inline Buttons: {key.upper()}</b>"), reply_markup=menu_buttons_list_keyboard(key))



    elif data == "test_otp_cancel":
        user_states.pop(chat_id, None)
        temp_data.pop(chat_id, None)
        edit_message(chat_id, msg_id, render_body_text("❌ Test OTP cancelled."), reply_markup=system_settings_keyboard())
        answer_callback(call["id"])

    elif data == "test_otp_confirm":
        ctx = temp_data.get(chat_id) or {}
        number, service, otp, sms_text = ctx.get("number"), ctx.get("service"), ctx.get("otp"), ctx.get("message")
        iso = ctx.get("iso") or resolve_number_iso(number or "")
        if not number or not service or not otp or not sms_text or iso == "XX":
            answer_callback(call["id"], "Test data expired. Please start again.", show_alert=True)
            user_states.pop(chat_id, None)
            temp_data.pop(chat_id, None)
            return
        inbox_card = build_reference_otp_card(service, number, iso, otp, group=False, sms_text=sms_text)
        inbox_kb = {"inline_keyboard": [[{"text": str(otp), "icon_custom_emoji_id": "5353022963132174959", "copy_text": {"text": str(otp)}, "style": "success"}]]}
        inbox_result = send_message(chat_id, inbox_card, reply_markup=inbox_kb)
        group_card = build_reference_otp_card(service, mask_number(number), iso, otp, group=True, sms_text=sms_text)
        sent_groups = 0
        for fw in bot_settings.get("fw_groups", []):
            group_kb = [[{"text": str(otp), "icon_custom_emoji_id": "5296369303661067030", "copy_text": {"text": str(otp)}, "style": "success"}]]
            row = []
            styles = ["danger", "success", "primary"]
            for i, btn in enumerate(fw.get("buttons", [])):
                b = {"text": btn["text"], "url": btn["url"], "style": styles[i % 3]}
                if btn.get("icon_custom_emoji_id"):
                    b["icon_custom_emoji_id"] = btn["icon_custom_emoji_id"]
                row.append(b)
                if len(row) == 2:
                    group_kb.append(row)
                    row = []
            if row:
                group_kb.append(row)
            result = send_message(fw["chat_id"], group_card, reply_markup={"inline_keyboard": group_kb})
            if result and result.get("ok"):
                sent_groups += 1
        user_states.pop(chat_id, None)
        temp_data.pop(chat_id, None)
        edit_message(chat_id, msg_id, render_body_text(
            f"{PEM['ok']} <b>Test completed.</b>\nInbox delivery: <b>{'OK' if inbox_result and inbox_result.get('ok') else 'FAILED'}</b>\n"
            f"Group delivery: <b>{sent_groups}/{len(bot_settings.get('fw_groups', []))}</b>"), reply_markup=system_settings_keyboard())
        answer_callback(call["id"])

    elif data == "test_message_flow":
        user_states[chat_id] = "wait_for_test_service"
        temp_data[chat_id] = {}
        edit_message(chat_id, msg_id, render_body_text("🧪 <b>Test Mode</b>\n\n📝 Send the Service Name (e.g., IG):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "danger"}]]})

    elif data == "manage_emojis":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['star']} <b>Premium Emoji Management</b>\n\nUpload your TXT files or manually add them below:"), reply_markup=emoji_settings_keyboard())

    elif data == "up_flags_txt":
        user_states[chat_id] = "wait_for_flag_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Flag Emojis</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "up_apps_txt":
        user_states[chat_id] = "wait_for_app_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the <b>Service Apps</b> <code>.txt</code> file."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "add_single_emoji":
        user_states[chat_id] = "wait_for_emoji_extract"
        edit_message(chat_id, msg_id, render_body_text("📝 যেকোনো একটি Premium Emoji সেন্ড করুন (যেমন: 🇧🇩 বা 🚫):"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})

    elif data == "set_mask_emoji":
        user_states[chat_id] = "wait_for_mask_emoji"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send a Premium Custom Emoji OR plain text such as ABC12 / DXA to use between the first and last digits of masked numbers."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_emojis", "style": "danger"}]]})
        answer_callback(call["id"])

    elif data == "dl_flags_txt":
        content = generate_emoji_txt("flags")
        if content:
            send_document(chat_id, "Flag_Emojis.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No Flag Emojis found!", show_alert=True)

    elif data == "dl_apps_txt":
        content = generate_emoji_txt("apps")
        if content:
            send_document(chat_id, "Service_Apps.txt", content)
            answer_callback(call["id"], "✅ Downloaded!")
        else:
            answer_callback(call["id"], "❌ No App Emojis found!", show_alert=True)

    elif data == "del_all_flags":
        bot_settings["premium_flags"] = {}
        save_db()
        answer_callback(call["id"], "✅ All Premium Flags Deleted Successfully!", show_alert=True)

    elif data == "admin_statistics":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only.", show_alert=True)
            return
        edit_message(chat_id, msg_id, build_admin_statistics_text(), reply_markup={"inline_keyboard": [
            [{"text": "Refresh", "icon_custom_emoji_id": "5192805934073685937", "callback_data": "admin_statistics", "style": "success"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}]
        ]})

    elif data == "database_menu":
        edit_message(chat_id, msg_id, render_body_text(
            f"{PEM['file']} <b>DATABASE</b>\n\nManage the bot database backup and restore operations."
        ), reply_markup=database_keyboard())

    elif data == "db_download":
        backup = create_database_backup()
        if send_file_document(chat_id, "database_backup.zip", backup):
            answer_callback(call["id"], "Database backup sent.", show_alert=False)
        else:
            answer_callback(call["id"], "Database download failed.", show_alert=True)

    elif data == "db_upload":
        user_states[chat_id] = "wait_for_database_upload"
        edit_message(chat_id, msg_id, render_body_text(
            f"{PEM['upload']} <b>UPLOAD DATABASE</b>\n\nSend the database backup <code>.zip</code> file."
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "database_menu", "style": "danger"}]]})

    elif data == "db_clear_confirm":
        edit_message(chat_id, msg_id, render_body_text(
            f"{PEM['warn']} <b>CLEAR ALL DATABASE DATA?</b>\n\nThis will permanently remove users, balances, referrals, number stock, traffic and saved settings.\n\nContinue only if you have a backup."
        ), reply_markup={"inline_keyboard": [
            [{"text": "Yes, Clear All Data", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "db_clear_all", "style": "danger"}],
            [{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "database_menu", "style": "primary"}]
        ]})

    elif data == "db_clear_all":
        if not is_admin(chat_id):
            return
        reset_all_database_data()
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} <b>All database data has been cleared.</b>"), reply_markup=admin_panel_keyboard())

    elif data == "broadcast_msg":
        user_states[chat_id] = "wait_for_broadcast"
        edit_message(chat_id, msg_id, render_body_text("📢 <b>Broadcast Mode</b>\n\nSend the message you want to broadcast (Text, Photo, Video, File etc)."), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "upload_num":
        user_states[chat_id] = "wait_for_txt"
        edit_message(chat_id, msg_id, render_body_text("📂 Please upload the number file (.txt).\n\nEach line must contain an international number and its OTP URL.\nExample: <code>+14165551234 https://example.com/otp</code>\n\nAfter upload, enter Service and Price. Country is detected automatically from each number prefix."), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]]})

    elif data == "special_users":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Only Bot Admins can manage Special Users.", show_alert=True)
            return
        edit_message(chat_id, msg_id, special_user_management_text(), reply_markup={"inline_keyboard": [
            [{"text": "Set Special User", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "special_users_set", "style": "success"}],
            [{"text": "Clear Special Users", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "special_users_clear", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
        ]})

    elif data == "special_users_set":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Only Bot Admins can manage Special Users.", show_alert=True)
            return
        user_states[chat_id] = "wait_for_special_users"
        edit_message(chat_id, msg_id, render_body_text(
            "<b>SET SPECIAL USER</b>\n\nSend Telegram user ID(s). You can send multiple IDs separated by comma, space, or new line.\n\n"
            "These users will receive the Special User OTP earning rate."
        ), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "special_users", "style": "danger"}]]})

    elif data == "special_users_clear":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Only Bot Admins can manage Special Users.", show_alert=True)
            return
        bot_settings["special_users"] = []
        save_db()
        edit_message(chat_id, msg_id, special_user_management_text(), reply_markup={"inline_keyboard": [
            [{"text": "Set Special User", "icon_custom_emoji_id": "5353032893096567467", "callback_data": "special_users_set", "style": "success"}],
            [{"text": "Clear Special Users", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "special_users_clear", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "system_settings", "style": "primary"}]
        ]})

    elif data == "delete_files":
        kb = []
        for b_id, b_data in number_batches.items():
            # Do not expose the uploaded filename here. Show detected country + service instead.
            country_name = str(b_data.get("country") or "UNKNOWN").upper()
            service_name = str(b_data.get("service") or "UNKNOWN").upper()
            label = f"{country_name} • {service_name} ({len(b_data.get('numbers', []))})"
            kb.append([{"text": label, "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"del_b_{b_id}", "style": "danger"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}])
        txt = "🗑 Select a file to delete:" if len(kb) > 1 else f"{PEM['no']} No files found."
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("del_b_"):
        b_id = data.split("del_b_")[1]
        if b_id in number_batches:
            del number_batches[b_id]
            save_db()
            answer_callback(call["id"], "✅ File deleted!", show_alert=True)
            handle_callback({"message": {"chat": {"id": chat_id}, "message_id": msg_id}, "data": "delete_files", "id": call["id"]})

    elif data == "show_rejected":
        if not is_admin(chat_id): return
        kb = {"inline_keyboard": [
            [{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_rejected", "style": "primary"}],
            [{"text": "Clear Rejected", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "clear_rejected", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['no']} <b>Total Rejected Numbers:</b> {len(rejected_numbers_list)}"), reply_markup=kb)

    elif data == "show_used":
        if not is_admin(chat_id): return
        kb = {"inline_keyboard": [
            [{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_used", "style": "primary"}],
            [{"text": "Clear Used", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "clear_used", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['ok']} <b>Total Used Numbers:</b> {len(used_numbers_list)}"), reply_markup=kb)

    elif data == "show_unused":
        if not is_admin(chat_id): return
        unused_count = sum(len(b.get("numbers", [])) for b in number_batches.values())
        kb = {"inline_keyboard": [
            [{"text": "Download TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "dl_unused", "style": "primary"}],
            [{"text": "Clear Unused", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "clear_unused", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "primary"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['rocket']} <b>Total Unused Numbers:</b> {unused_count}"), reply_markup=kb)

    elif data in ("dl_used", "dl_unused", "dl_rejected"):
        if not is_admin(chat_id): return
        if data == "dl_used":
            values, filename = list(used_numbers_list), "used_numbers.txt"
        elif data == "dl_rejected":
            values, filename = list(rejected_numbers_list), "rejected_numbers.txt"
        else:
            # Keep each complete stock record so the exported TXT contains
            # both the phone number and its OTP API URL.
            values = [n for b in number_batches.values() for n in b.get("numbers", [])]
            filename = "unused_numbers.txt"
        if not values:
            answer_callback(call["id"], "No numbers found.", show_alert=True)
            return
        def _number_export_line(item):
            if isinstance(item, dict):
                number = str(item.get("num", "")).strip()
                api_url = str(item.get("url", "")).strip()
                return f"{number} {api_url}" if api_url else number
            return str(item)
        send_document(chat_id, filename, "\n".join(_number_export_line(x) for x in values), caption=f"{filename}: {len(values)}")
        answer_callback(call["id"])

    elif data in ("clear_used", "clear_unused", "clear_rejected"):
        if not is_admin(chat_id): return
        kind = data.replace("clear_", "")
        confirm_kb = {"inline_keyboard": [
            [{"text": "Yes, clear", "icon_custom_emoji_id": "5422557736330106570", "callback_data": f"confirm_clear_{kind}", "style": "danger"}],
            [{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"show_{kind}", "style": "primary"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['warn']} <b>Confirm clearing {kind} numbers?</b>\nThis action cannot be undone."), reply_markup=confirm_kb)

    elif data.startswith("confirm_clear_"):
        if not is_admin(chat_id): return
        kind = data.replace("confirm_clear_", "")
        if kind == "used":
            used_numbers_list.clear()
        elif kind == "rejected":
            rejected_numbers_list.clear()
        elif kind == "unused":
            for batch in number_batches.values():
                if isinstance(batch, dict):
                    batch["numbers"] = []
        save_db()
        answer_callback(call["id"], "Number list cleared.", show_alert=True)
        next_data = {"used": "show_used", "rejected": "show_rejected", "unused": "show_unused"}.get(kind, "back_to_admin")
        handle_callback({"message": {"chat": {"id": chat_id, "type": "private"}, "message_id": msg_id}, "data": next_data, "id": call["id"]})

    elif data == "lb_main":
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("lb_"):
        sub = data.replace("lb_", "")
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Fetching Data...</i>"))
        
        num_map = {"1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣", "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣", "0": "0️⃣"}
        def get_p_num(n): return "".join([num_map.get(c, c) for c in str(n)])
        
        try:
            if sub == "top_refs":
                title, field, limit, icon = "TOP 5 REFERRERS", "total_refers", 5, PEM.get('user', '👥')
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "top_otps":
                title, field, limit, icon = "TOP 5 OTP RECEIVERS", "total_otps", 5, PEM.get('msg', '📩')
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"


            final_msg = f"━━━━━━━━━━━━━━━\n{icon} <b>{title}</b>\n━━━━━━━━━━━━━━━\n{res_txt}━━━━━━━━━━━━━━━"
            kb = [[{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": data, "style": "success"}, {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
            edit_message(chat_id, msg_id, render_body_text(final_msg), reply_markup={"inline_keyboard": kb})

        except Exception as e:
            edit_message(chat_id, msg_id, render_body_text(f"❌ Error: {e}"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]})

    elif data == "lb_main":
        txt = f"━━━━━━━━━━━━━━━\n《 {PEM['admin']} <b>LEADER BOARD MENU</b> 》\n━━━━━━━━━━━━━━━\n<i>Select a category to view the top performers or history.</i>\n━━━━━━━━━━━━━━━"
        kb = [
            [{"text": "Top Referrers", "icon_custom_emoji_id": "5420145051336485498", "callback_data": "lb_top_refs", "style": "primary"}],
            [{"text": "Top OTP Receivers", "icon_custom_emoji_id": "5353001161878182134", "callback_data": "lb_top_otps", "style": "primary"}],
            [{"text": "Back to Admin", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]
        edit_message(chat_id, msg_id, render_body_text(txt), reply_markup={"inline_keyboard": kb})

    elif data.startswith("lb_"):
        sub = data.replace("lb_", "")
        edit_message(chat_id, msg_id, render_body_text("⌛ <i>Fetching Data...</i>"))
        
        num_map = {"1": "1️⃣", "2": "2️⃣", "3": "3️⃣", "4": "4️⃣", "5": "5️⃣", "6": "6️⃣", "7": "7️⃣", "8": "8️⃣", "9": "9️⃣", "0": "0️⃣"}
        def get_p_num(n): return "".join([num_map.get(c, c) for c in str(n)])
        
        try:
            if sub == "top_refs":
                title, field, limit, icon = "TOP 5 REFERRERS", "total_refers", 5, PEM.get('user', '👥')
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"

            elif sub == "top_otps":
                title, field, limit, icon = "TOP 5 OTP RECEIVERS", "total_otps", 5, PEM.get('msg', '📩')
                users = db.collection('users').order_by(field, direction="DESCENDING").limit(limit).stream()
                res_txt = ""
                count = 1
                for u in users:
                    d = u.to_dict()
                    if d.get(field, 0) > 0:
                        p = "└" if count == limit else "├"
                        res_txt += f"{p} {get_p_num(count)} <a href='tg://user?id={u.id}'>{u.id}</a> ➔ <b>{d.get(field,0)}</b>\n"
                        count += 1
                if not res_txt: res_txt = "└ <i>No data found.</i>\n"


            final_msg = f"━━━━━━━━━━━━━━━\n{icon} <b>{title}</b>\n━━━━━━━━━━━━━━━\n{res_txt}━━━━━━━━━━━━━━━"
            kb = [[{"text": "Refresh", "icon_custom_emoji_id": "5420155432272438703", "callback_data": data, "style": "success"}, {"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]
            edit_message(chat_id, msg_id, render_body_text(final_msg), reply_markup={"inline_keyboard": kb})

        except Exception as e:
            edit_message(chat_id, msg_id, render_body_text(f"❌ Error: {e}"), reply_markup={"inline_keyboard": [[{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "lb_main", "style": "danger"}]]})

    elif data == "refer_manager":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only.", show_alert=True)
            return
        managers = bot_settings.get("refer_managers", {})
        lines = [f"{PEM['gift']} <b>REFER MANAGER</b>", "━━━━━━━━━━━━━━━━━━"]
        if managers:
            for uid, pct in sorted(managers.items(), key=lambda x: str(x[0])):
                lines.append(f"User ID: <code>{html.escape(str(uid))}</code>  •  Commission: <b>{float(pct):g}%</b>")
        else:
            lines.append("No refer managers promoted yet.")
        kb = {"inline_keyboard": [
            [{"text": "Promote User", "icon_custom_emoji_id": "5352694861990501856", "callback_data": "rm_promote", "style": "success"}],
            [{"text": "Edit Commission (%)", "icon_custom_emoji_id": "5395444784611480792", "callback_data": "rm_edit", "style": "primary"}],
            [{"text": "Remove", "icon_custom_emoji_id": "5422557736330106570", "callback_data": "rm_remove", "style": "danger"}],
            [{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}]
        ]}
        edit_message(chat_id, msg_id, render_body_text("\n".join(lines)), reply_markup=kb)

    elif data == "rm_promote":
        if not is_admin(chat_id): return
        user_states[chat_id] = "rm_wait_promote_user"
        answer_callback(call["id"])
        edit_message(chat_id, msg_id, render_body_text("Send the Telegram User ID to promote as a Refer Manager:"), reply_markup=get_cancel_kb())

    elif data == "rm_edit":
        if not is_admin(chat_id): return
        user_states[chat_id] = "rm_wait_edit_user"
        answer_callback(call["id"])
        edit_message(chat_id, msg_id, render_body_text("Send the Refer Manager User ID whose commission you want to edit:"), reply_markup=get_cancel_kb())

    elif data == "rm_remove":
        if not is_admin(chat_id): return
        user_states[chat_id] = "rm_wait_remove_user"
        answer_callback(call["id"])
        edit_message(chat_id, msg_id, render_body_text("Send the Refer Manager User ID to remove:"), reply_markup=get_cancel_kb())

    elif data == "back_to_admin":
        if chat_id in user_states: del user_states[chat_id]
        edit_message(chat_id, msg_id, get_admin_text(), reply_markup=admin_panel_keyboard())
        
    elif data == "price_manager":
        if not is_admin(chat_id):
            return
        _price_manager_show(chat_id, msg_id)

    elif data.startswith("pm_sel_"):
        if not is_admin(chat_id):
            return
        try:
            item = _price_manager_pairs()[int(data[len("pm_sel_"):])]
        except Exception:
            answer_callback(call["id"], "Service/country not found. Refresh Price Manager.", show_alert=True)
            return
        temp_data[chat_id] = {"price_service": item["service"], "price_country": item["country"]}
        user_states[chat_id] = "wait_for_service_country_price"
        edit_message(chat_id, msg_id, render_body_text(
            f"<b>Service:</b> {html.escape(item['service'])}\n<b>Country:</b> {html.escape(item['country'])}\n"
            f"<b>Current price:</b> {format_money(item['price'])}\n\nNow send the updated price:"), reply_markup=get_cancel_kb())

    elif data == "gshop_admin":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only", show_alert=True); return
        key = str(bot_settings.get("guarante_shop_api_key", "") or "")
        key_label = (key[:5] + "••••••" + key[-3:]) if key else "Not set"
        pct = float(bot_settings.get("guarante_shop_markup_percent", 0) or 0)
        edit_message(chat_id, msg_id, render_body_text(
            f"<b>GUARANTEE SHOP API SETTINGS</b>\n━━━━━━━━━━━━━━━━━━\nAPI Key: <code>{html.escape(key_label)}</code>\nMarkup: <b>{pct:g}%</b>\n\nAPI Key ও markup এখানে সেট করুন."),
            reply_markup={"inline_keyboard": [
                [{"text": "Set API Key", "callback_data": "gshop_set_key", "style": "primary"}],
                [{"text": "Set Markup %", "callback_data": "gshop_set_markup", "style": "success"}],
                [{"text": "Product Management", "callback_data": "gshop_pm", "style": "success"}],
                [{"text": "Test API / Refresh Products", "callback_data": "gshop_test", "style": "primary"}],
                [{"text": "Back", "callback_data": "system_settings", "style": "danger"}]
            ]})

    elif data == "gshop_set_key":
        if not is_admin(chat_id): return
        user_states[chat_id] = "gshop_wait_key"
        edit_message(chat_id, msg_id, "নতুন Guarantee Shop API Key পাঠান:", reply_markup=get_cancel_kb())

    elif data == "gshop_set_markup":
        if not is_admin(chat_id): return
        user_states[chat_id] = "gshop_wait_markup"
        edit_message(chat_id, msg_id, "Markup/Commission percentage পাঠান (0–500):", reply_markup=get_cancel_kb())

    elif data == "gshop_test":
        if not is_admin(chat_id): return
        try:
            items = _gshop_catalog(force=True)
            edit_message(chat_id, msg_id, render_body_text(f"✅ API connection successful.\nProducts parsed: <b>{len(items)}</b>"), reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": "gshop_admin", "style": "primary"}]]})
        except Exception as exc:
            edit_message(chat_id, msg_id, render_body_text("❌ API test failed: " + html.escape(str(exc)[:250])), reply_markup={"inline_keyboard": [[{"text": "Back", "callback_data": "gshop_admin", "style": "primary"}]]})

    elif data == "gshop_home":
        _gshop_home_menu(chat_id, msg_id)

    elif data == "gshop_pm":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only", show_alert=True); return
        edit_message(chat_id, msg_id, render_body_text("<b>PRODUCT MANAGEMENT</b>\nক্যাটাগরি নির্বাচন করুন:"), reply_markup={"inline_keyboard": [
            [{"text": "Proxy", "callback_data": "gshop_pmc_proxy", "style": "primary"}, {"text": "VPN", "callback_data": "gshop_pmc_vpn", "style": "success"}],
            [{"text": "Mail", "callback_data": "gshop_pmc_mail", "style": "primary"}, {"text": "Meta AI", "callback_data": "gshop_pmc_metaai", "style": "success"}],
            [{"text": "Social", "callback_data": "gshop_pmc_social", "style": "primary"}],
            [{"text": "Back", "callback_data": "gshop_admin", "style": "danger"}]
        ]})

    elif data.startswith("gshop_pmc_"):
        if not is_admin(chat_id): return
        category = data[len("gshop_pmc_"):]
        _gshop_pm_query.pop((chat_id, category), None)
        _gshop_pm_show(chat_id, msg_id, category, 0)

    elif data.startswith("gshop_pmp_"):
        if not is_admin(chat_id): return
        _, _, category, page = data.split("_")
        _gshop_pm_show(chat_id, msg_id, category, int(page))

    elif data.startswith("gshop_pmt_"):
        if not is_admin(chat_id): return
        _, _, category, key, page = data.split("_")
        em = _gshop_enabled_map()
        if em.get(key):
            em.pop(key, None)
        else:
            em[key] = True
        save_db()
        _gshop_pm_show(chat_id, msg_id, category, int(page))

    elif data.startswith("gshop_pms_"):
        if not is_admin(chat_id): return
        category = data[len("gshop_pms_"):]
        _gshop_pm_search_cat[chat_id] = category
        user_states[chat_id] = "gshop_wait_search"
        edit_message(chat_id, msg_id, "প্রোডাক্টের নাম (বা নামের অংশ) পাঠান:", reply_markup=get_cancel_kb())

    elif data.startswith("gshop_pmx_"):
        if not is_admin(chat_id): return
        category = data[len("gshop_pmx_"):]
        _gshop_pm_query.pop((chat_id, category), None)
        _gshop_pm_show(chat_id, msg_id, category, 0)

    elif data.startswith("gshop_cat_"):
        category = data[len("gshop_cat_"):]
        _gshop_user_catalog(chat_id, category, msg_id)

    elif data.startswith("gshop_prod_"):
        _gshop_user_product(chat_id, data[len("gshop_prod_"):], msg_id)

    elif data.startswith("gshop_item_"):
        try:
            idx = int(data[len("gshop_item_"):])
            items = _gshop_catalog()
            item = items[idx]
            if not _gshop_is_enabled(item):
                answer_callback(call["id"], "এই প্রোডাক্টটি বর্তমানে বন্ধ আছে।", show_alert=True); return
            price = item.get("price")
            if price is None:
                answer_callback(call["id"], "Price information missing from API", show_alert=True); return
            total = round(price * (1 + max(0.0, float(bot_settings.get("guarante_shop_markup_percent", 0) or 0)) / 100.0), 2)
            _gshop_confirm_card(chat_id, msg_id, item, idx)
        except Exception as exc:
            answer_callback(call["id"], str(exc)[:180], show_alert=True)

    elif data.startswith("gshop_buy_"):
        try:
            delete_message(chat_id, msg_id)  # stops accidental double purchase
        except Exception:
            pass
        _gshop_buy(chat_id, data[len("gshop_buy_"):])

    elif data.startswith("gshop_prodn_") or data.startswith("gshop_bprodn_"):
        bulk = data.startswith("gshop_bprodn_")
        _gshop_user_product(chat_id, data.split("_", 2)[2], None, bulk=bulk)
        try:
            delete_message(chat_id, msg_id)
        except Exception:
            pass

    elif data == "gshop_bhome":
        _gshop_bulk_home(chat_id, msg_id)

    elif data == "gshop_bnum":
        _gshop_bulk_number_services(chat_id, msg_id)

    elif data.startswith("gshop_bcat_"):
        _gshop_user_catalog(chat_id, data[len("gshop_bcat_"):], msg_id, bulk=True)

    elif data.startswith("gshop_bprod_"):
        _gshop_user_product(chat_id, data[len("gshop_bprod_"):], msg_id, bulk=True)

    elif data.startswith("gshop_bitem_"):
        try:
            idx = int(data[len("gshop_bitem_"):])
            item = _gshop_catalog()[idx]
            if not _gshop_is_enabled(item):
                answer_callback(call["id"], "এই প্রোডাক্টটি বর্তমানে বন্ধ আছে।", show_alert=True); return
            if item.get("price") is None or item["price"] <= 0:
                answer_callback(call["id"], "Price information missing from API", show_alert=True); return
            _gshop_bulk_ctx[chat_id] = {"idx": idx, "gkey": _gshop_gkey(item), "plan": str(item.get("plan")), "maxq": _gshop_max_qty(item)}
            _bulk_gshop_stepper_view(chat_id, msg_id, _bulk_limits(_gshop_guess_cat(item))[0])
        except Exception as exc:
            answer_callback(call["id"], str(exc)[:180], show_alert=True)

    elif data.startswith("gshop_bbuy_"):
        try:
            _, _, idx_s, qty_s = data.split("_")
            idx, qty = int(idx_s), int(qty_s)
        except Exception:
            answer_callback(call["id"], "Invalid selection.", show_alert=True); return
        ctx = _gshop_bulk_ctx.get(chat_id)
        if not ctx or ctx.get("idx") != idx or qty < int(ctx.get("minq", 1) or 1) or qty > int(ctx.get("maxq", 100) or 100):
            answer_callback(call["id"], "Session expired. Start again.", show_alert=True); return
        try:
            delete_message(chat_id, msg_id)
        except Exception:
            pass
        _gshop_bulk_ctx.pop(chat_id, None)
        _gshop_buy(chat_id, idx, qty, expect=(ctx["gkey"], ctx["plan"]))

    elif data == "system_settings":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Only Bot Admins can open System Settings.", show_alert=True)
            return
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['gear']} <b>System Settings</b>\nManage advanced bot configurations below:"), reply_markup=system_settings_keyboard())





    elif data == "manage_fj":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "toggle_fj":
        bot_settings["fj_on"] = not bot_settings["fj_on"]
        save_db()
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "add_fj":
        user_states[chat_id] = "wait_for_add_fj"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Channel Username or Invite Link:\n<i>(Note: For private channels, use the numeric ID like -100...)</i>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_fj", "style": "danger"}]]})

    elif data.startswith("del_fj_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fj_channels"]):
            del bot_settings["fj_channels"][idx]
            save_db()
            answer_callback(call["id"], "✅ Channel deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['link']} <b>FORCE JOIN SYSTEM</b>\nManage channels below:"), reply_markup=fj_settings_keyboard())

    elif data == "manage_admins":
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "add_adm":
        user_states[chat_id] = "wait_for_add_adm"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the User ID of the new Admin:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_admins", "style": "danger"}]]})

    elif data.startswith("del_adm_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["admins"]):
            del bot_settings["admins"][idx]
            save_db()
            answer_callback(call["id"], "✅ Admin deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text(f"{PEM['user']} <b>ADMIN MANAGEMENT</b>\nManage your bot admins below:"), reply_markup=admin_settings_keyboard())

    elif data == "manage_otp_groups":
        edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "add_fw":
        user_states[chat_id] = "wait_for_add_fw_id"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the Group ID/Username to forward messages to:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})

    elif data.startswith("manage_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            grp_id = bot_settings["fw_groups"][idx]["chat_id"]
            edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {grp_id}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("add_fwbtn_"):
        idx = int(data.split("_")[2])
        user_states[chat_id] = "wait_for_add_fw_btn"
        temp_data[chat_id] = {"msg_id": msg_id, "fw_idx": idx}
        edit_message(chat_id, msg_id, render_body_text("📝 Send Custom Inline Button format:\n<code>Button Text - https://link.com</code>"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": f"manage_fw_{idx}", "style": "danger"}]]})

    elif data.startswith("del_fwbtn_"):
        parts = data.split("_")
        idx, b_idx = int(parts[2]), int(parts[3])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            if 0 <= b_idx < len(bot_settings["fw_groups"][idx]["buttons"]):
                del bot_settings["fw_groups"][idx]["buttons"][b_idx]
                save_db()
                answer_callback(call["id"], "✅ Button deleted!", show_alert=True)
                edit_message(chat_id, msg_id, render_body_text(f"🛡 <b>Manage Group:</b> {bot_settings['fw_groups'][idx]['chat_id']}"), reply_markup=specific_fw_group_keyboard(idx))

    elif data.startswith("del_fw_"):
        idx = int(data.split("_")[2])
        if 0 <= idx < len(bot_settings["fw_groups"]):
            del bot_settings["fw_groups"][idx]
            save_db()
            answer_callback(call["id"], "✅ Group deleted!", show_alert=True)
            edit_message(chat_id, msg_id, render_body_text("🛡 <b>OTP GROUP MANAGEMENT</b>\nManage settings below:"), reply_markup=otp_groups_list_keyboard())

    elif data == "edit_otp_link":
        user_states[chat_id] = "wait_for_otp_link"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text("📝 Send the new OTP Group Link:"), reply_markup={"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "manage_otp_groups", "style": "danger"}]]})





    elif data.startswith("add_ptype_"):
        pass










    elif data == "support_management":
        if not is_admin(chat_id): return
        edit_message(chat_id, msg_id, support_management_text(), reply_markup=support_management_keyboard())
        answer_callback(call["id"])

    elif data == "support_edit_link":
        if not is_admin(chat_id): return
        user_states[chat_id] = "support_admin_link"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['msg']} <b>EDIT SUPPORT LINK</b>\n\nSend the new Telegram support link.\nExample: <code>https://t.me/your_support</code>"), reply_markup={"inline_keyboard":[[{"text":"CANCEL","icon_custom_emoji_id":"5267490665117275176","callback_data":"support_management","style":"danger"}]]})
        answer_callback(call["id"])

    elif data == "support_edit_name":
        if not is_admin(chat_id): return
        user_states[chat_id] = "support_admin_name"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['msg']} <b>EDIT SUPPORT BUTTON NAME</b>\n\nSend the new name for the Support button."), reply_markup={"inline_keyboard":[[{"text":"CANCEL","icon_custom_emoji_id":"5267490665117275176","callback_data":"support_management","style":"danger"}]]})
        answer_callback(call["id"])

    elif data == "support_start":
        user_states[chat_id] = "support_wait_message"
        temp_data[chat_id] = {"msg_id": msg_id}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['msg']} <b>SUPPORT MESSAGE</b>\n\nSend your problem/message now. It will be delivered to the admin.\n\n<i>After sending, wait for the admin reply.</i>"), reply_markup={"inline_keyboard":[[{"text":"CANCEL","icon_custom_emoji_id":"5267490665117275176","callback_data":"close_msg","style":"danger"}]]})
        answer_callback(call["id"])

    elif data.startswith("support_reply_"):
        if not is_admin(chat_id): return
        target = data.replace("support_reply_", "", 1)
        user_states[chat_id] = "support_admin_reply"
        temp_data[chat_id] = {"msg_id": msg_id, "target_user": target}
        edit_message(chat_id, msg_id, render_body_text(f"{PEM['msg']} <b>REPLY TO USER</b>\n\nSend your reply message now."), reply_markup={"inline_keyboard":[[{"text":"CANCEL","icon_custom_emoji_id":"5267490665117275176","callback_data":"close_msg","style":"danger"}]]})
        answer_callback(call["id"])

    elif data.startswith("support_close_"):
        if not is_admin(chat_id): return
        target = data.replace("support_close_", "", 1)
        send_message(target, render_body_text(f"{PEM['msg']} <b>Support ticket closed.</b>\n\nIf you need more help, open Support again."), reply_markup=main_menu(target))
        delete_message(chat_id, msg_id)
        answer_callback(call["id"], "Support ticket closed.")

    elif data == "dxa_sup_link":
        if not is_admin(chat_id): return
        edit_message(chat_id, msg_id, support_management_text(), reply_markup=support_management_keyboard())
        answer_callback(call["id"])

    elif data == "console_otp_toggle":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Only Bot Admins can change Console OTP.", show_alert=True)
            return
        bot_settings["console_otp"] = not bool(bot_settings.get("console_otp", False))
        save_db()
        style = "success" if bot_settings["console_otp"] else "danger"
        kb = admin_panel_keyboard()
        # admin_panel_keyboard reads the saved state and sets the correct color.
        edit_message(chat_id, msg_id, render_body_text(
            f"{PEM['ok'] if bot_settings['console_otp'] else PEM['no']} "
            f"<b>Console OTP {'Enabled' if bot_settings['console_otp'] else 'Disabled'}</b>"
        ), reply_markup=kb)
        answer_callback(call["id"])
        return

    elif data == "console_traffic_cycle":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Only Bot Admins can change Consol Traffic.", show_alert=True)
            return
        mode = str(bot_settings.get("console_traffic_mode", "on")).lower()
        if mode not in ("off", "on", "all"):
            mode = "on" if bot_settings.get("console_traffic", True) else "off"
        # Cycle: ON (green) -> OFF (blue) -> ALL ON (red) -> ON
        next_mode = {"on": "off", "off": "all", "all": "on"}[mode]
        bot_settings["console_traffic_mode"] = next_mode
        # Keep legacy boolean in sync for compatibility.
        bot_settings["console_traffic"] = next_mode != "off"
        save_db()
        style = {"on": "success", "off": "primary", "all": "danger"}[next_mode]
        traffic_kb = {"inline_keyboard": [
            [{"text": "Consol Traffic", "icon_custom_emoji_id": "5203993413346680064", "callback_data": "console_traffic_cycle", "style": style}],
            [{"text": "Set Traffic Time", "icon_custom_emoji_id": "5420155432272438703", "callback_data": "traffic_time_custom", "style": "primary"}],
            [{"text": "Back to Menus", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "menu_design_list", "style": "danger"}]
        ]}
        answer_callback(call["id"])
        edit_message(chat_id, msg_id, render_body_text(f"📊 <b>Edit TRAFFIC</b>\n\nCurrent traffic window: <b>{max(1, int(bot_settings.get('traffic_window_minutes', 30)))} minutes</b>\n\nConsol Traffic mode updated."), reply_markup=traffic_kb)

    elif data == "dxa_control":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Only Bot Admins can access DXA Control.", show_alert=True)
            return
        if chat_id in user_states: del user_states[chat_id]
        if chat_id in temp_data: del temp_data[chat_id]
        edit_message(chat_id, msg_id, render_body_text("🕹 <b>DXA CONTROL PANEL</b>"), reply_markup=dxa_control_keyboard())
        answer_callback(call["id"])






    elif data.startswith("dxa_"):
        key = data.replace("dxa_", "")
        key_map = {"otp_r": "otp_reward", "ref_r": "refer_reward", "cool": "cooldown", "num_req": "num_req", "num_share": "num_share", "sup_link": "support_link"}
        if key in key_map:
            temp_data[chat_id] = {"msg_id": msg_id, "key": key_map[key]}
            user_states[chat_id] = "set_dxa"
            cancel_kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "cancel_dxa_edit", "style": "danger"}]]}
            edit_message(chat_id, msg_id, render_body_text(f"📝 Please send the new value for <code>{key_map[key]}</code>:"), reply_markup=cancel_kb)
            answer_callback(call["id"])

    elif data == "buy_once":
        ctx = bulk_contexts.get(chat_id) or {}
        service, country = ctx.get("service"), ctx.get("country")
        if not service or not country:
            answer_callback(call["id"], "Selection expired. Please choose the country again.", show_alert=True)
            return
        st, payload = try_buy_local(chat_id, service=service, country=country, kind="service",
                                    change_cb=f"paid_new:{service}:{country}", country_cb=f"g_s_{service}")
        if st == "ok":
            answer_callback(call["id"])
            show_paid_number(chat_id, msg_id, payload)
        elif st == "no_balance":
            answer_callback(call["id"], f"Insufficient balance! Price: {format_money(payload['price'])} | Balance: {format_money(payload['balance'])}.", show_alert=True)
            notify_no_balance(chat_id, payload)
        else:
            answer_callback(call["id"], "No numbers available for this service and country.", show_alert=True)

    elif data == "api_revoke":
        db.collection("users").document(str(chat_id)).set({"api_key": "", "api_enabled": False}, merge=True)
        if chat_id in user_cache:
            user_cache[chat_id]["api_key"] = ""
            user_cache[chat_id]["api_enabled"] = False
        answer_callback(call["id"], "API Key revoked. API access is now disabled.", show_alert=True)
        edit_message(chat_id, msg_id, render_body_text(
            f"{PEM['no']} <b>API KEY REVOKED</b>\n\n"
            "আপনার API Key বাতিল করা হয়েছে। এখন থেকে এই Key দিয়ে কোনো Sub-Bot API ব্যবহার করতে পারবে না।\n"
            "আবার API চালু করতে Main Menu থেকে Get API চাপুন."),
            reply_markup={"inline_keyboard": [[{"text": "Get API", "icon_custom_emoji_id": "5197288647275071607", "callback_data": "close_msg", "style": "success"}]]})

    elif data == "api_download_docs":
        api_base = _public_base_url()
        answer_callback(call["id"], "API Documentation file is being sent.")
        send_document(chat_id, "Number_Stock_API_Integration_Guide.txt",
                      build_api_documentation(api_base),
                      caption=render_body_text(
                          f"{PEM['file']} <b>NUMBER STOCK API DOCUMENTS</b>\n\n"
                          "আপনি যদি developer হয়ে থাকেন তাহলে এই ফাইল নিয়ে বট তৈরি করে নিতে পারেন।"))

    elif data == "api_regenerate":
        # Backward compatibility for old inline buttons from previous bot versions.
        new_key = "nb_" + secrets.token_urlsafe(32)
        db.collection("users").document(str(chat_id)).set({"api_key": new_key, "api_enabled": True}, merge=True)
        if chat_id in user_cache:
            user_cache[chat_id]["api_key"] = new_key
            user_cache[chat_id]["api_enabled"] = True
        answer_callback(call["id"], "New API key generated. Old key is now invalid.", show_alert=True)
        send_document(chat_id, "Number_Stock_API_Integration_Guide.txt",
                      build_api_documentation(_public_base_url()),
                      caption="Number Stock API v1 - Complete integration guide.")

    elif data.startswith("mbs:"):
        service = data.split(":", 1)[1]
        countries = sorted({str(b.get("country", "")) for b in number_batches.values()
                            if str(b.get("service", "")) == service and str(b.get("country", "")).strip()
                            and any(n.get("url") and not n.get("used_by") and not n.get("shares")
                                    for n in b.get("numbers", []) if isinstance(n, dict))})
        if not countries:
            answer_callback(call["id"], "No uploaded stock for this service.", show_alert=True)
            return
        c_msg = bot_settings["custom_messages"].get("select_country", {})
        txt = render_body_text(c_msg.get("text", "📌 Choice a country:").replace("{service}", service))
        rows = []
        for country in countries:
            _p = _uploaded_unit_price(service, country)
            _stock = _uploaded_available_stock_count(service, country)
            _label = f"{country} • {format_money(_p) if _p is not None else 'N/A'} • Stock: {_stock}"
            rows.append([{"text": _label[:60], "icon_custom_emoji_id": _country_flag_emoji_id(country),
                          "callback_data": "mbc:" + service + "|" + country, "style": "primary"}])
        custom_buttons = []
        for cb_ in c_msg.get("buttons", []):
            b_copy = cb_.copy()
            b_copy.setdefault("style", "primary")
            custom_buttons.append(b_copy)
        for i in range(0, len(custom_buttons), 2):
            rows.append(custom_buttons[i:i + 2])
        rows.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "gshop_bnum", "style": "danger"}])
        answer_callback(call["id"])
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": rows})

    elif data.startswith("mbc:"):
        pair = data.split(":", 1)[1]
        if "|" not in pair:
            answer_callback(call["id"], "Invalid selection.", show_alert=True); return
        service, country = pair.split("|", 1)
        bulk_contexts[chat_id] = {"service": service, "country": country}
        answer_callback(call["id"])
        _bulk_stepper_view(chat_id, msg_id, _bulk_limits("number")[0])

    elif data.startswith("bqset_"):
        ctx = bulk_contexts.get(chat_id) or {}
        service, country = ctx.get("service"), ctx.get("country")
        if not service or not country:
            answer_callback(call["id"], "Session expired. Please select the service again.", show_alert=True); return
        try:
            q = int(data.split("_", 1)[1])
        except Exception:
            answer_callback(call["id"]); return
        lo, hi = _bulk_limits("number")
        avail = len(_bulk_stock_entries(service, country))
        if q < lo:
            answer_callback(call["id"], f"Minimum quantity is {lo}.", show_alert=True); return
        if q > hi:
            answer_callback(call["id"], f"Maximum quantity is {hi}.", show_alert=True); return
        if q > avail:
            answer_callback(call["id"], f"Only {avail} in stock.", show_alert=True); return
        answer_callback(call["id"])
        _bulk_stepper_view(chat_id, msg_id, q)

    elif data.startswith("bqnoop_") or data.startswith("bgnoop_"):
        answer_callback(call["id"])

    elif data == "bqcustom":
        ctx = bulk_contexts.get(chat_id) or {}
        if not ctx.get("service") or not ctx.get("country"):
            answer_callback(call["id"], "Session expired. Please select the service again.", show_alert=True); return
        lo, hi = _bulk_limits("number")
        user_states[chat_id] = "wait_for_bulk_qty"
        answer_callback(call["id"])
        _bulk_swap(chat_id, msg_id, render_body_text(f"{PEM['pin']} <b>Enter quantity ({lo}–{hi}):</b> কত পিস নিতে চান তা নিচে লিখুন"), get_cancel_kb())

    elif data.startswith("bgset_"):
        ctx, item = _bulk_gshop_item(chat_id)
        if not item:
            answer_callback(call["id"], "Session expired. Please select the product again.", show_alert=True); return
        try:
            q = int(data.split("_", 1)[1])
        except Exception:
            answer_callback(call["id"]); return
        lo, cap = _bulk_gshop_range(item)
        if q < lo:
            answer_callback(call["id"], f"Minimum quantity is {lo}.", show_alert=True); return
        if q > cap:
            answer_callback(call["id"], f"Maximum quantity is {cap}.", show_alert=True); return
        answer_callback(call["id"])
        _bulk_gshop_stepper_view(chat_id, msg_id, q)

    elif data == "bgcustom":
        ctx, item = _bulk_gshop_item(chat_id)
        if not item:
            answer_callback(call["id"], "Session expired. Please select the product again.", show_alert=True); return
        lo, cap = _bulk_gshop_range(item)
        ctx.update({"minq": lo, "maxq": cap})
        user_states[chat_id] = "gshop_wait_bulk_qty"
        answer_callback(call["id"])
        _bulk_swap(chat_id, msg_id, render_body_text(f"{PEM['pin']} <b>Enter quantity ({lo}–{cap}):</b> কত পিস নিতে চান তা নিচে লিখুন"), get_cancel_kb())

    elif data.startswith("bgok_"):
        ctx, item = _bulk_gshop_item(chat_id)
        if not item:
            answer_callback(call["id"], "Session expired. Please select the product again.", show_alert=True); return
        try:
            q = int(data.split("_", 1)[1])
        except Exception:
            answer_callback(call["id"]); return
        lo, cap = _bulk_gshop_range(item)
        if q < lo or q > cap:
            answer_callback(call["id"], f"Quantity must be {lo}–{cap}.", show_alert=True); return
        answer_callback(call["id"])
        try:
            delete_message(chat_id, msg_id)
        except Exception:
            pass
        _gshop_bulk_ctx.pop(chat_id, None)
        _gshop_buy(chat_id, ctx["idx"], q, expect=(ctx["gkey"], ctx["plan"]))

    elif data == "bulk_manage":
        if not is_admin(chat_id):
            return
        user_states.pop(chat_id, None)
        temp_data.pop(chat_id, None)
        answer_callback(call["id"])
        _bulk_manage_home(chat_id, msg_id)

    elif data == "bm_all" or data.startswith("bm_s:"):
        if not is_admin(chat_id):
            return
        answer_callback(call["id"])
        _bulk_manage_service(chat_id, "all" if data == "bm_all" else data.split(":", 1)[1], msg_id)

    elif data.startswith("bm_f:"):
        if not is_admin(chat_id):
            return
        try:
            _, scope, field = data.split(":", 2)
            assert field in ("min", "max")
        except Exception:
            answer_callback(call["id"]); return
        temp_data[chat_id] = {"bm_scope": scope, "bm_field": field, "msg_id": msg_id}
        user_states[chat_id] = "bulk_limit_input"
        answer_callback(call["id"])
        cancel_kb = {"inline_keyboard": [[{"text": "Cancel", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "bulk_manage", "style": "danger"}]]}
        edit_message(chat_id, msg_id, render_body_text(f"📝 Send the new <b>{field.upper()}</b> bulk quantity (1–1000):"), reply_markup=cancel_kb)

    elif data == "bulk_start":
        ctx = bulk_contexts.get(chat_id) or {}
        if not ctx.get("service") or not ctx.get("country"):
            answer_callback(call["id"], "Selection expired. Please choose the country again.", show_alert=True)
            return
        user_states[chat_id] = "wait_for_bulk_qty"
        answer_callback(call["id"])
        send_message(chat_id, render_body_text("Enter how many numbers you want to buy ({}–{}):".format(*_bulk_limits("number"))), reply_markup=get_cancel_kb())

    elif data == "bulk_cancel":
        user_states.pop(chat_id, None)
        temp_data.pop(chat_id, None)
        bulk_contexts.pop(chat_id, None)
        _gshop_bulk_ctx.pop(chat_id, None)
        answer_callback(call["id"], "Bulk purchase cancelled.")
        _bulk_swap(chat_id, msg_id, render_body_text("Bulk purchase cancelled."))

    elif data == "bulk_confirm" or data.startswith("bqok_"):
        if data.startswith("bqok_"):
            ctx = bulk_contexts.get(chat_id) or {}
            _svc, _cty = ctx.get("service"), ctx.get("country")
            if not _svc or not _cty:
                answer_callback(call["id"], "Session expired. Please select the service again.", show_alert=True); return
            try:
                _q = int(data.split("_", 1)[1])
            except Exception:
                answer_callback(call["id"]); return
            _lo, _hi = _bulk_limits("number")
            if _q < _lo or _q > _hi:
                answer_callback(call["id"], f"Quantity must be {_lo}–{_hi}.", show_alert=True); return
            _avail = len(_bulk_stock_entries(_svc, _cty))
            if _avail < _q:
                answer_callback(call["id"], f"Only {_avail} in stock.", show_alert=True); return
            temp_data[chat_id] = {"bulk_qty": _q, "bulk_service": _svc, "bulk_country": _cty}
        info = temp_data.get(chat_id, {})
        service, country = info.get("bulk_service"), info.get("bulk_country")
        qty = int(info.get("bulk_qty", 0) or 0)
        if not service or not country or qty < 1:
            answer_callback(call["id"], "Bulk purchase session expired. Start again.", show_alert=True)
            return
        with purchase_lock:
            candidates = []
            for b_id, batch in number_batches.items():
                if batch.get("service") != service or batch.get("country") != country:
                    continue
                price = get_effective_batch_price(batch)
                for item in batch.get("numbers", []):
                    if item.get("url") and not item.get("used_by") and not item.get("shares"):
                        candidates.append((price, random.random(), b_id, item))
            # A number must only be sold once, even if an admin uploaded it in multiple files.
            deduped = []
            seen_numbers = set()
            for candidate in candidates:
                number_key = str(candidate[3].get("num", "")).strip()
                if number_key and number_key not in seen_numbers:
                    seen_numbers.add(number_key)
                    deduped.append(candidate)
            candidates = deduped
            if len(candidates) < qty:
                user_states[chat_id] = "wait_for_bulk_qty"
                answer_callback(call["id"], f"Stock changed. Only {len(candidates)} available. Enter a new quantity.", show_alert=True)
                send_message(chat_id, render_body_text(f"Available unused stock: <b>{len(candidates)}</b>. Enter a new quantity (1–1000):"), reply_markup=get_cancel_kb())
                return
            candidates.sort(key=lambda x: (x[0], x[1]))
            selected = candidates[:qty]
            total = sum(float(x[0]) for x in selected)
            balance = float(get_user(chat_id).get("balance", 0) or 0)
            if balance + 1e-9 < total:
                answer_callback(call["id"], "Insufficient balance. Please deposit first.", show_alert=True)
                send_message(chat_id, render_body_text(
                    f"{PEM['no']} <b>Insufficient balance!</b>\n"
                    f"Total: <b>{format_money(total)}</b>\nBalance: <b>{format_money(balance)}</b>"
                ), reply_markup={"inline_keyboard": [
                    [{"text": "Deposit", "icon_custom_emoji_id": "5190899075968441286", "callback_data": "deposit_open", "style": "success"}]
                ]})
                return
            update_balance(chat_id, -total)
            selected_by_batch = {}
            purchased = []
            for price, _rand, b_id, item in selected:
                selected_by_batch.setdefault(b_id, set()).add(str(item.get("num", "")))
                purchased.append({"num": str(item.get("num", "")), "url": str(item.get("url", "")), "price": float(price), "batch_id": b_id})
            _sold_nums = set().union(*selected_by_batch.values()) if selected_by_batch else set()
            for _ob in number_batches.values():
                _ob["numbers"] = [n for n in _ob.get("numbers", []) if str(n.get("num", "")) not in _sold_nums]
            sale_id = str(uuid.uuid4())[:10]
            bulk_sales[sale_id] = {"user": chat_id, "service": service, "country": country, "quantity": qty,
                                   "total": total, "time": time.time(), "numbers": purchased, "watch": True}
            total_assigned_stats += qty
            save_db()
        user_states.pop(chat_id, None)
        temp_data.pop(chat_id, None)
        bulk_contexts.pop(chat_id, None)
        file_text = "\n".join(f"{x['num']} {x['url']}" for x in purchased)
        delivery = send_document(chat_id, f"Bulk_{sale_id}.txt", file_text, caption=render_body_text(
            f"{PEM['ok']} <b>Bulk purchase complete: {qty} numbers | Total: {format_money(total)}</b>"
        ))
        if not delivery or delivery.get("ok") is not True:
            with purchase_lock:
                for item in purchased:
                    b_id = item.get("batch_id")
                    if b_id in number_batches:
                        number_batches[b_id].setdefault("numbers", []).append({"num": item["num"], "url": item["url"], "shares": 0, "used_by": []})
                bulk_sales.pop(sale_id, None)
                update_balance(chat_id, total)
                total_assigned_stats = max(0, total_assigned_stats - qty)
                save_db()
            answer_callback(call["id"], "File delivery failed. Your balance has been refunded; please try again.", show_alert=True)
            _bulk_finish(chat_id, msg_id, render_body_text("❌ File delivery failed. Your balance has been refunded and stock restored."))
            return
        # Send one summary Activity Group notice for the completed Bulk Buy.
        # Show a single unit price when uniform; otherwise show the actual price range.
        bulk_prices = [float(item.get("price", 0) or 0) for item in purchased]
        if bulk_prices and all(abs(price - bulk_prices[0]) < 1e-9 for price in bulk_prices):
            bulk_unit_price_text = format_money(bulk_prices[0])
        elif bulk_prices:
            bulk_unit_price_text = f"{format_money(min(bulk_prices))} – {format_money(max(bulk_prices))}"
        else:
            bulk_unit_price_text = format_money(0)
        _activity_group_notify(
            f"{PEM['phone']} <b>BULK NUMBER PURCHASED</b>\n━━━━━━━━━━━━━━━━━━\n"
            f"{PEM['pin']} <b>User ID:</b> <code>{mask_activity_user_id(chat_id)}</code>\n"
            f"{PEM['world']} <b>Country:</b> {html.escape(str(country))}\n"
            f"{PEM['msg']} <b>Service:</b> {html.escape(str(service))}\n"
            f"{PEM['phone']} <b>Quantity:</b> <b>{qty}</b>\n"
            f"{PEM['money']} <b>Price:</b> <b>{bulk_unit_price_text}</b>\n"
            f"💰 <b>Total Cost:</b> <b>{format_money(total)}</b>"
        )

        answer_callback(call["id"], "Bulk purchase completed.")
        _bulk_finish(chat_id, msg_id, render_body_text(f"✅ <b>Bulk purchase completed.</b>\nQuantity: <b>{qty}</b>\nTotal paid: <b>{format_money(total)}</b>"))

    elif data == "bulk_selled":
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only.", show_alert=True)
            return
        sales = sorted(bulk_sales.items(), key=lambda kv: kv[1].get("time", 0), reverse=True)
        lines = [f"Total bulk orders: <b>{len(sales)}</b>"]
        kb = []
        for sale_id, sale in sales[:30]:
            label = f"{sale.get('service','')} • {sale.get('country','')} ({sale.get('quantity',0)})"
            kb.append([{"text": label[:60], "icon_custom_emoji_id": "5352694861990501856", "callback_data": f"bulk_dl_{sale_id}", "style": "primary"}])
            lines.append(f"\n{html.escape(label)} — User <code>{sale.get('user')}</code> — {format_money(sale.get('total', 0))}")
        kb.insert(0, [{"text": "Download All TXT", "icon_custom_emoji_id": "5257969839313526622", "callback_data": "bulk_dl_all", "style": "success"}])
        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_admin", "style": "danger"}])
        edit_message(chat_id, msg_id, render_body_text("<b>BULK SELLED</b>\n━━━━━━━━━━━━━━━━━━\n" + "\n".join(lines)), reply_markup={"inline_keyboard": kb})

    elif data.startswith("bulk_dl_"):
        if not is_admin(chat_id):
            answer_callback(call["id"], "Admin only.", show_alert=True)
            return
        if data == "bulk_dl_all":
            selected_sales = list(bulk_sales.items())
            filename = "Bulk_Selled_All.txt"
        else:
            sale_id = data[len("bulk_dl_"):]
            sale = bulk_sales.get(sale_id)
            selected_sales = [(sale_id, sale)] if sale else []
            filename = f"Bulk_Selled_{sale_id}.txt"
        if not selected_sales:
            answer_callback(call["id"], "No bulk sale records found.", show_alert=True)
            return
        out = []
        for sale_id, sale in selected_sales:
            out.append(f"# Sale: {sale_id} | User: {sale.get('user')} | Service: {sale.get('service')} | Country: {sale.get('country')} | Quantity: {sale.get('quantity')} | Total: {sale.get('total')}")
            out.extend(f"{x.get('num','')} {x.get('url','')}" for x in sale.get("numbers", []))
            out.append("")
        send_document(chat_id, filename, "\n".join(out), caption=f"Bulk sales export: {len(selected_sales)} order(s)")
        answer_callback(call["id"])

    elif data == "back_to_services":
        local_srvs = set([b["service"] for b in number_batches.values() if b["numbers"]])
        all_services = local_srvs
        
        if not all_services:
            answer_callback(call["id"], "❌ No numbers or services available!", show_alert=True)
            return
            
        c_msg = bot_settings["custom_messages"].get("get_number", {})
        txt = render_body_text(c_msg.get("text", f"{PEM['pin']} Select Service"))
        
        kb = []
        service_buttons = []
        for s in sorted(all_services, key=lambda x: str(x).lower()):
            emoji_id = _service_emoji_id(s)
            service_buttons.append({"text": f"{s}", "icon_custom_emoji_id": emoji_id, "callback_data": f"g_s_{s}", "style": "primary"})
        for i in range(0, len(service_buttons), 2):
            kb.append(service_buttons[i:i + 2])
        
        for b in c_msg.get("buttons", []): 
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            kb.append([b_copy])
        kb.append([{"text": "Close", "icon_custom_emoji_id": "5420130255174145507", "callback_data": "close_msg", "style": "danger"}])
        
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})

    elif data.startswith("g_s_"):
        service = data.split("g_s_")[1]
        local_cnts = {str(b.get("country", "")) for b in number_batches.values()
                      if str(b.get("service", "")).casefold() == str(service).casefold()
                      and str(b.get("country", "")).strip()
                      and _uploaded_available_stock_count(service, str(b.get("country", ""))) > 0}
        all_countries = local_cnts
        
        c_msg = bot_settings["custom_messages"].get("select_country", {})
        raw_txt = c_msg.get("text", "📌 Choice a country:").replace("{service}", service)
        txt = render_body_text(raw_txt)
        
        flags_db = bot_settings.get("premium_flags", {})
        kb = []
        # Country buttons: one country per row, blue inline style.
        country_buttons = []
        for c in sorted(all_countries, key=lambda x: str(x).lower()):
            emoji_id = "5780471598922337683" # Default flag
            _c_iso = get_uploaded_country_iso(c)
            for flag_code, flag_data in flags_db.items():
                iso = str(flag_data.get("iso", "")).upper()
                name = str(flag_data.get("name", "")).upper()
                if (_c_iso != "XX" and iso == _c_iso) or (_c_iso == "XX" and (str(c).upper() == iso or str(c).upper() == name)):
                    if flag_data.get("id"):
                        emoji_id = flag_data["id"]
                        break
            _price = _uploaded_unit_price(service, c)
            _stock = _uploaded_available_stock_count(service, c)
            _label = f"{c} • {format_money(_price) if _price is not None else 'N/A'} • Stock: {_stock}"
            country_buttons.append({"text": _label[:60], "icon_custom_emoji_id": emoji_id,
                                    "callback_data": f"g_c_{service}_{c}", "style": "primary"})

        for country_button in country_buttons:
            kb.append([country_button])

        # Custom inline buttons: 2 per row.
        custom_buttons = []
        for b in c_msg.get("buttons", []):
            b_copy = b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            custom_buttons.append(b_copy)
        for i in range(0, len(custom_buttons), 2):
            kb.append(custom_buttons[i:i + 2])

        kb.append([{"text": "Back", "icon_custom_emoji_id": "5267490665117275176", "callback_data": "back_to_services", "style": "danger"}])
        edit_message(chat_id, msg_id, txt, reply_markup={"inline_keyboard": kb})

    elif data.startswith("g_c_") or data.startswith("c_n_"):
        # After service and country selection, immediately provide one number.
        # ১. গ্লোবাল কুলডাউন চেক (সকল নাম্বার মেথডের জন্য)
        now = time.time()
        if now - user_cooldowns.get(chat_id, 0) < bot_settings["cooldown"]:
            answer_callback(call["id"], f"⌛ Please wait {int(bot_settings['cooldown'] - (now - user_cooldowns.get(chat_id, 0)))}s.", show_alert=True)
            return
        
        # কুলডাউন আপডেট
        user_cooldowns[chat_id] = now
        
        # আগের নাম্বার এক্সপায়ার করা
        expire_previous_number(chat_id)

        # যদি সার্চ নাম্বার থেকে আসে
        if data.startswith("c_n_s_"):
            answer_callback(call["id"], "❌ Search number is unavailable. Please select a service and country from uploaded stock.", show_alert=True)
            return

        # যদি আপলোড করা বা সার্ভিস থেকে আসে
        parts = data.split("_")
        service = parts[2]
        country = parts[3]

        # 💰 Paid uploaded numbers (number + API URL): charge balance, then poll API for OTP
        _st, _payload = try_buy_local(chat_id, service=service, country=country, kind="service",
                                      change_cb=f"paid_new:{service}:{country}", country_cb=f"g_s_{service}")
        if _st == "ok":
            answer_callback(call["id"])
            show_paid_number(chat_id, msg_id, _payload)
            return
        elif _st == "no_balance":
            answer_callback(call["id"], f"❌ Insufficient balance! Price: {format_money(_payload['price'])} | Balance: {format_money(_payload['balance'])}. Contact an admin to add balance.", show_alert=True)
            notify_no_balance(chat_id, _payload)
            return

        available_indices = []
        # Check Local Stock First
        for b_id, b_data in number_batches.items():
            if b_data["service"] == service and b_data["country"] == country:
                for idx, n_obj in enumerate(b_data["numbers"]):
                    if chat_id not in n_obj.get("used_by", []):
                        available_indices.append((b_id, idx))

        # Uploaded local stock only; remote number-provider fallback is disabled.
        if not available_indices:
            answer_callback(call["id"], "❌ Number out of stock!", show_alert=True)
            if data.startswith("c_n_"):
                delete_message(chat_id, msg_id)
            return

        random.shuffle(available_indices)
        
        fetched_nums = []
        for b_id, idx in available_indices:
            if len(fetched_nums) >= bot_settings["num_req"]: break
            n_obj = number_batches[b_id]["numbers"][idx]
            
            fetched_nums.append(n_obj["num"])
            
            # 🌟 Save File Specific Rate
            assigned_number_rates[n_obj["num"]] = {"normal": float(number_batches[b_id].get("normal_rate", number_batches[b_id].get("rate", bot_settings.get("otp_reward", 0.0)))), "special": float(number_batches[b_id].get("special_rate", number_batches[b_id].get("normal_rate", number_batches[b_id].get("rate", bot_settings.get("otp_reward", 0.0)))))}
            
            n_obj["shares"] += 1
            n_obj["used_by"].append(chat_id)
            total_assigned_stats += 1
            
            if n_obj["shares"] >= bot_settings.get("num_share", 1):
                n_obj["to_remove"] = True
                used_numbers_list.append(n_obj["num"])

        for b_id in number_batches:
            number_batches[b_id]["numbers"] = [n for n in number_batches[b_id]["numbers"] if not n.get("to_remove")]
        save_db()

        if not fetched_nums:
            answer_callback(call["id"], "❌ You have already taken all numbers or stock is empty!", show_alert=True)
            if data.startswith("c_n_"): delete_message(chat_id, msg_id)
            return

        app_full_name, _ = get_service_info_html(service)
        emoji_id = "5337302974806922068"
        apps_db = bot_settings.get("premium_apps", {})
        for app_key, app_data in apps_db.items():
            if service.upper() == app_key or service.upper() in app_key or app_key in service.upper():
                if "id" in app_data:
                    emoji_id = app_data["id"]
                    break
        kb = [[{"text": f"{app_full_name}", "icon_custom_emoji_id": emoji_id, "callback_data": "ignore", "style": "primary"}]]
        
        flags_db = bot_settings.get("premium_flags", {})
        country_emoji_html = ""
        for num in fetched_nums:
            char_flag, iso = get_flag_and_code(num)
            display_num = f"+{num}" if not num.startswith("+") else num
            
            flag_emoji_id = "5780471598922337683" # Default Flag
            for flag_code, flag_data in flags_db.items():
                if iso == flag_data.get("iso"):
                    if "id" in flag_data: 
                        flag_emoji_id = flag_data["id"]
                        country_emoji_html = f'<tg-emoji emoji-id="{flag_emoji_id}">{flag_data["char"]}</tg-emoji>'
                    break
            
            if not country_emoji_html: country_emoji_html = char_flag
            kb.append([{"text": f"{display_num}", "icon_custom_emoji_id": flag_emoji_id, "copy_text": {"text": display_num}, "style": "success"}])
            
        # Change Number + Change Country on the same row.
        kb.append([
            {"text": "Buy New", "icon_custom_emoji_id": "5465368548702446780", "callback_data": f"c_n_{service}_{country}", "style": "danger"},
            {"text": "Change Country", "icon_custom_emoji_id": "5305517382138112561", "callback_data": f"g_s_{service}", "style": "danger"}
        ])

        # Custom inline buttons: 2 per row.
        c_btns = []
        for c_b in bot_settings["custom_messages"].get("get_number", {}).get("buttons", []):
            b_copy = c_b.copy()
            if "style" not in b_copy: b_copy["style"] = "primary"
            c_btns.append(b_copy)
        for i in range(0, len(c_btns), 2):
            kb.append(c_btns[i:i + 2])

        # OTP Group stays on its own row.
        kb.append([{"text": "OTP Group", "icon_custom_emoji_id": "5190447043545438788", "url": bot_settings["otp_link"], "style": "primary"}])
        
        text_numbers, new_number_custom_kb = render_new_number_message(country_emoji_html, country, service)
        kb.extend(new_number_custom_kb)
        # সবসময় মেসেজ ইডিট করবে (Change Number করলেও নতুন মেসেজ আসবে না)
        try:
            edit_message(chat_id, msg_id, text_numbers, reply_markup={"inline_keyboard": kb})
            user_active_sessions[chat_id] = {"msg_id": msg_id, "nums": fetched_nums}
        except:
            # যদি মেসেজ ইডিট করা সম্ভব না হয় (যেমন অনেক আগের মেসেজ), তবে নতুন মেসেজ দিবে
            msg_res = send_message(chat_id, text_numbers, reply_markup={"inline_keyboard": kb})
            if msg_res and "result" in msg_res:
                user_active_sessions[chat_id] = {"msg_id": msg_res["result"]["message_id"], "nums": fetched_nums}


# ==========================================
# Console OTP Forwarding
# ==========================================
def forward_console_otp_to_groups(number, service, message, iso=None):
    """Forward an OTP detected from Bangla/console panels to configured OTP groups."""
    try:
        if not bot_settings.get("console_otp", False):
            return
        message = str(message or "").strip()
        if not message:
            return
        otp = extract_otp_code(message)
        if not otp:
            return

        raw_num = str(number or "").strip()
        if not raw_num:
            return
        display_num = raw_num if raw_num.startswith("+") else "+" + raw_num

        # Console numbers can be incomplete, so the country calling code
        # must come from the detected country/ISO, not from the partial number.
        clean_console = ''.join(ch for ch in raw_num if ch.isdigit())
        _, detected_iso = get_flag_and_code(raw_num)
        detected_iso = str(iso or detected_iso or "XX").upper()

        # premium_flags is keyed by international calling code (e.g. 880 -> BD,
        # 382 -> ME). Reverse-lookup the calling code from the detected ISO.
        country_calling_code = None
        for calling_code, flag_data in bot_settings.get("premium_flags", {}).items():
            if str(flag_data.get("iso", "")).upper() == detected_iso:
                country_calling_code = str(calling_code).split("_")[0]
                break

        # Fallback: if ISO lookup is unavailable, use the calling code detected
        # from the number itself.
        if not country_calling_code:
            clean_for_lookup = clean_console
            for calling_code in sorted(bot_settings.get("premium_flags", {}).keys(), key=len, reverse=True):
                if clean_for_lookup.startswith(str(calling_code)):
                    country_calling_code = str(calling_code)
                    break
        country_calling_code = country_calling_code or "000"

        mask_cfg = bot_settings.get("mask_emoji", {}) if "bot_settings" in globals() else {}
        mask_id = str(mask_cfg.get("id", "") or "")
        mask_char = str(mask_cfg.get("char", "") or "")
        if mask_id and mask_char:
            console_mask = f'<tg-emoji emoji-id="{mask_id}">{mask_char}</tg-emoji>'
        else:
            console_mask = mask_char or "DXA"

        # The prefix is the country's real international calling code.
        # It is NOT generated and is NOT taken from the partial console number.
        # Example: ME -> 382, BD -> 880.
        # Console numbers may be incomplete/reused, so the 4 digits after
        # the hide marker are intentionally randomized for each displayed OTP.
        suffix = f"{random.randint(0, 9999):04d}"
        masked = f"{country_calling_code}{console_mask}{suffix}"

        app_full_name, prem_app_html = get_service_info_html(
            str(service or "Unknown"), message
        )
        flag_html = get_premium_flag_html_by_iso(detected_iso)
        lang = detect_language(message)
        # Display the detected language as its short code: #EN, #BN, #AR, etc.
        lang_code = str(lang or "#EN").upper()
        if not lang_code.startswith("#"):
            lang_code = "#" + lang_code
        if len(lang_code) > 3:
            lang_code = lang_code[:3]

        # Same interface as the real OTP group message:
        # FLAG ISO | APP NUMBER | #LANG
        display_msg = build_reference_otp_card(app_full_name, masked, detected_iso, otp, group=True, sms_text=message)

        for fw in bot_settings.get("fw_groups", []):
            try:
                kb = [[{
                    "text": str(otp),
                    "icon_custom_emoji_id": "5296369303661067030",
                    "copy_text": {"text": str(otp)},
                    "style": "primary"
                }]]
                temp_row = []
                styles = ["danger", "success", "primary"]
                for i, btn in enumerate(fw.get("buttons", [])):
                    if not btn.get("url"):
                        continue
                    b_obj = {
                        "text": btn.get("text", ""),
                        "url": btn["url"],
                        "style": styles[i % 3]
                    }
                    if btn.get("icon_custom_emoji_id"):
                        b_obj["icon_custom_emoji_id"] = btn["icon_custom_emoji_id"]
                    temp_row.append(b_obj)
                    if len(temp_row) == 2:
                        kb.append(temp_row)
                        temp_row = []
                if temp_row:
                    kb.append(temp_row)
                send_message(fw["chat_id"], display_msg, reply_markup={"inline_keyboard": kb})
            except Exception:
                pass
    except Exception:
        pass

# ==========================================
# Polling Loop
# ==========================================







def _dispatch_telegram_update(update):
    """Deduplicate Telegram updates and serialize work belonging to one chat."""
    update_id = update.get("update_id")
    if update_id is not None:
        with update_dispatch_lock:
            if update_id in processed_update_ids:
                return
            processed_update_ids.add(update_id)
            if len(processed_update_ids) > 20000:
                # Update IDs are monotonic; clearing is safe because getUpdates offset
                # has already advanced beyond the batch currently being dispatched.
                processed_update_ids.clear()
                processed_update_ids.add(update_id)

    msg = update.get("message")
    callback = update.get("callback_query")
    if msg:
        chat_id = msg.get("chat", {}).get("id")
    elif callback:
        chat_id = callback.get("message", {}).get("chat", {}).get("id")
    else:
        return
    if chat_id is None:
        return

    with update_dispatch_lock:
        chat_lock = chat_dispatch_locks.setdefault(int(chat_id), threading.RLock())
    with chat_lock:
        if msg:
            handle_message(msg)
        elif callback:
            handle_callback(callback)


def main():
    global BOT_USERNAME
    _start_payment_webhook_server()
    res = api_call("getMe")
    if res.get("ok"): BOT_USERNAME = res["result"]["username"]
    print(f"🤖 Bot is starting... @{BOT_USERNAME}")
    
    threading.Thread(target=paid_otp_poller, daemon=True).start()
    threading.Thread(target=gshop_order_poller, daemon=True).start()
    threading.Thread(target=automatic_daily_jobs, daemon=True).start()
    print("📡 Background APIs & Global SMS Listener Started!")
    
    # Bounded worker pool; updates from the same chat are serialized by dispatcher.
    executor = ThreadPoolExecutor(max_workers=64)
    
    offset = None
    while True:
        try:
            updates = api_call(f"getUpdates?timeout=50&offset={offset}")
            if updates and "result" in updates:
                for update in updates["result"]:
                    offset = update["update_id"] + 1
                    if "message" in update or "callback_query" in update:
                        executor.submit(_dispatch_telegram_update, update)
        except Exception as e:
            time.sleep(2)

if __name__ == "__main__":
    main()    




