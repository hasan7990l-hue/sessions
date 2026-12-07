# -*- coding: utf-8 -*-
import os
import logging
import html
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters

# تحميل المتغيرات
load_dotenv()
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

TOKEN = os.getenv("BOT_TOKEN")
if not TOKEN:
    logger.error("Error: BOT_TOKEN not found.")
    exit(1)

# ==========================================
# 1. الأنماط القديمة (English)
# ==========================================
ENGLISH_STYLES_OLD = [
    lambda t: ''.join([{'a':'𝖆','b':'𝖇','c':'𝖈','d':'𝖉','e':'𝖊','f':'𝖋','g':'𝖌','h':'𝖍','i':'𝖎','j':'𝖏','k':'𝖐','l':'𝖑','m':'𝖒','n':'𝖓','o':'𝖔','p':'𝖕','q':'𝖖','r':'𝖗','s':'𝖘','t':'𝖙','u':'𝖚','v':'𝖛','w':'𝖜','x':'𝖝','y':'𝖞','z':'𝖟'}.get(c.lower(), c) for c in t]),
    lambda t: ''.join([{'a':'ᥲ','b':'ᑲ','c':'ᥴ','d':'ᑯ','e':'ᥱ','f':'ᨳ','g':'ɠ','h':'ɦ','i':'ᥙ','j':'ʝ','k':'ƙ','l':'ᥣ','m':'ɱ','n':'ᥒ','o':'᥆','p':'ρ','q':'φ','r':'ɾ','s':'᥉','t':'ƚ','u':'ᥙ','v':'᥎','w':'ɯ','x':'᥊','y':'ყ','z':'ȥ'}.get(c.lower(), c) for c in t]),
    lambda t: ''.join([{'a':'𝙖','b':'𝙗','c':'𝙘','d':'𝙙','e':'𝙚','f':'𝙛','g':'𝙜','h':'𝙝','i':'𝙞','j':'𝙟','k':'𝙠','l':'𝙡','m':'𝙢','n':'𝙣','o':'𝙤','p':'𝙥','q':'𝙦','r':'𝙧','s':'𝙨','t':'𝙩','u':'𝙪','v':'𝙫','w':'𝙬','x':'𝙭','y':'𝙮','z':'𝙯'}.get(c.lower(), c) for c in t]),
    lambda t: ''.join([{'a':'𝕒','b':'𝕓','c':'𝕔','d':'𝕕','e':'𝕖','f':'𝕗','g':'𝕘','h':'𝕙','i':'𝕚','j':'𝕛','k':'𝕜','l':'𝕝','m':'𝕞','n':'𝕟','o':'𝕠','p':'𝕡','q':'𝕢','r':'𝕣','s':'𝕤','t':'𝕥','u':'𝕦','v':'𝕧','w':'𝕨','x':'𝕩','y':'𝕪','z':'𝕫'}.get(c.lower(), c) for c in t]),
    lambda t: ''.join([{'a':'𝓪','b':'𝓫','c':'𝓬','d':'𝓭','e':'𝓮','f':'𝓯','g':'𝓰','h':'𝓱','i':'𝓲','j':'𝓳','k':'𝓴','l':'𝓵','m':'𝓶','n':'𝓷','o':'𝓸','p':'𝓹','q':'𝓺','r':'𝓻','s':'𝓼','t':'𝓽','u':'𝓾','v':'𝓿','w':'𝔀','x':'𝔁','y':'𝔂','z':'𝔃'}.get(c.lower(), c) for c in t]),
    lambda t: ''.join([{'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻'}.get(c.lower(), c) for c in t]),
]

# ==========================================
# 2. الأنماط الجديدة (Special English)
# ==========================================
def style_1(name):
    mapping = {'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻'}
    res = "".join([f"َِ{mapping.get(c.lower(), c)}" for c in name])
    return f"𓏺 {res} ."

def style_2(name):
    mapping = {'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻'}
    res = "".join([mapping.get(c.lower(), c) for c in name])
    res = res.title().replace('A','𝘈').replace('B','𝘉').replace('C','𝘊').replace('D','𝘋').replace('E','𝘌').replace('F','𝘍').replace('G','𝘎').replace('H','𝘏').replace('I','𝘐').replace('J','𝘑').replace('K','𝘒').replace('L','𝘓').replace('M','𝘔').replace('N','𝘕').replace('O','𝘖').replace('P','𝘗').replace('Q','𝘘').replace('R','𝘙').replace('S','𝘚').replace('T','𝘛').replace('U','𝘜').replace('V','𝘝').replace('W','𝘞').replace('X','𝘟').replace('Y','𝘠').replace('Z','𝘡')
    return f"𓏺 {res} ."

