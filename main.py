import asyncio
import logging
import re
import time
import os
import json
import base64
import hashlib
import random
from collections import defaultdict
from cryptography.fernet import Fernet
from dotenv import load_dotenv
from pyrogram import filters
from pyrogram import Client
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from pyrogram.errors import (
    FloodWait, PhoneNumberInvalid, PhoneCodeInvalid, PhoneCodeExpired, 
    PhoneCodeEmpty, SessionPasswordNeeded, PasswordHashInvalid, UserNotParticipant
)

try:
    from tgconvertor import SessionManager
    HAS_TGCONVERTOR = True
except ImportError:
    HAS_TGCONVERTOR = False

# ==========================================
# 1. الإعدادات ونظام التشفير
# ==========================================
load_dotenv()

API_ID = int(os.getenv("API_ID", 0))
API_HASH = os.getenv("API_HASH", "")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")
OWNER_ID = int(os.getenv("OWNER_ID", 0))
SECRET_KEY = os.getenv("SECRET_KEY", "DefaultInsecureKey")

DEV_USERNAME = "Y7Y2Y"
DEV_NAME = "ToMe"

COOLDOWN_SECONDS = 60
MAX_ATTEMPTS = 3
MAX_VIOLATIONS = 3

vault_key = base64.urlsafe_b64encode(hashlib.sha256(SECRET_KEY.encode()).digest())
vault = Fernet(vault_key)

# ==========================================
# 2. نظام حفظ الإعدادات والبيانات
# ==========================================
CONFIG_FILE = "admin_config.json"
USERS_FILE = "users_data.json"

DEFAULT_CONFIG = {
    "channels": [],
    "media": {"share": None, "invite": None, "dev": None, "support": None, "create": None, "admin": None, "channels": None, "notifications": None, "templates": None},
    "notifications": {
        "login": True,
        "promote": True,
        "ban": True,
        "demote": True,
        "subscribe": True
    }
}

def load_json(file, default):
    if os.path.exists(file):
        try:
            with open(file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default.copy()
    return default.copy()

def save_json(file, data):
    try:
        with open(file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        log.error(f"Error saving {file}: {e}")

if not os.path.exists(CONFIG_FILE): save_json(CONFIG_FILE, DEFAULT_CONFIG)
if not os.path.exists(USERS_FILE): save_json(USERS_FILE, {})

ADMIN_CONFIG = load_json(CONFIG_FILE, DEFAULT_CONFIG)
USERS_DATA = load_json(USERS_FILE, {})

if "notifications" not in ADMIN_CONFIG:
    ADMIN_CONFIG["notifications"] = {"login": True, "promote": True, "ban": True, "demote": True, "subscribe": True}
if "subscribe" not in ADMIN_CONFIG["notifications"]:
    ADMIN_CONFIG["notifications"]["subscribe"] = True
if "admin" not in ADMIN_CONFIG.get("media", {}):
    ADMIN_CONFIG["media"].update({"admin": None, "channels": None, "notifications": None, "templates": None})

# ==========================================
# 3. نظام الترجمة (i18n)
# ==========================================
TEXTS = {
    "ar": {
        "main_title": "<b>بوابة السورس الأحمر</b>",
        "main_desc": "مرحباً بك في النظام المركزي للتحكم واستخراج الجلسات.\nاختر القسم المناسب من الأزرار أدناه.",
        "btn_new_session": "استخراج جلسة جديدة",
        "btn_convert": "تحويل الجلسات",
        "btn_invite": "رابط الدعوة",
        "btn_share": "مشاركة البوت",
        "btn_dev": "المبرمج: {dev}",
        "btn_support": "استدعاء المطور",
        "btn_my_sessions": "جلساتي المحفوظة",
        "btn_admin": "لوحة المبرمج",
        "btn_close": "إغلاق الرسالة",
        "btn_change_lang": "Change Language to English",
        "btn_cancel_all": "إلغاء العمليات الجارية",
        "btn_profile": "ملفي الشخصي",
        "support_title": "<b>استدعاء المطور</b>",
        "support_desc": "تم إرسال طلبك إلى المطور بنجاح.\nيرجى الانتظار، سيتم الرد عليك في أقرب وقت ممكن.",
        "back": "رجوع",
        "cancel": "إلغاء والرجوع",
        "start_btn": "اضغط للبدء الآن",
        "promo_text": "<b>مرحباً بك</b> {name} <b>في بوت استخراج الجلسات.</b>\n\n⎙ <b>حماية الخصوصية:</b>\n⎙ لا يتم تخزين بياناتك.\n⎙ الجلسة ترسل مشفرة إلى رسائلك المحفوظة فقط.\n⎙ سرعة في الأداء ودقة في النتائج.\n\n<b>اضغط على الزر أدناه للبدء في استخدام البوت.</b>",
        "choose_session_type": "<b>الخطوة الأولى: اختر نوع الجلسة</b>\n\nيرجى اختيار المكتبة التي تريد استخراج الجلسة الخاصة بها:",
        "step_phone": "<b>خطوة (1/3): الهوية</b>\n\nيرجى إرسال رقم هاتفك بالصيغة الدولية:\nمثال: <b>+9647712345678</b>\n\nملاحظة: لن يتم تخزين رقمك، وسيتم حذف الرسالة فور قراءتها.",
        "step_code": "<b>خطوة (2/3): التحقق</b>\n\nأرسل كود التحقق الذي وصلك الآن (4-6 أرقام).\n<b>المحاولة:</b> {attempt}/{max}\n\nملاحظة: سيتم حذف رسالتك فور إرسالها.",
        "step_pass": "<b>خطوة (3/3): الأمان (2FA)</b>\n\nحسابك محمي بكلمة مرور. أرسلها الآن:",
        "session_success": "<b>تم استخراج الجلسة بنجاح يا</b> {name}!\n\n<b>جلستك المشفرة (Copy):</b>\n<code>{session}</code>\n\n<b>تحذير:</b> لا تشارك هذه الجلسة مع أي شخص، فهي تمنح صلاحية كاملة لحسابك.",
        "btn_copy": "نسخ الجلسة",
        "btn_check": "فحص الجلسة",
        "btn_saved_msgs": "الرسائل المحفوظة",
        "btn_back_main": "الرجوع للقائمة الرئيسية",
    },
    "en": {
        "main_title": "<b>Red Source Portal</b>",
        "main_desc": "Welcome to the central system for control and session extraction.\nChoose the appropriate section from the buttons below.",
        "btn_new_session": "Extract New Session",
        "btn_convert": "Convert Sessions",
        "btn_invite": "Invite Link",
        "btn_share": "Share Bot",
        "btn_dev": "Developer: {dev}",
        "btn_support": "Call Developer",
        "btn_my_sessions": "My Saved Sessions",
        "btn_admin": "Admin Panel",
        "btn_close": "Close Message",
        "btn_change_lang": "تغيير اللغة إلى العربية",
        "btn_cancel_all": "Cancel All Active Processes",
        "btn_profile": "My Profile",
        "support_title": "<b>Call Developer</b>",
        "support_desc": "Your request has been sent successfully.\nPlease wait, you will be replied as soon as possible.",
        "back": "Back",
        "cancel": "Cancel & Back",
        "start_btn": "Click to Start Now",
        "promo_text": "<b>Welcome</b> {name} <b>to the Session Extractor Bot.</b>\n\n⎙ <b>Privacy Protection:</b>\n⎙ Your data is not stored.\n⎙ The session is sent encrypted to your saved messages only.\n⎙ Fast performance and accurate results.\n\n<b>Click the button below to start using the bot.</b>",
        "choose_session_type": "<b>Step 1: Choose Session Type</b>\n\nPlease choose the library you want to extract the session for:",
        "step_phone": "<b>Step (1/3): Identity</b>\n\nPlease send your phone number in international format:\nExample: <b>+9647712345678</b>\n\nNote: Your number will not be stored, and the message will be deleted immediately.",
        "step_code": "<b>Step (2/3): Verification</b>\n\nSend the verification code you just received (4-6 digits).\n<b>Attempt:</b> {attempt}/{max}\n\nNote: Your message will be deleted immediately.",
        "step_pass": "<b>Step (3/3): Security (2FA)</b>\n\nYour account is protected by a password. Send it now:",
        "session_success": "<b>Session extracted successfully,</b> {name}!\n\n<b>Your Encrypted Session (Copy):</b>\n<code>{session}</code>\n\n<b>Warning:</b> Do not share this session with anyone, it grants full access to your account.",
        "btn_copy": "Copy Session",
        "btn_check": "Check Session",
        "btn_saved_msgs": "Saved Messages",
        "btn_back_main": "Back to Main Menu",
    }
}

def get_text(uid, key, **kwargs):
    lang = USERS_DATA.get(str(uid), {}).get("lang", "ar")
    text = TEXTS.get(lang, TEXTS["ar"]).get(key, "")
    return text.format(**kwargs) if kwargs else text

def get_user_lang(uid):
    return USERS_DATA.get(str(uid), {}).get("lang", "ar")

# ==========================================
# 4. نظام التسجيل والأدوات
# ==========================================
logging.basicConfig(format="%(asctime)s | %(levelname)s | %(message)s", level=logging.INFO)
log = logging.getLogger("session_bot")

PHONE_RE = re.compile(r"^\+\d{7,15}$")
CODE_RE = re.compile(r"^\d{4,6}$")

class RateLimiter:
    def __init__(self, cooldown):
        self.cooldown = cooldown
        self._last = {}
        self._active = set()
        self._violations = defaultdict(list)
        self._total_sessions = 0
        self.banned = {}

    def is_rate_limited(self, uid):
        now = time.time()
        if now - self._last.get(uid, 0) < self.cooldown: return True
        self._last[uid] = now
        return False

    def acquire(self, uid):
        if uid in self._active: return False
        self._active.add(uid)
        return True

    def release(self, uid): self._active.discard(uid)

    def record_violation(self, uid):
        now = time.time()
        window = [t for t in self._violations[uid] if now - t < 3600]
        window.append(now)
        self._violations[uid] = window
        if len(window) >= MAX_VIOLATIONS:
            self.banned[uid] = now + 3600

    def is_banned(self, uid):
        if uid in self.banned:
            if time.time() > self.banned[uid]:
                del self.banned[uid]
                return False
            return True
        return False

rate_limiter = RateLimiter(COOLDOWN_SECONDS)

_waiting_states = {}
_active_messages = {}

def update_user_stats(uid, name, username):
    str_uid = str(uid)
    if str_uid not in USERS_DATA:
        USERS_DATA[str_uid] = {
            "joins": 0, "bans": 0, "subs": 0, "name": name, "username": username, 
            "sessions": [], "lang": "ar", "points": 0, "invited_by": None,
            "last_section": "main"
        }
    USERS_DATA[str_uid]["name"] = name
    USERS_DATA[str_uid]["username"] = username
    save_json(USERS_FILE, USERS_DATA)

def add_points(uid, amount):
    str_uid = str(uid)
    if str_uid in USERS_DATA:
        USERS_DATA[str_uid]["points"] = USERS_DATA[str_uid].get("points", 0) + amount
        save_json(USERS_FILE, USERS_DATA)

# ==========================================
# 5. إعداد البوت والدوال المساعدة
# ==========================================
app = Client("BotService", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN, in_memory=True)
BOT_USERNAME = ""

def bold(text): return f"<b>{text}</b>"
def mention(user): return f"<a href='tg://user?id={user.id}'><b>{user.first_name}</b></a>"

async def safe_delete(message):
    if message:
        try: await message.delete()
        except: pass

async def send_new_menu(chat_id, text, kb, media_key=None):
    if chat_id is None: return None
    file_id = ADMIN_CONFIG.get("media", {}).get(media_key) if media_key else None
    if file_id:
        try:
            return await app.send_photo(chat_id=chat_id, photo=file_id, caption=text, reply_markup=kb)
        except:
            try:
                return await app.send_video(chat_id=chat_id, video=file_id, caption=text, reply_markup=kb)
            except: pass
    return await app.send_message(chat_id=chat_id, text=text, reply_markup=kb)

async def replace_menu(chat_id, old_message, text, kb, media_key=None):
    final_media_key = media_key
    if not final_media_key and old_message and (old_message.photo or old_message.video):
        final_media_key = "create"

    await safe_delete(old_message)
    if chat_id in _active_messages:
        await safe_delete(_active_messages[chat_id])
        del _active_messages[chat_id]
    await asyncio.sleep(0.2)
    
    return await send_new_menu(chat_id, text, kb, media_key=final_media_key)

# ==========================================
# 6. لوحات الكيبورد الفخمة
# ==========================================
def get_welcome_keyboard(uid):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(get_text(uid, "start_btn"), callback_data="start_now")],
        [InlineKeyboardButton(get_text(uid, "btn_cancel_all"), callback_data="reset_all_processes")]
    ])

