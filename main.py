# -*- coding: utf-8 -*-
import os
import logging
import html
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# تحميل المتغيرات من ملف .env
load_dotenv()

# إعداد السجلات
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# قراءة التوكن
TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    logger.error("Error: BOT_TOKEN not found.")
    exit(1)

# ==========================================
# 1. قاموس الزخارف (10 أنماط مختلفة)
# ==========================================
ENGLISH_STYLES = [
    # 1. Gothic
    lambda t: ''.join([{'a':'𝖆','b':'𝖇','c':'𝖈','d':'𝖉','e':'𝖊','f':'𝖋','g':'𝖌','h':'𝖍','i':'𝖎','j':'𝖏','k':'𝖐','l':'𝖑','m':'𝖒','n':'𝖓','o':'𝖔','p':'𝖕','q':'𝖖','r':'𝖗','s':'𝖘','t':'𝖙','u':'𝖚','v':'𝖛','w':'𝖜','x':'𝖝','y':'𝖞','z':'𝖟'}.get(c.lower(), c) for c in t]),
    # 2. Curly
    lambda t: ''.join([{'a':'ᥲ','b':'ᑲ','c':'ᥴ','d':'ᑯ','e':'ᥱ','f':'ᨳ','g':'ɠ','h':'ɦ','i':'ᥙ','j':'ʝ','k':'ƙ','l':'ᥣ','m':'ɱ','n':'ᥒ','o':'᥆','p':'ρ','q':'φ','r':'ɾ','s':'᥉','t':'ƚ','u':'ᥙ','v':'᥎','w':'ɯ','x':'᥊','y':'ყ','z':'ȥ'}.get(c.lower(), c) for c in t]),
    # 3. Bold Italic
    lambda t: ''.join([{'a':'𝙖','b':'𝙗','c':'𝙘','d':'𝙙','e':'𝙚','f':'𝙛','g':'𝙜','h':'𝙝','i':'𝙞','j':'𝙟','k':'𝙠','l':'𝙡','m':'𝙢','n':'𝙣','o':'𝙤','p':'𝙥','q':'𝙦','r':'𝙧','s':'𝙨','t':'𝙩','u':'𝙪','v':'𝙫','w':'𝙬','x':'𝙭','y':'𝙮','z':'𝙯'}.get(c.lower(), c) for c in t]),
    # 4. Double Struck
    lambda t: ''.join([{'a':'𝕒','b':'𝕓','c':'𝕔','d':'𝕕','e':'𝕖','f':'𝕗','g':'𝕘','h':'𝕙','i':'𝕚','j':'𝕛','k':'𝕜','l':'𝕝','m':'𝕞','n':'𝕟','o':'𝕠','p':'𝕡','q':'𝕢','r':'𝕣','s':'𝕤','t':'𝕥','u':'𝕦','v':'𝕧','w':'𝕨','x':'𝕩','y':'𝕪','z':'𝕫'}.get(c.lower(), c) for c in t]),
    # 5. Script
    lambda t: ''.join([{'a':'𝓪','b':'𝓫','c':'𝓬','d':'𝓭','e':'𝓮','f':'𝓯','g':'𝓰','h':'𝓱','i':'𝓲','j':'𝓳','k':'𝓴','l':'𝓵','m':'𝓶','n':'𝓷','o':'𝓸','p':'𝓹','q':'𝓺','r':'𝓻','s':'𝓼','t':'𝓽','u':'𝓾','v':'𝓿','w':'𝔀','x':'𝔁','y':'𝔂','z':'𝔃'}.get(c.lower(), c) for c in t]),
    # 6. Sans Serif Italic
    lambda t: ''.join([{'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻'}.get(c.lower(), c) for c in t]),
    # 7. Small Caps
    lambda t: ''.join([{'a':'ᴀ','b':'ʙ','c':'ᴄ','d':'ᴅ','e':'ᴇ','f':'ꜰ','g':'ɢ','h':'ʜ','i':'ɪ','j':'ᴊ','k':'ᴋ','l':'ʟ','m':'ᴍ','n':'ɴ','o':'ᴏ','p':'ᴘ','q':'ǫ','r':'ʀ','s':'ꜱ','t':'ᴛ','u':'ᴜ','v':'ᴠ','w':'ᴡ','x':'x','y':'ʏ','z':'ᴢ'}.get(c.lower(), c) for c in t]),
    # 8. Squared
    lambda t: ''.join([{'a':'🄰','b':'🄱','c':'🄲','d':'🄳','e':'🄴','f':'🄵','g':'🄶','h':'🄷','i':'🄸','j':'🄹','k':'🄺','l':'🄻','m':'🄼','n':'🄽','o':'🄾','p':'🄿','q':'🅀','r':'🅁','s':'🅂','t':'🅃','u':'🅄','v':'🅅','w':'🅆','x':'🅇','y':'🅈','z':'🅉'}.get(c.upper(), c) for c in t]),
    # 9. Parenthesized
    lambda t: ''.join([{'a':'⒜','b':'⒝','c':'⒞','d':'⒟','e':'⒠','f':'⒡','g':'⒢','h':'⒣','i':'⒤','j':'⒥','k':'⒦','l':'⒧','m':'⒨','n':'⒩','o':'⒪','p':'⒫','q':'⒬','r':'⒭','s':'⒮','t':'⒯','u':'⒰','v':'⒱','w':'⒲','x':'⒳','y':'⒴','z':'⒵'}.get(c.lower(), c) for c in t]),
    # 10. Inverted
    lambda t: ''.join([{'a':'ɐ','b':'q','c':'ɔ','d':'p','e':'ǝ','f':'ɟ','g':'ƃ','h':'ɥ','i':'ᴉ','j':'ɾ','k':'ʞ','l':'l','m':'ɯ','n':'u','o':'o','p':'d','q':'b','r':'ɹ','s':'s','t':'ʇ','u':'n','v':'ʌ','w':'ʍ','x':'x','y':'ʎ','z':'z'}.get(c.lower(), c) for c in t]),
]