def style_3(name):
    mapping = {'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻'}
    res = "".join([mapping.get(c.lower(), c) for c in name])
    res = "".join([c.upper() if c.upper() in 'QSM' else c for c in res])
    res = res.replace('Q','𝙌').replace('S','𝙎').replace('M','𝙈')
    return f"𓏺 {res} ."

def style_4(name):
    mapping = {'a':'𝗮','b':'𝗯','c':'𝗰','d':'𝗱','e':'𝗲','f':'𝗳','g':'𝗴','h':'𝗵','i':'𝗶','j':'𝗷','k':'𝗸','l':'𝗹','m':'𝗺','n':'𝗻','o':'𝗼','p':'𝗽','q':'𝗾','r':'𝗿','s':'𝘀','t':'𝘁','u':'𝘂','v':'𝘃','w':'𝘄','x':'𝘅','y':'𝘆','z':'𝘇'}
    res = "".join([mapping.get(c.lower(), c) for c in name])
    res = "".join([c.upper() if c.upper() in 'QSM' else c for c in res])
    res = res.replace('Q','𝗤').replace('S','𝗦').replace('M','𝗠')
    return f"𓏺 {res} ."

def style_5(name):
    mapping = {'a':'𝖺','b':'𝖻','c':'𝖼','d':'𝖽','e':'𝖾','f':'𝖿','g':'𝗀','h':'𝗁','i':'𝗂','j':'𝗃','k':'𝗄','l':'𝗅','m':'𝗆','n':'𝗇','o':'𝗈','p':'𝗉','q':'𝗊','r':'𝗋','s':'𝗌','t':'𝗍','u':'𝗎','v':'𝗏','w':'𝗐','x':'𝗑','y':'𝗒','z':'𝗓'}
    res = "".join([mapping.get(c.lower(), c) for c in name])
    res = "".join([c.upper() if c.upper() in 'QSM' else c for c in res])
    res = res.replace('Q','𝖰').replace('S','𝖲').replace('M','𝖬')
    return f"𓏺 {res} ."

def style_6(name):
    mapping = {'a':'𝚨','b':'𝚩','c':'𝘾','d':' 𝚫','e':'𝛆','f':'𝛗','g':'𝛾','h':'𝛈','i':'ι','j':'ϳ','k':'𝛋','l':'𝛌','m':'𝚳','n':'𝚴','o':'𝛐','p':'𝛑','q':'𝛉','r':'𝛠','s':'𝘚','t':'𝛕','u':'𝛖','v':'𝛎','w':'𝛚','x':'𝛘','y':'𝛙','z':'𝛇'}
    res = "".join([mapping.get(c.lower(), c) for c in name])
    return f"𓏺 {res} ."

def style_7(name):
    mapping = {'a':'𝖆','b':'𝖇','c':'𝖈','d':'𝖉','e':'𝖊','f':'𝖋','g':'𝖌','h':'𝖍','i':'𝖎','j':'𝖏','k':'𝖐','l':'𝖑','m':'𝖒','n':'𝖓','o':'𝖔','p':'𝖕','q':'𝖖','r':'𝖗','s':'𝖘','t':'𝖙','u':'𝖚','v':'𝖛','w':'𝖜','x':'𝖝','y':'𝖞','z':'𝖟'}
    return f"𓏺 {''.join([mapping.get(c.lower(), c) for c in name])} ."

def style_8(name):
    mapping = {'a':'𝓪','b':'𝓫','c':'𝓬','d':'𝓭','e':'𝓮','f':'𝓯','g':'𝓰','h':'𝓱','i':'𝓲','j':'𝓳','k':'𝓴','l':'𝓵','m':'𝓶','n':'𝓷','o':'𝓸','p':'𝓹','q':'𝓺','r':'𝓻','s':'𝓼','t':'𝓽','u':'𝓾','v':'𝓿','w':'𝔀','x':'𝔁','y':'𝔂','z':'𝔃'}
    return f"𓏺 {''.join([mapping.get(c.lower(), c) for c in name])} ."