def get_main_keyboard(user_id):
    share_url = f"https://t.me/share/url?url=https://t.me/{BOT_USERNAME}&text=Check+this+bot"
    kb = [
        [InlineKeyboardButton(get_text(user_id, "btn_new_session"), callback_data="create_session")],
        [InlineKeyboardButton(get_text(user_id, "btn_convert"), callback_data="convert_session_menu")],
        [InlineKeyboardButton(get_text(user_id, "btn_profile"), callback_data="my_profile")],
        [InlineKeyboardButton(get_text(user_id, "btn_invite"), callback_data="invite"), InlineKeyboardButton(get_text(user_id, "btn_share"), url=share_url)],
        [InlineKeyboardButton(get_text(user_id, "btn_dev", dev=DEV_NAME), url=f"https://t.me/{DEV_USERNAME}"), InlineKeyboardButton(get_text(user_id, "btn_support"), callback_data="support")],
        [InlineKeyboardButton(get_text(user_id, "btn_my_sessions"), callback_data="my_sessions")],
        [InlineKeyboardButton(get_text(user_id, "btn_change_lang"), callback_data="switch_lang")]
    ]
    if user_id == OWNER_ID: 
        kb.append([InlineKeyboardButton(get_text(user_id, "btn_admin"), callback_data="open_admin_panel")])
    kb.append([InlineKeyboardButton(get_text(user_id, "btn_close"), callback_data="close")])
    return InlineKeyboardMarkup(kb)

def get_cancel_keyboard(uid): 
    return InlineKeyboardMarkup([[InlineKeyboardButton(get_text(uid, "cancel"), callback_data="cancel_process")]])

def get_lib_keyboard(uid):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Pyrogram", callback_data="lib_pyrogram")],
        [InlineKeyboardButton("Telethon", callback_data="lib_telethon")],
        [InlineKeyboardButton(get_text(uid, "back"), callback_data="section_tools")]
    ])

def get_convert_keyboard(uid):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Tdata", callback_data="conv_tdata")],
        [InlineKeyboardButton("LiveProto", callback_data="conv_liveproto")],
        [InlineKeyboardButton("MadelineProto", callback_data="conv_madeline")],
        [InlineKeyboardButton(get_text(uid, "back"), callback_data="section_tools")]
    ])