# ==========================================
# 2. دوال الواجهات (Keyboards)
# ==========================================
def kb_welcome():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("بدء الزخرفة", callback_data='start_styling')],
        [InlineKeyboardButton("دليل الاستخدام", callback_data='guide')],
        [InlineKeyboardButton("معلومات البوت", callback_data='info')]
    ])

def kb_back_to_welcome():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("رجوع / إلغاء", callback_data='back_home')]
    ])

def kb_zakhrafa_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("رجوع / إلغاء", callback_data='back_home')],
        [InlineKeyboardButton("حذف الكليشة", callback_data='delete_card')]
    ])

# ==========================================
# 3. دوال المعالجة (Handlers)
# ==========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.delete()
    except Exception:
        pass
    
    user = update.effective_user
    user_mention = f'<a href="tg://user?id={user.id}">{html.escape(user.first_name)}</a>'
    
    text = (
        f"<b>مرحباً بك، {user_mention}</b>\n\n"
        "<b>في بوت الزخرفة الاحترافي</b>\n"
        "نظام متطور لعرض 10 زخارف دفعة واحدة لكل اسم.\n"
        "يمكنك البدء بالضغط على الزر أدناه."
    )
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=text,
        reply_markup=kb_welcome(),
        parse_mode='HTML'
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == 'start_styling':
        await query.edit_message_text(
            text="<b>أرسل الاسم الآن</b>\n\n"
                 "يرجى كتابة الاسم باللغة الإنجليزية (مثال: Hello).\n"
                 "سيتم مسح رسالتك تلقائياً وعرض 10 زخارف.",
            parse_mode='HTML'
        )
    
    elif data == 'guide':
        await query.edit_message_text(
            text="<b>دليل الاستخدام</b>\n\n"
                 "1. اضغط على 'بدء الزخرفة'.\n"
                 "2. أرسل الاسم بالإنجليزية.\n"
                 "3. سيظهر لك البوت 10 زخارف مختلفة.\n"
                 "4. اضغط على أي زخرفة لنسخها بضغطة واحدة.",
            reply_markup=kb_back_to_welcome(),
            parse_mode='HTML'
        )
    
    elif data == 'info':
        await query.edit_message_text(
            text="<b>معلومات البوت</b>\n\n"
                 "تم تطوير هذا البوت لتوفير أشكال زخرفية احترافية متعددة.",
            reply_markup=kb_back_to_welcome(),
            parse_mode='HTML'
        )

    elif data == 'back_home':
        user = update.effective_user
        user_mention = f'<a href="tg://user?id={user.id}">{html.escape(user.first_name)}</a>'
        await query.edit_message_text(
            text=f"<b>القائمة الرئيسية</b>\n\nمرحباً بك مجدداً، {user_mention}.\nيرجى اختيار الإجراء:",
            reply_markup=kb_welcome(),
            parse_mode='HTML'
        )

    elif data == 'delete_card':
        await query.message.delete()

async def handle_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.delete()
    except Exception:
        pass

    name = update.message.text.strip()
    if not name:
        return

    wait_msg = await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text="<i>جاري توليد 10 زخارف، يرجى الانتظار...</i>",
        parse_mode='HTML'
    )

    # بناء الكليشة التي تحتوي على 10 زخارف (كل واحدة داخل code منفصل)
    card_text = f"<b>الاسم:</b> {name}\n\n"
    
    for i, style_func in enumerate(ENGLISH_STYLES[:10]):
        zakhrafa_text = style_func(name)
        # كل زخرفة في وسم <code> منفصل لتنسخ وحدها
        card_text += f"{i+1}. <code>{zakhrafa_text}</code>\n"
        
    card_text += "\n<i>اضغط على أي زخرفة لنسخها منفردة.</i>"

    await wait_msg.edit_text(
        text=card_text,
        reply_markup=kb_zakhrafa_menu(),
        parse_mode='HTML'
    )

# ==========================================
# 4. التشغيل الرئيسي
# ==========================================
def main():
    application = ApplicationBuilder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_name))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    logger.info("بوت الزخرفة يعمل الآن...")
    application.run_polling()

if __name__ == '__main__':
    main()