def style_9(name):
    mapping = {'a':'𝕒','b':'𝕓','c':'𝕔','d':'𝕕','e':'𝕖','f':'𝕗','g':'𝕘','h':'𝕙','i':'𝕚','j':'𝕛','k':'𝕜','l':'𝕝','m':'𝕞','n':'𝕟','o':'𝕠','p':'𝕡','q':'𝕢','r':'𝕣','s':'𝕤','t':'𝕥','u':'𝕦','v':'𝕧','w':'𝕨','x':'𝕩','y':'𝕪','z':'𝕫'}
    return f"𓏺 {''.join([mapping.get(c.lower(), c) for c in name])} ."

def style_10(name):
    mapping = {'a':'𝚊','b':'𝚋','c':'𝚌','d':'𝚍','e':'𝚎','f':'𝚏','g':'𝚐','h':'𝚑','i':'𝚒','j':'𝚓','k':'𝚔','l':'𝚕','m':'𝚖','n':'𝚗','o':'𝚘','p':'𝚙','q':'𝚚','r':'𝚛','s':'𝚜','t':'𝚝','u':'𝚞','v':'𝚟','w':'𝚠','x':'𝚡','y':'𝚢','z':'𝚣'}
    return f"𓏺 {''.join([mapping.get(c.lower(), c) for c in name])} ."

def style_11(name):
    mapping = {'a':'𝐚','b':'𝐛','c':'𝐜','d':'𝐝','e':'𝐞','f':'𝐟','g':'𝐠','h':'𝐡','i':'𝐢','j':'𝐣','k':'𝐤','l':'𝐥','m':'𝐦','n':'𝐧','o':'𝐨','p':'𝐩','q':'𝐪','r':'𝐫','s':'𝐬','t':'𝐭','u':'𝐮','v':'𝐯','w':'𝐰','x':'𝐱','y':'𝐲','z':'𝐳'}
    return f"𓏺 {''.join([mapping.get(c.lower(), c) for c in name])} ."

def style_12(name):
    mapping = {'a':'𝗮','b':'𝗯','c':'𝗰','d':'𝗱','e':'𝗲','f':'𝗳','g':'𝗴','h':'𝗵','i':'𝗶','j':'𝗷','k':'𝗸','l':'𝗹','m':'𝗺','n':'𝗻','o':'𝗼','p':'𝗽','q':'𝗾','r':'𝗿','s':'𝘀','t':'𝘁','u':'𝘂','v':'𝘃','w':'𝘄','x':'𝘅','y':'𝘆','z':'𝘇'}
    return f"𓏺 {''.join([mapping.get(c.lower(), c) for c in name])} ."

def style_13(name):
    mapping = {'a':'🄰','b':'🄱','c':'🄲','d':'🄳','e':'🄴','f':'🄵','g':'🄶','h':'🄷','i':'🄸','j':'🄹','k':'🄺','l':'🄻','m':'🄼','n':'🄽','o':'🄾','p':'🄿','q':'🅀','r':'🅁','s':'🅂','t':'🅃','u':'🅄','v':'🅅','w':'🅆','x':'🅇','y':'🅈','z':'🅉'}
    return f"𓏺 {''.join([mapping.get(c.lower(), c) for c in name])} ."

def style_14(name):
    mapping = {'a':'ⓐ','b':'ⓑ','c':'ⓒ','d':'ⓓ','e':'ⓔ','f':'ⓕ','g':'ⓖ','h':'ⓗ','i':'ⓘ','j':'ⓙ','k':'ⓚ','l':'ⓛ','m':'ⓜ','n':'ⓝ','o':'ⓞ','p':'ⓟ','q':'ⓠ','r':'ⓡ','s':'ⓢ','t':'ⓣ','u':'ⓤ','v':'ⓥ','w':'ⓦ','x':'ⓧ','y':'ⓨ','z':'ⓩ'}
    return f"𓏺 {''.join([mapping.get(c.lower(), c) for c in name])} ."

def style_15(name):
    mapping = {'a':'α','b':'в','c':'c','d':'∂','e':'є','f':'f','g':'g','h':'н','i':'ι','j':'נ','k':'к','l':'ℓ','m':'м','n':'η','o':'σ','p':'ρ','q':'q','r':'я','s':'ѕ','t':'т','u':'υ','v':'ν','w':'ω','x':'χ','y':'у','z':'z'}
    return f"𓏺 {''.join([mapping.get(c.lower(), c) for c in name])} ."