def get_success_keyboard(uid):
    share_url = f"https://t.me/share/url?url=https://t.me/{BOT_USERNAME}&text=Check+this+bot"
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(get_text(uid, "btn_copy"), callback_data="copy_session")],
        [InlineKeyboardButton(get_text(uid, "btn_check"), callback_data="check_session_validity")],
        [InlineKeyboardButton(get_text(uid, "btn_share"), url=share_url), InlineKeyboardButton(get_text(uid, "btn_saved_msgs"), url="tg://me")],
        [InlineKeyboardButton(get_text(uid, "btn_back_main"), callback_data="back_main")]
    ])

def get_admin_panel_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("الإحصائيات العامة", callback_data="admin_stats")],
        [InlineKeyboardButton("الإذاعة للمستخدمين", callback_data="admin_broadcast")],
        [InlineKeyboardButton("إدارة المحظورين", callback_data="admin_bans")],
        [InlineKeyboardButton("إعدادات الاشتراك الإجباري", callback_data="admin_channels")],
        [InlineKeyboardButton("إعدادات تعيين الوسائط", callback_data="admin_templates")],
        [InlineKeyboardButton("إعدادات الإشعارات", callback_data="admin_notifications")],
        [InlineKeyboardButton("رجوع", callback_data="back_main")]
    ])

def get_broadcast_types_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("إذاعة بالتحويل", callback_data="bc_type_forward")],
        [InlineKeyboardButton("إذاعة للخاص", callback_data="bc_type_private")],
        [InlineKeyboardButton("إذاعة للمجموعات", callback_data="bc_type_groups")],
        [InlineKeyboardButton("إذاعة للقنوات", callback_data="bc_type_channels")],
        [InlineKeyboardButton("إذاعة للكل", callback_data="bc_type_all")],
        [InlineKeyboardButton("رجوع", callback_data="open_admin_panel")]
    ])

def get_broadcast_action_keyboard(uid):
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("تغيير الإذاعة", callback_data="admin_broadcast")],
        [InlineKeyboardButton("رجوع", callback_data="open_admin_panel")]
    ])

def get_channels_keyboard():
    channels = ADMIN_CONFIG.get("channels", [])
    kb = []
    for i in range(5):
        if i < len(channels): kb.append([InlineKeyboardButton(f"قناة {i+1} (إدارة)", callback_data=f"admin_ch_{i}")])
        else: kb.append([InlineKeyboardButton(f"تعيين قناة {i+1}", callback_data=f"admin_add_ch_{i}")])
    kb.append([InlineKeyboardButton("رجوع", callback_data="open_admin_panel")])
    return InlineKeyboardMarkup(kb)

def get_notifications_keyboard():
    notifs = ADMIN_CONFIG.get("notifications", {})
    def status(k): return "مفعل" if notifs.get(k, True) else "معطل"
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"إشعارات الدخول [{status('login')}]", callback_data="notif_manage_login")],
        [InlineKeyboardButton(f"إشعارات إضافة البوت [{status('promote')}]", callback_data="notif_manage_promote")],
        [InlineKeyboardButton(f"إشعارات حظر البوت [{status('ban')}]", callback_data="notif_manage_ban")],
        [InlineKeyboardButton(f"إشعارات إزالة البوت [{status('demote')}]", callback_data="notif_manage_demote")],
        [InlineKeyboardButton(f"إشعارات الاشتراك [{status('subscribe')}]", callback_data="notif_manage_subscribe")],
        [InlineKeyboardButton("رجوع", callback_data="open_admin_panel")]
    ])

def get_single_notif_keyboard(key):
    notifs = ADMIN_CONFIG.get("notifications", {})
    is_on = notifs.get(key, True)
    kb = []
    if is_on:
        kb.append([InlineKeyboardButton("تعطيل الإشعارات", callback_data=f"notif_off_{key}")])
    else:
        kb.append([InlineKeyboardButton("تفعيل الإشعارات", callback_data=f"notif_on_{key}")])
    kb.append([InlineKeyboardButton("رجوع", callback_data="admin_notifications")])
    return InlineKeyboardMarkup(kb)

def get_templates_keyboard():
    media = ADMIN_CONFIG.get("media", {})
    def status(key): 
        return " (مضاف)" if media.get(key) else " (فارغ)"
    
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"كليشة الترحيب{status('create')}", callback_data="tpl_manage_create")],
        [InlineKeyboardButton(f"كليشة لوحة المبرمج{status('admin')}", callback_data="tpl_manage_admin")],
        [InlineKeyboardButton(f"كليشة إدارة القنوات{status('channels')}", callback_data="tpl_manage_channels")],
        [InlineKeyboardButton(f"كليشة الإشعارات{status('notifications')}", callback_data="tpl_manage_notifications")],
        [InlineKeyboardButton(f"كليشة القوائم الفرعية{status('templates')}", callback_data="tpl_manage_templates")],
        [InlineKeyboardButton("رجوع", callback_data="open_admin_panel")]
    ])

def get_single_template_keyboard(media_key):
    has_media = ADMIN_CONFIG.get("media", {}).get(media_key) is not None
    kb = [
        [InlineKeyboardButton("تعيين صورة 🖼️", callback_data=f"set_tpl_img_{media_key}")],
        [InlineKeyboardButton("تعيين فيديو 🎬", callback_data=f"set_tpl_vid_{media_key}")]
    ]
    if has_media:
        kb.append([InlineKeyboardButton("حذف الوسائط الحالية 🗑️", callback_data=f"delete_tpl_{media_key}")])
    kb.append([InlineKeyboardButton("رجوع", callback_data="admin_templates")])
    return InlineKeyboardMarkup(kb)
  # ==========================================
# 7. الإشعارات والتحقق والأزرار الذكية للاسم
# ==========================================
async def send_notification(notif_type, user, chat=None):
    if not ADMIN_CONFIG.get("notifications", {}).get(notif_type, True):
        return
        
    str_uid = str(user.id)
    key = f"notif_{notif_type}_count"
    
    if str_uid in USERS_DATA:
        USERS_DATA[str_uid][key] = USERS_DATA[str_uid].get(key, 0) + 1
        count = USERS_DATA[str_uid][key]
        save_json(USERS_FILE, USERS_DATA)
    else:
        count = 1
        
    titles = {
        "login": "إشعار دخول جديد",
        "promote": "إشعار إضافة البوت مشرفاً",
        "ban": "إشعار حظر البوت",
        "demote": "إشعار إزالة البوت",
        "subscribe": "إشعار اشتراك جديد"
    }
    title = titles.get(notif_type, "إشعار جديد")
    
    chat_info_str = ""
    if chat:
        chat_info_str = f"\n<b>القناة / المجموعة:</b> {chat.title} (<code>{chat.id}</code>)"

    text = (
        f"<b>{title}</b>\n"
        f"<b>━━━━━━━━━━━━━━━━━━━━</b>\n\n"
        f"<b>المستخدم:</b> {mention(user)}\n"
        f"<b>المعرف:</b> @{user.username if user.username else 'لا يوجد'}\n"
        f"<b>الآيدي:</b> <code>{user.id}</code>"
        f"{chat_info_str}\n"
        f"<b>الإجمالي:</b> <code>{count}</code>\n\n"
        f"<b>━━━━━━━━━━━━━━━━━━━━</b>"
    )
    
    user_btn_label = f"👤 مراسلة {user.first_name}" if user and user.first_name else "👤 مراسلة المستخدم"
    kb = InlineKeyboardMarkup([
        [InlineKeyboardButton(user_btn_label, url=f"tg://user?id={user.id}")],
        [InlineKeyboardButton("🔙 رجوع لوحة المبرمج", callback_data="open_admin_panel")]
    ])
    media_key = "notifications" if ADMIN_CONFIG.get("media", {}).get("notifications") else None
    
    await send_new_menu(OWNER_ID, text, kb, media_key=media_key)