CUSTOM_STYLES_NEW = [style_1, style_2, style_3, style_4, style_5, style_6, style_7, style_8, style_9, style_10, style_11, style_12, style_13, style_14, style_15]

# ==========================================
# 3. دوال الواجهات (Keyboards) - تم إصلاح الأزرار
# ==========================================

def kb_welcome():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("(: English 🧘‍♂️ :)", callback_data='start_english'),
            InlineKeyboardButton("(: Special English :)", callback_data='start_special')
        ],
        [InlineKeyboardButton("دليل الاستخدام", callback_data='guide')],
        [InlineKeyboardButton("معلومات البوت", callback_data='info')]
    ])

def kb_back_to_welcome():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("رجوع / إلغاء", callback_data='back_home')]
    ])

def kb_request_name():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("إلغاء / رجوع", callback_data='back_home')]
    ])

def kb_zakhrafa_card():
    # تم إصلاح الأزرار: كل زر له وظيفة محددة
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("طلب اسم جديد", callback_data='start_special'), # يرجع لطلب الاسم مباشرة
            InlineKeyboardButton("رجوع للقائمة", callback_data='back_home') # يرجع للقائمة الرئيسية
        ],
        [InlineKeyboardButton("حذف الكليشة", callback_data='delete_card')]
    ])

# ==========================================
# 4. دوال المعالجة (Handlers)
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
        "اختر نوع الزخارف التي تريدها من الأزرار أدناه."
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

    if data == 'start_english':
        context.user_data['style_type'] = 'english'
        context.user_data['request_msg_id'] = query.message.message_id
        await query.edit_message_text(
            text="<b>أرسل الاسم الآن</b>\n\n"
                 "يرجى كتابة الاسم باللغة الإنجليزية.\n"
                 "مثال: <code>ToMe</code>\n\n"
                 "إذا أردت التراجع، اضغط على زر (إلغاء / رجوع).",
            reply_markup=kb_request_name(),
            parse_mode='HTML'
        )
    
    elif data == 'start_special':
        context.user_data['style_type'] = 'special'
        context.user_data['request_msg_id'] = query.message.message_id
        await query.edit_message_text(
            text="<b>أرسل الاسم الآن</b>\n\n"
                 "يرجى كتابة الاسم باللغة الإنجليزية.\n"
                 "مثال: <code>ToMe</code>\n\n"
                 "إذا أردت التراجع، اضغط على زر (إلغاء / رجوع).",
            reply_markup=kb_request_name(),
            parse_mode='HTML'
        )
    
    elif data == 'guide':
        await query.edit_message_text(
            text="<b>دليل الاستخدام</b>\n\n"
                 "1. اضغط على أحد الأزرار (English أو Special English).\n"
                 "2. أرسل الاسم بالإنجليزية.\n"
                 "3. سيظهر لك البوت الزخارف المناسبة.\n"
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
    chat_id = update.effective_chat.id
    
    try:
        await update.message.delete()
    except Exception:
        pass

    if 'request_msg_id' in context.user_data:
        try:
            await context.bot.delete_message(
                chat_id=chat_id,
                message_id=context.user_data['request_msg_id']
            )
        except Exception:
            pass

    name = update.message.text.strip()
    if not name:
        return

    wait_msg = await context.bot.send_message(
        chat_id=chat_id,
        text="<i>جاري توليد الزخارف، يرجى الانتظار...</i>",
        parse_mode='HTML'
    )

    card_text = f"<b>الاسم:</b> {name}\n\n"
    
    style_type = context.user_data.get('style_type', 'english')
    
    if style_type == 'english':
        for i, style_func in enumerate(ENGLISH_STYLES_OLD):
            zakhrafa_text = style_func(name)
            card_text += f"{i+1}. <code>{zakhrafa_text}</code>\n"
    else:
        for i, style_func in enumerate(CUSTOM_STYLES_NEW):
            zakhrafa_text = style_func(name)
            card_text += f"{i+1}. <code>{zakhrafa_text}</code>\n"
            
    card_text += "\n<i>اضغط على أي زخرفة لنسخها منفردة.</i>"

    await wait_msg.edit_text(
        text=card_text,
        reply_markup=kb_zakhrafa_card(),
        parse_mode='HTML'
    )

# ==========================================
# 5. التشغيل الرئيسي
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