@app.on_chat_member_updated()
async def handle_bot_chat_member_updated(_, update):
    try:
        bot_user = await app.get_me()
        if update.new_chat_member and update.new_chat_member.user.id == bot_user.id:
            chat = update.chat
            user = update.from_user or update.new_chat_member.user
            
            old_status = str(update.old_chat_member.status).lower() if update.old_chat_member else ""
            new_status = str(update.new_chat_member.status).lower() if update.new_chat_member else ""

            if any(s in new_status for s in ["administrator", "creator", "owner", "admin"]) and not any(s in old_status for s in ["administrator", "creator", "owner", "admin"]):
                await send_notification("promote", user, chat)
                
            elif "kicked" in new_status or "banned" in new_status:
                await send_notification("ban", user, chat)

            elif any(s in new_status for s in ["left", "restricted", "member", "normal"]) and any(s in old_status for s in ["administrator", "creator", "owner", "admin"]):
                await send_notification("demote", user, chat)
                
    except Exception as e:
        log.error(f"Error in chat_member_updated: {e}")

@app.on_message(filters.private & filters.service)
async def handle_private_service(_, message: Message):
    try:
        if message.service:
            user = message.from_user
            if user:
                await send_notification("ban", user)
    except Exception:
        pass

async def check_subscription(client, user_id):
    channels = ADMIN_CONFIG.get("channels", [])
    if not channels: return True 
    for ch in channels:
        try:
            member = await client.get_chat_member(ch, user_id)
            if member.status in ["left", "kicked"]: return False
        except UserNotParticipant: return False
        except: pass 
    return True

# ==========================================
# 8. منطق إنشاء الجلسة
# ==========================================
async def create_session(user_id, lib_type, connect_msg):
    user_client = Client(f"tmp_{user_id}", API_ID, API_HASH, in_memory=True)
    try:
        await user_client.connect()
        await safe_delete(connect_msg)
        
        prompt_phone = await app.send_message(user_id, get_text(user_id, "step_phone"), reply_markup=get_cancel_keyboard(user_id))
        _active_messages[user_id] = prompt_phone
        _waiting_states[user_id] = {"type": "phone", "client": user_client}
        return
    except Exception as e:
        await safe_delete(connect_msg)
        await user_client.disconnect()
        raise e

async def finalize_session(uid, user_client):
    if uid in _waiting_states: del _waiting_states[uid]
    await safe_delete(_active_messages.get(uid))
    
    me = await user_client.get_me()
    plain_session = await user_client.export_session_string()
    encrypted_session = vault.encrypt(plain_session.encode()).decode()
    await user_client.disconnect()
    
    user_data = USERS_DATA.get(str(uid), {})
    if "sessions" not in user_data: user_data["sessions"] = []
    user_data["sessions"].append(encrypted_session)
    USERS_DATA[str(uid)] = user_data
    save_json(USERS_FILE, USERS_DATA)
    rate_limiter._total_sessions += 1
    
    success_text = get_text(uid, "session_success", name=me.first_name, session=encrypted_session)
    await app.send_message(uid, success_text, reply_markup=get_success_keyboard(uid))

# ==========================================
# 9. الأوامر الأساسية والرسائل النصية
# ==========================================
@app.on_message(filters.command("start") & filters.private)
async def start_cmd(_, msg):
    global BOT_USERNAME
    uid = msg.from_user.id
    await safe_delete(msg)
    
    if rate_limiter.is_banned(uid):
        return await app.send_message(uid, bold("أنت محظور مؤقتاً. حاول لاحقاً."))

    if not BOT_USERNAME:
        me = await app.get_me()
        BOT_USERNAME = me.username

    if len(msg.command) > 1 and msg.command[1].startswith("ref_"):
        referrer_id = msg.command[1].replace("ref_", "")
        if referrer_id != str(uid) and str(uid) not in USERS_DATA:
            add_points(referrer_id, 10)
            try:
                await app.send_message(int(referrer_id), bold("تمت إضافة 10 نقاط إلى رصيدك لدعوة مستخدم جديد."))
            except: pass
            if str(uid) not in USERS_DATA: USERS_DATA[str(uid)] = {}
            USERS_DATA[str(uid)]["invited_by"] = referrer_id
            save_json(USERS_FILE, USERS_DATA)

    # التحقق من الاشتراك الإجباري وجلب أسماء القنوات الحقيقية
    if not await check_subscription(app, uid):
        channels = ADMIN_CONFIG.get("channels", [])
        kb = []
        for ch in channels:
            try:
                # جلب معلومات القناة لجلب اسمها الحقيقي
                chat_info = await app.get_chat(ch)
                real_name = chat_info.title
            except Exception:
                real_name = ch # في حال فشل الجلب نعرض المعرف
                
            # إزالة أي كلمة "انضم إلى" وعرض الاسم فقط
            kb.append([InlineKeyboardButton(real_name, url=f"https://t.me/{ch.replace('@', '')}")])
            
        kb.append([InlineKeyboardButton("تم الاشتراك، تحقق", callback_data="check_join")])
        return await app.send_message(uid, bold("عذراً، يجب عليك الاشتراك في القنوات التالية أولاً:"), reply_markup=InlineKeyboardMarkup(kb))

    is_new_user = str(uid) not in USERS_DATA
    
    if is_new_user:
        update_user_stats(uid, msg.from_user.first_name, msg.from_user.username)
        USERS_DATA[str(uid)]["joins"] = 1
        save_json(USERS_FILE, USERS_DATA)
        await send_notification("login", msg.from_user)
    else:
        USERS_DATA[str(uid)]["name"] = msg.from_user.first_name
        USERS_DATA[str(uid)]["username"] = msg.from_user.username
        save_json(USERS_FILE, USERS_DATA)
    
    welcome_text = get_text(uid, "promo_text", name=mention(msg.from_user))
    await app.send_message(uid, welcome_text, reply_markup=get_welcome_keyboard(uid))

@app.on_message(filters.text & filters.private & ~filters.command(["start"]))
async def handle_text(_, msg):
    uid = msg.from_user.id
    text = msg.text.strip()
    await safe_delete(msg)
    
    if uid not in _waiting_states:
        return
        
    state = _waiting_states[uid]
    step = state.get("type")
    
    if step == "phone":
        if not PHONE_RE.match(text):
            return await app.send_message(uid, bold("الرقم غير صحيح. يرجى إرساله بالصيغة الدولية (+964...)، أو اضغط إلغاء."), reply_markup=get_cancel_keyboard(uid))
        
        client = state["client"]
        await safe_delete(_active_messages.get(uid))
        try:
            sent = await client.send_code(text)
            _waiting_states[uid] = {"type": "code", "client": client, "phone": text, "hash": sent.phone_code_hash, "attempt": 1}
            _active_messages[uid] = await app.send_message(uid, get_text(uid, "step_code", attempt=1, max=MAX_ATTEMPTS), reply_markup=get_cancel_keyboard(uid))
        except FloodWait as e:
            return await app.send_message(uid, bold(f"الرجاء الانتظار {e.value} ثانية."), reply_markup=get_cancel_keyboard(uid))
        except Exception as e:
            return await app.send_message(uid, bold(f"حدث خطأ: {e}"), reply_markup=get_cancel_keyboard(uid))
            
    elif step == "code":
        if not CODE_RE.match(text):
            return await app.send_message(uid, bold("الكود غير صحيح."), reply_markup=get_cancel_keyboard(uid))
            
        client = state["client"]
        phone = state["phone"]
        code_hash = state["hash"]
        attempt = state["attempt"]
        
        try:
            await client.sign_in(phone, code_hash, text)
            await finalize_session(uid, client)
        except SessionPasswordNeeded:
            _waiting_states[uid] = {"type": "password", "client": client}
            await safe_delete(_active_messages.get(uid))
            _active_messages[uid] = await app.send_message(uid, get_text(uid, "step_pass"), reply_markup=get_cancel_keyboard(uid))
        except (PhoneCodeInvalid, PhoneCodeEmpty):
            attempt += 1
            if attempt > MAX_ATTEMPTS:
                del _waiting_states[uid]
                await client.disconnect()
                return await app.send_message(uid, bold("تم استنفاذ المحاولات."), reply_markup=get_main_keyboard(uid))
            
            _waiting_states[uid]["attempt"] = attempt
            await safe_delete(_active_messages.get(uid))
            _active_messages[uid] = await app.send_message(uid, get_text(uid, "step_code", attempt=attempt, max=MAX_ATTEMPTS), reply_markup=get_cancel_keyboard(uid))
        except Exception as e:
            del _waiting_states[uid]
            await client.disconnect()
            await app.send_message(uid, bold(f"حدث خطأ: {e}"), reply_markup=get_main_keyboard(uid))
            
    elif step == "password":
        client = state["client"]
        try:
            await client.check_password(text)
            await finalize_session(uid, client)
        except PasswordHashInvalid:
            await app.send_message(uid, bold("كلمة المرور خاطئة. حاول مجدداً أو اضغط إلغاء."), reply_markup=get_cancel_keyboard(uid))
        except Exception as e:
            del _waiting_states[uid]
            await client.disconnect()
            await app.send_message(uid, bold(f"حدث خطأ: {e}"), reply_markup=get_main_keyboard(uid))

    elif step == "add_channel":
        channel = text
        if not channel.startswith("@") and not channel.startswith("-100"):
            channel = "@" + channel
        idx = state["idx"]
        msg_to_del = state["msg"]
        
        try:
            chat_info = await app.get_chat(channel)
            bot_member = await app.get_chat_member(channel, (await app.get_me()).id)
            
            bot_status = str(bot_member.status).lower() if bot_member and bot_member.status else ""
            has_privileges = hasattr(bot_member, "privileges") and bot_member.privileges is not None
            is_admin = any(s in bot_status for s in ["administrator", "creator", "owner", "admin"]) or has_privileges
            
            if not is_admin:
                error_kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 رجوع إلى إدارة القنوات", callback_data="admin_channels")]])
                await replace_menu(uid, msg_to_del, bold("❌ فشل: البوت ليس مشرفاً في هذه القناة.\nيرجى منح البوت صلاحية الإشراف ثم إعادة المحاولة."), error_kb, media_key="channels")
                if uid in _waiting_states: del _waiting_states[uid]
                return
        except Exception as e:
            error_kb = InlineKeyboardMarkup([[InlineKeyboardButton("🔙 رجوع إلى إدارة القنوات", callback_data="admin_channels")]])
            await replace_menu(uid, msg_to_del, bold(f"❌ فشل: لم يتم العثور على القناة أو البوت ليس فيها.\nالخطأ: {e}"), error_kb, media_key="channels")
            if uid in _waiting_states: del _waiting_states[uid]
            return

        real_name = chat_info.title if chat_info and chat_info.title else "غير معروف"
            
        channels = ADMIN_CONFIG.get("channels", [])
        if len(channels) > idx: channels[idx] = channel
        else: channels.append(channel)
        ADMIN_CONFIG["channels"] = channels
        save_json(CONFIG_FILE, ADMIN_CONFIG)
        
        if uid in _waiting_states: del _waiting_states[uid]
        
        success_text = f"<b>📢 تم إضافة وتعيين قناة الاشتراك الإجباري بنجاح!</b>\n\n<b>اسم القناة:</b> {real_name}\n<b>المعرف:</b> {channel}\n<b>بواسطة:</b> {mention(msg.from_user)}"
        ch_url = f"https://t.me/{channel.replace('@', '')}" if channel.startswith('@') else "https://t.me/"
        success_kb = InlineKeyboardMarkup([
            [InlineKeyboardButton(f"📢 {real_name}", url=ch_url)],
            [InlineKeyboardButton("🔙 رجوع إلى إدارة القنوات", callback_data="admin_channels")]
        ])
        await replace_menu(uid, msg_to_del, success_text, success_kb, media_key="channels")

@app.on_message((filters.photo | filters.video) & filters.private)
async def handle_media(_, msg):
    uid = msg.from_user.id
    if uid not in _waiting_states:
        return
        
    state = _waiting_states[uid]
    if state.get("type") != "set_tpl":
        return
        
    key = state["key"]
    msg_to_del = state["msg"]
    
    file_id = msg.photo.file_id if msg.photo else msg.video.file_id
    ADMIN_CONFIG["media"][key] = file_id
    save_json(CONFIG_FILE, ADMIN_CONFIG)
    
    await safe_delete(msg)
    if uid in _waiting_states: del _waiting_states[uid]
    
    success_text = f"<b>✅ تم تعيين الوسائط بنجاح للقسم: {key}</b>"
    await replace_menu(uid, msg_to_del, success_text, get_single_template_keyboard(key), media_key="templates")

# ==========================================
# 10. معالج الأزرار
# ==========================================
@app.on_callback_query()
async def on_cb(_, cb):
    uid = cb.from_user.id
    data = cb.data
    lang = get_user_lang(uid)

    if rate_limiter.is_banned(uid):
        return await cb.answer("أنت محظور مؤقتاً. حاول لاحقاً.", show_alert=True)

    try:
        # معالج زر التحقق من الاشتراك وإرسال إشعار بالاشتراك
        if data == "check_join":
            if await check_subscription(app, uid):
                # إرسال إشعار الاشتراك للمالك
                await send_notification("subscribe", cb.from_user)
                
                await cb.answer("تم التحقق بنجاح")
                welcome_text = get_text(uid, "promo_text", name=mention(cb.from_user))
                await replace_menu(uid, cb.message, welcome_text, get_welcome_keyboard(uid), media_key="create")
            else:
                await cb.answer("لم تشترك في جميع القنوات بعد", show_alert=True)
            return

        if data in ["cancel_process", "reset_all_processes", "back_main", "section_tools"]:
            if uid in _waiting_states:
                client = _waiting_states[uid].get("client")
                if client:
                    try: await client.disconnect()
                    except: pass
                del _waiting_states[uid]
            rate_limiter.release(uid)

        if data == "reset_all_processes":
            await cb.answer("تم إلغاء جميع العمليات")
            USERS_DATA.setdefault(str(uid), {})["last_section"] = "main"
            save_json(USERS_FILE, USERS_DATA)
            welcome_text = get_text(uid, "promo_text", name=mention(cb.from_user))
            await replace_menu(uid, cb.message, welcome_text, get_welcome_keyboard(uid), media_key="create")
            return

        if data == "cancel_process":
            await cb.answer("تم إلغاء العملية")
            section = USERS_DATA.get(str(uid), {}).get("last_section", "main")
            
            if section == "admin":
                admin_text = f"{bold('لوحة المبرمج')}\n\n1. {bold('مرحباً بك أيها المالك.')}\n2. {bold('هذه لوحة التحكم المركزية للنظام.')}\n3. {bold('اختر الإجراء المناسب من الأزرار أدناه.')}"
                await replace_menu(uid, cb.message, admin_text, get_admin_panel_keyboard(), media_key="admin")
            elif section == "channels":
                channels_text = f"{bold('إدارة قنوات الاشتراك الإجباري')}\n\n1. {bold('يمكنك إدارة قنوات الاشتراك الإجباري هنا.')}\n2. {bold('الحد الأقصى هو 5 قنوات.')}\n3. {bold('اختر القناة للإدارة أو أضف قناة جديدة.')}"
                await replace_menu(uid, cb.message, channels_text, get_channels_keyboard(), media_key="channels")
            elif section == "templates":
                text = f"{bold('إعدادات تعيين الوسائط')}\n\n1. {bold('يمكنك هنا تعيين الصور والفيديوهات التي تظهر مع الأقسام.')}\n2. {bold('اختر القسم الذي تريد تعيين وسائط له.')}"
                await replace_menu(uid, cb.message, text, get_templates_keyboard(), media_key="templates")
            elif section == "notifications":
                text = f"{bold('إعدادات الإشعارات')}\n\n1. {bold('تحكم في الإشعارات التي تصلك.')}\n2. {bold('اختر القسم لتعديل حالته.')}"
                await replace_menu(uid, cb.message, text, get_notifications_keyboard(), media_key="notifications")
            elif section == "broadcast":
                text = f"{bold('نظام الإذاعة')}\n\n1. {bold('اختر نوع الإذاعة المناسب من الأزرار أدناه.')}\n2. {bold('سيتم عرض إحصائيات فورية بعد الإرسال.')}"
                await replace_menu(uid, cb.message, text, get_broadcast_types_keyboard(), media_key="admin")
            elif section == "tools":
                text = get_text(uid, "choose_session_type")
                await replace_menu(uid, cb.message, text, get_lib_keyboard(uid), media_key="create")
            else:
                welcome_text = f"{get_text(uid, 'main_title')}\n\n{get_text(uid, 'main_desc')}"
                await replace_menu(uid, cb.message, welcome_text, get_main_keyboard(uid), media_key="create")
            return

        if data == "switch_lang":
            user_data = USERS_DATA.get(str(uid), {})
            new_lang = "en" if user_data.get("lang", "ar") == "ar" else "ar"
            user_data["lang"] = new_lang
            USERS_DATA[str(uid)] = user_data
            save_json(USERS_FILE, USERS_DATA)
            await cb.answer("تم تغيير اللغة")
            welcome_text = f"{get_text(uid, 'main_title')}\n\n{get_text(uid, 'main_desc')}"
            await replace_menu(uid, cb.message, welcome_text, get_main_keyboard(uid), media_key="create")
            return

        if data == "start_now":
            await cb.answer()
            text = f"{get_text(uid, 'main_title')}\n\n{get_text(uid, 'main_desc')}"
            await replace_menu(uid, cb.message, text, get_main_keyboard(uid), media_key="create")
            return

        if data == "close":
            await cb.answer()
            await safe_delete(cb.message)
            return

        if data == "my_profile":
            await cb.answer()
            user_data = USERS_DATA.get(str(uid), {})
            sessions_count = len(user_data.get("sessions", []))
            points = user_data.get("points", 0)
            joins_count = user_data.get("joins", 0)
            profile_text = f"{bold('ملفي الشخصي')}\n\n1. {bold('الاسم:')} {cb.from_user.first_name}\n2. {bold('عدد الجلسات:')} {sessions_count}\n3. {bold('رصيد النقاط:')} {points}\n4. {bold('مرات الدخول:')} {joins_count}\n\n{bold('استمر في دعوة أصدقائك لجمع المزيد من النقاط.')}"
            await replace_menu(uid, cb.message, profile_text, InlineKeyboardMarkup([[InlineKeyboardButton(get_text(uid, "back"), callback_data="back_main")]]), media_key="create")
            return

        if data == "invite":
            await cb.answer()
            bot_me = await app.get_me()
            invite_link = f"https://t.me/{bot_me.username}?start=ref_{uid}"
            invite_text = f"{bold('رابط دعوة البوت')}\n\n1. {bold('هذا هو الرابط المخصص للدعوة:')}\n2. {invite_link}\n3. {bold('يمكنك مشاركته مع أصدقائك.')}\n4. {bold('ستحصل على 10 نقاط لكل صديق ينضم عبر رابطك.')}"
            await replace_menu(uid, cb.message, invite_text, InlineKeyboardMarkup([[InlineKeyboardButton(get_text(uid, "back"), callback_data="back_main")]]), media_key="create")
            return

        if data == "support":
            await cb.answer("تم إرسال طلبك للمطور")
            support_text = f"{get_text(uid, 'support_title')}\n\n{get_text(uid, 'support_desc')}"
            await replace_menu(uid, cb.message, support_text, InlineKeyboardMarkup([[InlineKeyboardButton(get_text(uid, "back"), callback_data="back_main")]]), media_key="create")
            admin_text = f"{bold('طلب دعم جديد')}\n\n{bold('المستخدم:')} {mention(cb.from_user)}\n{bold('الآيدي:')} {uid}\n{bold('المعرف:')} @{cb.from_user.username if cb.from_user.username else 'لا يوجد'}\n\n{bold('يرجى التواصل معه.')}"
            
            user_btn_label = f"👤 مراسلة {cb.from_user.first_name}"
            await send_new_menu(OWNER_ID, admin_text, InlineKeyboardMarkup([[InlineKeyboardButton(user_btn_label, url=f"tg://user?id={uid}")]]))
            return

        if data == "copy_session":
            user_data = USERS_DATA.get(str(uid), {})
            sessions = user_data.get("sessions", [])
            if not sessions:
                return await cb.answer("لا توجد جلسة لنسخها.", show_alert=True)
            
            captcha_code = random.randint(1000, 9999)
            USERS_DATA[str(uid)]["copy_captcha"] = captcha_code
            save_json(USERS_FILE, USERS_DATA)
            
            await cb.answer()
            captcha_text = f"{bold('نظام نسخ الجلسة')}\n\n1. {bold('لأسباب أمنية، يرجى إرسال الرمز التالي للتأكيد:')}\n2. <code>{captcha_code}</code>\n3. {bold('بمجرد إرسالك للرمز، سيتم إرسال جلستك النصية للنسخ.')}"
            msg = await replace_menu(uid, cb.message, captcha_text, get_cancel_keyboard(uid), media_key="create")
            
            _waiting_states[uid] = {"type": "captcha", "code": captcha_code, "msg": msg}
            return

        if data == "convert_session_menu":
            if not HAS_TGCONVERTOR:
                return await cb.answer("مكتبة التحويل غير مثبتة على السيرفر.", show_alert=True)
            await cb.answer()
            USERS_DATA.setdefault(str(uid), {})["last_section"] = "convert"
            save_json(USERS_FILE, USERS_DATA)
            text = f"{bold('تحويل الجلسات')}\n\n1. {bold('اختر الصيغة التي تريد تحويل جلستك إليها:')}\n2. Tdata (تيليجرام ديسكتوب)\n3. LiveProto\n4. MadelineProto"
            await replace_menu(uid, cb.message, text, get_convert_keyboard(uid), media_key="create")
            return

        if data.startswith("conv_"):
            if not HAS_TGCONVERTOR:
                return await cb.answer("مكتبة التحويل غير مثبتة على السيرفر.", show_alert=True)
            
            conv_type = data.replace("conv_", "")
            user_data = USERS_DATA.get(str(uid), {})
            sessions = user_data.get("sessions", [])
            if not sessions:
                return await cb.answer("لا توجد جلسة محفوظة لتحويلها.", show_alert=True)
            
            await cb.answer("جاري التحويل...")
            msg = await replace_menu(uid, cb.message, bold("جاري تحويل الجلسة، يرجى الانتظار..."), None, media_key="create")
            
            session_str = sessions[-1]
            try:
                decrypted = vault.decrypt(session_str.encode()).decode()
                manager = SessionManager.from_pyrogram_string(decrypted)
                
                if conv_type == "tdata":
                    result_text = "تم تجهيز الجلسة لـ Tdata (يتطلب استخراج الملفات)."
                elif conv_type == "liveproto":
                    live_str = manager.to_liveproto_string()
                    result_text = f"{bold('جلسة LiveProto:')}\n\n<code>{live_str}</code>"
                elif conv_type == "madeline":
                    madeline_str = manager.to_madeline_string()
                    result_text = f"{bold('جلسة MadelineProto:')}\n\n<code>{madeline_str}</code>"
                else:
                    result_text = "صيغة غير مدعومة."
                    
                await replace_menu(uid, msg, result_text, InlineKeyboardMarkup([[InlineKeyboardButton(get_text(uid, "back"), callback_data="convert_session_menu")]]), media_key="create")
            except Exception as e:
                await replace_menu(uid, msg, bold(f"حدث خطأ أثناء التحويل: {e}"), InlineKeyboardMarkup([[InlineKeyboardButton(get_text(uid, "back"), callback_data="convert_session_menu")]]), media_key="create")
            return

        if data == "my_sessions":
            await cb.answer()
            user_data = USERS_DATA.get(str(uid), {})
            sessions = user_data.get("sessions", [])
            if not sessions:
                return await cb.answer("لا توجد جلسات محفوظة.", show_alert=True)
            text = f"{bold('جلساتك المحفوظة:')}\n\n"
            for i, s in enumerate(sessions[-5:]):
                text += f"{bold(f'جلسة {i+1}:')} {s[:20]}...\n"
            await replace_menu(uid, cb.message, text, InlineKeyboardMarkup([[InlineKeyboardButton(get_text(uid, "back"), callback_data="back_main")]]), media_key="create")
            return

        if data == "check_session_validity":
            user_data = USERS_DATA.get(str(uid), {})
            sessions = user_data.get("sessions", [])
            if not sessions:
                return await cb.answer("لا توجد جلسة لفحصها.", show_alert=True)
            
            session_str = sessions[-1]
            try:
                decrypted = vault.decrypt(session_str.encode()).decode()
                test_client = Client("checker", API_ID, API_HASH, session_string=decrypted, in_memory=True)
                await test_client.connect()
                me = await test_client.get_me()
                await test_client.disconnect()
                await cb.answer(f"الجلسة صالحة! الحساب: {me.first_name}", show_alert=True)
            except Exception as e:
                await cb.answer(f"الجلسة تالفة أو تم إنهاؤها: {e}", show_alert=True)
            return

        if data.startswith("admin_") or data == "open_admin_panel" or data.startswith("set_tpl_") or data.startswith("delete_tpl_") or data.startswith("tpl_manage_") or data.startswith("notif_"):
            if uid != OWNER_ID: 
                return await cb.answer("هذا القسم مخصص للمبرمج فقط.", show_alert=True)

            await cb.answer()
            
            if data == "open_admin_panel":
                USERS_DATA.setdefault(str(uid), {})["last_section"] = "admin"
                save_json(USERS_FILE, USERS_DATA)
                admin_text = f"{bold('لوحة المبرمج')}\n\n1. {bold('مرحباً بك أيها المالك.')}\n2. {bold('هذه لوحة التحكم المركزية للنظام.')}\n3. {bold('اختر الإجراء المناسب من الأزرار أدناه.')}"
                await replace_menu(uid, cb.message, admin_text, get_admin_panel_keyboard(), media_key="admin")
                return

            if data == "admin_stats":
                total_users = len(USERS_DATA)
                active_sessions = rate_limiter._total_sessions
                banned_count = len(rate_limiter.banned)
                text = f"{bold('إحصائيات البوت')}\n\n1. {bold('إجمالي المستخدمين:')} {total_users}\n2. {bold('الجلسات المستخرجة:')} {active_sessions}\n3. {bold('المحظورين مؤقتاً:')} {banned_count}\n4. {bold('حالة النظام:')} يعمل بكفاءة"
                await replace_menu(uid, cb.message, text, InlineKeyboardMarkup([[InlineKeyboardButton("رجوع", callback_data="open_admin_panel")]]), media_key="admin")
                return

            if data == "admin_broadcast":
                USERS_DATA[str(uid)]["last_section"] = "broadcast"
                save_json(USERS_FILE, USERS_DATA)
                text = f"{bold('نظام الإذاعة')}\n\n1. {bold('اختر نوع الإذاعة المناسب من الأزرار أدناه.')}\n2. {bold('سيتم عرض إحصائيات فورية بعد الإرسال.')}"
                await replace_menu(uid, cb.message, text, get_broadcast_types_keyboard(), media_key="admin")
                return

            if data.startswith("bc_type_"):
                bc_type = data.replace("bc_type_", "")
                text = f"{bold('طلب الإذاعة')}\n\n1. {bold('يرجى إرسال الرسالة التي تريد إذاعتها الآن.')}\n2. {bold('سيتم إرسالها إلى النوع المحدد:')} {bc_type}"
                msg = await replace_menu(uid, cb.message, text, get_broadcast_action_keyboard(uid), media_key="admin")
                _waiting_states[uid] = {"type": "broadcast", "bc_type": bc_type, "msg": msg}
                return

            if data == "admin_channels":
                USERS_DATA[str(uid)]["last_section"] = "channels"
                save_json(USERS_FILE, USERS_DATA)
                channels_text = f"{bold('إدارة قنوات الاشتراك الإجباري')}\n\n1. {bold('يمكنك إدارة قنوات الاشتراك الإجباري هنا.')}\n2. {bold('الحد الأقصى هو 5 قنوات.')}\n3. {bold('اختر القناة للإدارة أو أضف قناة جديدة.')}"
                await replace_menu(uid, cb.message, channels_text, get_channels_keyboard(), media_key="channels")
                return

            if data.startswith("admin_add_ch_"):
                idx = int(data.split("_")[-1])
                text = f"{bold('إضافة قناة جديدة')}\n\n1. {bold('أرسل معرف القناة الآن.')}\n2. {bold('مثال:')} @username\n3. {bold('أو الآيدي:')} -100123456\n\n{bold('ملاحظة:')} يجب أن يكون البوت مشرفاً في القناة ليتم قبولها."
                msg = await replace_menu(uid, cb.message, text, get_cancel_keyboard(uid), media_key="channels")
                _waiting_states[uid] = {"type": "add_channel", "idx": idx, "msg": msg}
                return

            if data.startswith("admin_ch_") and not data.startswith("admin_channels"):
                idx = int(data.split("_")[-1])
                channels = ADMIN_CONFIG.get("channels", [])
                if idx < len(channels):
                    channel = channels[idx]
                    try:
                        chat_info = await app.get_chat(channel)
                        real_name = chat_info.title
                    except:
                        real_name = "غير معروف"
                        
                    kb = [
                        [InlineKeyboardButton("دخول للقناة", url=f"https://t.me/{channel.replace('@', '')}")],
                        [InlineKeyboardButton("حذف القناة", callback_data=f"admin_del_ch_{idx}")],
                        [InlineKeyboardButton("رجوع", callback_data="admin_channels")]
                    ]
                    await replace_menu(uid, cb.message, f"{bold('إدارة القناة')}\n\n1. {bold('المعرف:')} {channel}\n2. {bold('الاسم الحقيقي:')} {real_name}", InlineKeyboardMarkup(kb), media_key="channels")
                return

            if data.startswith("admin_del_ch_"):
                idx = int(data.split("_")[-1])
                text = f"{bold('تأكيد الحذف')}\n\n1. {bold('هل أنت متأكد من حذف هذه القناة؟')}\n2. {bold('لا يمكن التراجع عن هذا الإجراء.')}"
                await replace_menu(uid, cb.message, text, InlineKeyboardMarkup([
                    [InlineKeyboardButton("نعم، احذف", callback_data=f"admin_confirm_del_ch_{idx}")],
                    [InlineKeyboardButton("لا، إلغاء", callback_data="admin_channels")]
                ]), media_key="channels")
                return

            if data.startswith("admin_confirm_del_ch_"):
                idx = int(data.split("_")[-1])
                channels = ADMIN_CONFIG.get("channels", [])
                if idx < len(channels):
                    deleted_ch = channels.pop(idx)
                    ADMIN_CONFIG["channels"] = channels
                    save_json(CONFIG_FILE, ADMIN_CONFIG)
                    await cb.answer(f"تم حذف القناة {deleted_ch} بنجاح!", show_alert=False)
                    channels_text = f"{bold('إدارة قنوات الاشتراك الإجباري')}\n\n1. {bold('يمكنك إدارة قنوات الاشتراك الإجباري هنا.')}\n2. {bold('الحد الأقصى هو 5 قنوات.')}\n3. {bold('اختر القناة للإدارة أو أضف قناة جديدة.')}"
                    await replace_menu(uid, cb.message, channels_text, get_channels_keyboard(), media_key="channels")
                return

            if data == "admin_notifications":
                USERS_DATA[str(uid)]["last_section"] = "notifications"
                save_json(USERS_FILE, USERS_DATA)
                text = f"{bold('إعدادات الإشعارات')}\n\n1. {bold('تحكم في الإشعارات التي تصلك.')}\n2. {bold('اختر القسم لتعديل حالته.')}"
                await replace_menu(uid, cb.message, text, get_notifications_keyboard(), media_key="notifications")
                return
                
            if data.startswith("notif_manage_"):
                key = data.replace("notif_manage_", "")
                titles = {"login": "إشعارات الدخول", "promote": "إشعارات إضافة البوت", "ban": "إشعارات حظر البوت", "demote": "إشعارات إزالة البوت", "subscribe": "إشعارات الاشتراك"}
                text = f"{bold(titles[key])}\n\n1. {bold('يمكنك تفعيل أو تعطيل هذا الإشعار.')}\n2. {bold('اختر الإجراء أدناه.')}"
                await replace_menu(uid, cb.message, text, get_single_notif_keyboard(key), media_key="notifications")
                return
                
            if data.startswith("notif_on_") or data.startswith("notif_off_"):
                parts = data.split("_")
                state = True if parts[1] == "on" else False
                key = parts[2]
                ADMIN_CONFIG["notifications"][key] = state
                save_json(CONFIG_FILE, ADMIN_CONFIG)
                await cb.answer("تم التحديث في الشريط العلوي.", show_alert=False)
                titles = {"login": "إشعارات الدخول", "promote": "إشعارات إضافة البوت", "ban": "إشعارات حظر البوت", "demote": "إشعارات إزالة البوت", "subscribe": "إشعارات الاشتراك"}
                text = f"{bold(titles[key])}\n\n1. {bold('تم التحديث بنجاح.')}\n2. {bold('اختر الإجراء أدناه.')}"
                await replace_menu(uid, cb.message, text, get_single_notif_keyboard(key), media_key="notifications")
                return

            if data == "admin_templates":
                USERS_DATA[str(uid)]["last_section"] = "templates"
                save_json(USERS_FILE, USERS_DATA)
                text = f"{bold('إعدادات تعيين الوسائط')}\n\n1. {bold('يمكنك هنا تعيين الصور والفيديوهات التي تظهر مع الأقسام.')}\n2. {bold('اختر القسم الذي تريد تعيين وسائط له.')}"
                await replace_menu(uid, cb.message, text, get_templates_keyboard(), media_key="templates")
                return

            if data.startswith("tpl_manage_"):
                key = data.replace("tpl_manage_", "")
                text = f"{bold('إدارة وسائط القسم')} {key}\n\n1. {bold('يمكنك تعيين صورة أو فيديو جديد.')}\n2. {bold('أو حذف الوسائط الحالية.')}"
                await replace_menu(uid, cb.message, text, get_single_template_keyboard(key), media_key="templates")
                return

            if data.startswith("set_tpl_img_") or data.startswith("set_tpl_vid_"):
                parts = data.split("_")
                media_type = "صورة" if parts[2] == "img" else "فيديو"
                key = parts[3]
                text = f"{bold(f'تعيين {media_type} جديدة')}\n\n1. {bold(f'يرجى إرسال ال{media_type} الآن.')}\n2. {bold('سيتم حفظ الوسائط وتعيينها للقسم المحدد.')}"
                msg = await replace_menu(uid, cb.message, text, get_cancel_keyboard(uid), media_key="templates")
                _waiting_states[uid] = {"type": "set_tpl", "key": key, "msg": msg}
                return

            if data.startswith("delete_tpl_"):
                key = data.replace("delete_tpl_", "")
                ADMIN_CONFIG["media"][key] = None
                save_json(CONFIG_FILE, ADMIN_CONFIG)
                await cb.answer("تم حذف الوسائط بنجاح.", show_alert=False)
                await replace_menu(uid, cb.message, bold(f"تم حذف الوسائط بنجاح."), get_single_template_keyboard(key), media_key="templates")
                return

        if data == "back_main":
            await cb.answer()
            USERS_DATA.setdefault(str(uid), {})["last_section"] = "main"
            save_json(USERS_FILE, USERS_DATA)
            text = f"{get_text(uid, 'main_title')}\n\n{get_text(uid, 'main_desc')}"
            await replace_menu(uid, cb.message, text, get_main_keyboard(uid), media_key="create")
            return

        if data == "section_tools":
            await cb.answer()
            USERS_DATA.setdefault(str(uid), {})["last_section"] = "main"
            save_json(USERS_FILE, USERS_DATA)
            text = f"{get_text(uid, 'main_title')}\n\n{get_text(uid, 'main_desc')}"
            await replace_menu(uid, cb.message, text, get_main_keyboard(uid), media_key="create")
            return

        if data == "create_session":
            if not await check_subscription(app, uid): 
                return await cb.answer("يجب الاشتراك أولاً.", show_alert=True)
            if not rate_limiter.acquire(uid): 
                return await cb.answer("لديك عملية جارية.", show_alert=True)
            if rate_limiter.is_rate_limited(uid):
                rate_limiter.release(uid)
                return await cb.answer("انتظر دقيقة قبل المحاولة مجدداً.", show_alert=True)

            await cb.answer()
            USERS_DATA.setdefault(str(uid), {})["last_section"] = "tools"
            save_json(USERS_FILE, USERS_DATA)
            text = get_text(uid, "choose_session_type")
            await replace_menu(uid, cb.message, text, get_lib_keyboard(uid), media_key="create")
            return

        if data in ["lib_pyrogram", "lib_telethon"]:
            lib_type = "pyrogram" if data == "lib_pyrogram" else "telethon"
            await cb.answer("جاري الاتصال...")
            await safe_delete(cb.message)
            connect_msg = await send_new_menu(uid, bold('جاري الاتصال بسيرفرات تيليجرام...\n\nيرجى الانتظار لحين طلب الرقم.'), get_cancel_keyboard(uid))
            try:
                await create_session(uid, lib_type, connect_msg)
            except Exception as e:
                await send_new_menu(uid, bold(f"حدث خطأ: {e}"), get_main_keyboard(uid), media_key="create")
                rate_limiter.release(uid)
            return

        if data == "ignore":
            return await cb.answer()
    except Exception as e:
        log.error(f"Callback Error: {e}")
        try: await cb.answer("حدث خطأ غير متوقع", show_alert=False)
        except: pass

# ==========================================
# 11. التشغيل
# ==========================================
if __name__ == "__main__":
    print("Secure Session Bot is starting...")
    app.run()
