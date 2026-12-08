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
# 1. النصوص الرسمية (كليشة الترحيب المحدثة)
# ==========================================
WELCOME_TEXT = (
    "<b>مرحباً بك، {user_mention}</b>\n\n"
    "<b>النظام الاحترافي لتوليد الزخارف النصية</b>\n"
    "تم تصميم هذا البوت ليمنحك تحكماً كاملاً في تزيين الأسماء والأرقام والرموز بأساليب متعددة.\n\n"
    "<b>الأنظمة المتاحة:</b>\n"
    "• <b>English</b>: زخرفة الأسماء الإنجليزية.\n"
    "• <b>Special English</b>: أنماط إنجليزية مميزة.\n"
    "• <b>Arabic Zakhrafa</b>: زخرفة الأسماء العربية.\n"
    "• <b>Numbers</b>: زخرفة الأرقام.\n"
    "• <b>Symbols</b>: مكتبة الرموز الخاصة.\n\n"
    "اختر النظام الذي يناسبك من الأزرار أدناه."
)

TEXTS = {
    "guide": (
        "<b>دليل الاستخدام</b>\n\n"
        "1. اختر النظام المطلوب (English, Special, Arabic, Numbers, Symbols).\n"
        "2. أرسل النص أو الرقم الذي تريد زخرفته.\n"
        "3. اضغط على أي زخرفة لنسخها بضغطة واحدة.\n"
        "4. استخدم زر (العودة 🚫) للرجوع للقائمة الرئيسية."
    ),
    "info": (
        "<b>معلومات البوت</b>\n\n"
        "هذا النظام مخصص لتوليد الأشكال الزخرفية للنصوص والأرقام.\n"
        "يعتمد على تحويل الحروف القياسية إلى رموز يونيكود (Unicode) لتظهر بأشكال متعددة.\n"
        "النظام يدعم الإنجليزية، العربية، الأرقام، والرموز الخاصة."
    ),
}

# ==========================================
# 2. الأنماط القديمة (English) - 8 أنماط
# ==========================================
ENGLISH_STYLES_OLD = [
    lambda t: ''.join([{'a':'𝖆','b':'𝖇','c':'𝖈','d':'𝖉','e':'𝖊','f':'𝖋','g':'𝖌','h':'𝖍','i':'𝖎','j':'𝖏','k':'𝖐','l':'𝖑','m':'𝖒','n':'𝖓','o':'𝖔','p':'𝖕','q':'𝖖','r':'𝖗','s':'𝖘','t':'𝖙','u':'𝖚','v':'𝖛','w':'𝖜','x':'𝖝','y':'𝖞','z':'𝖟','A':'𝕬','B':'𝕭','C':'𝕮','D':'𝕯','E':'𝕰','F':'𝕱','G':'𝕲','H':'𝕳','I':'𝕴','J':'𝕵','K':'𝕶','L':'𝕷','M':'𝕸','N':'𝕹','O':'𝕺','P':'𝕻','Q':'𝕼','R':'𝕽','S':'𝕾','T':'𝕿','U':'𝖀','V':'𝖁','W':'𝖂','X':'𝖃','Y':'𝖄','Z':'𝖅'}.get(c, c) for c in t]),
    lambda t: ''.join([{'a':'ᥲ','b':'ᑲ','c':'ᥴ','d':'ᑯ','e':'ᥱ','f':'ᨳ','g':'ɠ','h':'ɦ','i':'ᥙ','j':'ʝ','k':'ƙ','l':'ᥣ','m':'ɱ','n':'ᥒ','o':'᥆','p':'ρ','q':'φ','r':'ɾ','s':'᥉','t':'ƚ','u':'ᥙ','v':'᥎','w':'ɯ','x':'᥊','y':'ყ','z':'ȥ','A':'A','B':'B','C':'C','D':'D','E':'E','F':'F','G':'G','H':'H','I':'I','J':'J','K':'K','L':'L','M':'M','N':'N','O':'O','P':'P','Q':'Q','R':'R','S':'S','T':'T','U':'U','V':'V','W':'W','X':'X','Y':'Y','Z':'Z'}.get(c, c) for c in t]),
    lambda t: ''.join([{'a':'𝙖','b':'𝙗','c':'𝙘','d':'𝙙','e':'𝙚','f':'𝙛','g':'𝙜','h':'𝙝','i':'𝙞','j':'𝙟','k':'𝙠','l':'𝙡','m':'𝙢','n':'𝙣','o':'𝙤','p':'𝙥','q':'𝙦','r':'𝙧','s':'𝙨','t':'𝙩','u':'𝙪','v':'𝙫','w':'𝙬','x':'𝙭','y':'𝙮','z':'𝙯','A':'𝘼','B':'𝘽','C':'𝘾','D':'𝘿','E':'𝙀','F':'𝙁','G':'𝙂','H':'𝙃','I':'𝙄','J':'𝙅','K':'𝙆','L':'𝙇','M':'𝙈','N':'𝙉','O':'𝙊','P':'𝙋','Q':'𝙌','R':'𝙍','S':'𝙎','T':'𝙏','U':'𝙐','V':'𝙑','W':'𝙒','X':'𝙓','Y':'𝙔','Z':'𝙕'}.get(c, c) for c in t]),
    lambda t: ''.join([{'a':'𝕒','b':'𝕓','c':'𝕔','d':'𝕕','e':'𝕖','f':'𝕗','g':'𝕘','h':'𝕙','i':'𝕚','j':'𝕛','k':'𝕜','l':'𝕝','m':'𝕞','n':'𝕟','o':'𝕠','p':'𝕡','q':'𝕢','r':'𝕣','s':'𝕤','t':'𝕥','u':'𝕦','v':'𝕧','w':'𝕨','x':'𝕩','y':'𝕪','z':'𝕫','A':'𝔸','B':'𝔹','C':'ℂ','D':'𝔻','E':'𝔼','F':'𝔽','G':'𝔾','H':'ℍ','I':'𝕀','J':'𝕁','K':'𝕂','L':'𝕃','M':'𝕄','N':'ℕ','O':'𝕆','P':'ℙ','Q':'ℚ','R':'ℝ','S':'𝕊','T':'𝕋','U':'𝕌','V':'𝕍','W':'𝕎','X':'𝕏','Y':'𝕐','Z':'ℤ'}.get(c, c) for c in t]),
    lambda t: ''.join([{'a':'𝓪','b':'𝓫','c':'𝓬','d':'𝓭','e':'𝓮','f':'𝓯','g':'𝓰','h':'𝓱','i':'𝓲','j':'𝓳','k':'𝓴','l':'𝓵','m':'𝓶','n':'𝓷','o':'𝓸','p':'𝓹','q':'𝓺','r':'𝓻','s':'𝓼','t':'𝓽','u':'𝓾','v':'𝓿','w':'𝔀','x':'𝔁','y':'𝔂','z':'𝔃','A':'𝒜','B':'ℬ','C':'𝒞','D':'𝒟','E':'ℰ','F':'ℱ','G':'𝒢','H':'ℋ','I':'ℐ','J':'𝒥','K':'𝒦','L':'ℒ','M':'ℳ','N':'𝒩','O':'𝒪','P':'𝒫','Q':'𝒬','R':'ℛ','S':'𝒮','T':'𝒯','U':'𝒰','V':'𝒱','W':'𝒲','X':'𝒳','Y':'𝒴','Z':'𝒵'}.get(c, c) for c in t]),
    lambda t: ''.join([{'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻','A':'𝘈','B':'𝘉','C':'𝘊','D':'𝘋','E':'𝘌','F':'𝘍','G':'𝘎','H':'𝘏','I':'𝘐','J':'𝘑','K':'𝘒','L':'𝘓','M':'𝘔','N':'𝘕','O':'𝘖','P':'𝘗','Q':'𝘘','R':'𝘙','S':'𝘚','T':'𝘛','U':'𝘜','V':'𝘝','W':'𝘞','X':'𝘟','Y':'𝘠','Z':'𝘡'}.get(c, c) for c in t]),
    lambda t: ''.join([{'a':'α','b':'β','c':'c','d':'δ','e':'ε','f':'f','g':'g','h':'h','i':'ι','j':'j','k':'κ','l':'λ','m':'μ','n':'η','o':'ο','p':'π','q':'q','r':'ρ','s':'s','t':'τ','u':'υ','v':'v','w':'ω','x':'χ','y':'γ','z':'ζ','A':'Α','B':'Β','C':'C','D':'Δ','E':'Ε','F':'F','G':'G','H':'H','I':'Ι','J':'J','K':'Κ','L':'Λ','M':'Μ','N':'Η','O':'Ο','P':'Π','Q':'Q','R':'Ρ','S':'S','T':'Τ','U':'Υ','V':'V','W':'Ω','X':'Χ','Y':'Γ','Z':'Ζ'}.get(c, c) for c in t]),
    lambda t: ''.join([{'a':'α','b':'в','c':'c','d':'∂','e':'є','f':'f','g':'g','h':'н','i':'ι','j':'נ','k':'к','l':'ℓ','m':'м','n':'η','o':'σ','p':'ρ','q':'q','r':'я','s':'ѕ','t':'т','u':'υ','v':'ν','w':'ω','x':'χ','y':'у','z':'z','A':'Α','B':'Β','C':'C','D':'Δ','E':'Ε','F':'F','G':'G','H':'H','I':'Ι','J':'J','K':'Κ','L':'Λ','M':'Μ','N':'Η','O':'Ο','P':'Π','Q':'Q','R':'Ρ','S':'S','T':'Τ','U':'Υ','V':'V','W':'Ω','X':'Χ','Y':'Γ','Z':'Ζ'}.get(c, c) for c in t]),
]

# ==========================================
# 3. الأنماط الجديدة (Special English) - 12 نمطاً
# ==========================================
def style_1(name):
    mapping = {'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻','A':'𝘈','B':'𝘉','C':'𝘊','D':'𝘋','E':'𝘌','F':'𝘍','G':'𝘎','H':'𝘏','I':'𝘐','J':'𝘑','K':'𝘒','L':'𝘓','M':'𝘔','N':'𝘕','O':'𝘖','P':'𝘗','Q':'𝘘','R':'𝘙','S':'𝘚','T':'𝘛','U':'𝘜','V':'𝘝','W':'𝘞','X':'𝘟','Y':'𝘠','Z':'𝘡'}
    res = "".join([f"َِ{mapping.get(c, c)}" for c in name])
    return f"𓏺 {res} ."

def style_2(name):
    mapping = {'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻','A':'𝘈','B':'𝘉','C':'𝘊','D':'𝘋','E':'𝘌','F':'𝘍','G':'𝘎','H':'𝘏','I':'𝘐','J':'𝘑','K':'𝘒','L':'𝘓','M':'𝘔','N':'𝘕','O':'𝘖','P':'𝘗','Q':'𝘘','R':'𝘙','S':'𝘚','T':'𝘛','U':'𝘜','V':'𝘝','W':'𝘞','X':'𝘟','Y':'𝘠','Z':'𝘡'}
    res = "".join([f"َِ{mapping.get(c, c)}" for c in name])
    res = res.replace('Q','𝙌').replace('S','𝙎').replace('M','𝙈').replace('q','𝙌').replace('s','𝙎').replace('m','𝙈')
    return f"𓏺 {res} ."

def style_3(name):
    mapping = {'a':'𝗮','b':'𝗯','c':'𝗰','d':'𝗱','e':'𝗲','f':'𝗳','g':'𝗴','h':'𝗵','i':'𝗶','j':'𝗷','k':'𝗸','l':'𝗹','m':'𝗺','n':'𝗻','o':'𝗼','p':'𝗽','q':'𝗾','r':'𝗿','s':'𝘀','t':'𝘁','u':'𝘂','v':'𝘃','w':'𝘄','x':'𝘅','y':'𝘆','z':'𝘇','A':'𝗔','B':'𝗕','C':'𝗖','D':'𝗗','E':'𝗘','F':'𝗙','G':'𝗚','H':'𝗛','I':'𝗜','J':'𝗝','K':'𝗞','L':'𝗟','M':'𝗠','N':'𝗡','O':'𝗢','P':'𝗣','Q':'𝗤','R':'𝗥','S':'𝗦','T':'𝗧','U':'𝗨','V':'𝗩','W':'𝗪','X':'𝗫','Y':'𝗬','Z':'𝗭'}
    res = "".join([f"َِ{mapping.get(c, c)}" for c in name])
    res = res.replace('Q','𝗤').replace('S','𝗦').replace('M','𝗠').replace('q','𝗤').replace('s','𝗦').replace('m','𝗠')
    return f"𓏺 {res} ."

def style_4(name):
    mapping = {'a':'𝖺','b':'𝖻','c':'𝖼','d':'𝖽','e':'𝖾','f':'𝖿','g':'𝗀','h':'𝗁','i':'𝗂','j':'𝗃','k':'𝗄','l':'𝗅','m':'𝗆','n':'𝗇','o':'𝗈','p':'𝗉','q':'𝗊','r':'𝗋','s':'𝗌','t':'𝗍','u':'𝗎','v':'𝗏','w':'𝗐','x':'𝗑','y':'𝗒','z':'𝗓','A':'𝖠','B':'𝖡','C':'𝖢','D':'𝖣','E':'𝖤','F':'𝖥','G':'𝖦','H':'𝖧','I':'𝖨','J':'𝖩','K':'𝖪','L':'𝖫','M':'𝖬','N':'𝖭','O':'𝖮','P':'𝖯','Q':'𝖰','R':'𝖱','S':'𝖲','T':'𝖳','U':'𝖴','V':'𝖵','W':'𝖶','X':'𝖷','Y':'𝖸','Z':'𝖹'}
    res = "".join([f"َِ{mapping.get(c, c)}" for c in name])
    res = res.replace('Q','𝖰').replace('S','𝖲').replace('M','𝖬').replace('q','𝖰').replace('s','𝖲').replace('m','𝖬')
    return f"𓏺 {res} ."

def style_5(name):
    mapping = {'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻','A':'𝘈','B':'𝘉','C':'𝘊','D':'𝘋','E':'𝘌','F':'𝘍','G':'𝘎','H':'𝘏','I':'𝘐','J':'𝘑','K':'𝘒','L':'𝘓','M':'𝘔','N':'𝘕','O':'𝘖','P':'𝘗','Q':'𝘘','R':'𝘙','S':'𝘚','T':'𝘛','U':'𝘜','V':'𝘝','W':'𝘞','X':'𝘟','Y':'𝘠','Z':'𝘡'}
    res = "".join([mapping.get(c, c) for c in name])
    return f"𓏺 {res} ."

def style_6(name):
    mapping = {'a':'𝘢','b':'𝘣','c':'𝘤','d':'𝘥','e':'𝘦','f':'𝘧','g':'𝘨','h':'𝘩','i':'𝘪','j':'𝘫','k':'𝘬','l':'𝘭','m':'𝘮','n':'𝘯','o':'𝘰','p':'𝘱','q':'𝘲','r':'𝘳','s':'𝘴','t':'𝘵','u':'𝘶','v':'𝘷','w':'𝘸','x':'𝘹','y':'𝘺','z':'𝘻','A':'𝘈','B':'𝘉','C':'𝘊','D':'𝘋','E':'𝘌','F':'𝘍','G':'𝘎','H':'𝘏','I':'𝘐','J':'𝘑','K':'𝘒','L':'𝘓','M':'𝘔','N':'𝘕','O':'𝘖','P':'𝘗','Q':'𝘘','R':'𝘙','S':'𝘚','T':'𝘛','U':'𝘜','V':'𝘝','W':'𝘞','X':'𝘟','Y':'𝘠','Z':'𝘡'}
    res = "".join([mapping.get(c, c) for c in name])
    res = res.replace('Q','𝙌').replace('S','𝙎').replace('M','𝙈').replace('q','𝙌').replace('s','𝙎').replace('m','𝙈')
    return f"𓏺 {res} ."

def style_7(name):
    mapping = {'a':'𝗮','b':'𝗯','c':'𝗰','d':'𝗱','e':'𝗲','f':'𝗳','g':'𝗴','h':'𝗵','i':'𝗶','j':'𝗷','k':'𝗸','l':'𝗹','m':'𝗺','n':'𝗻','o':'𝗼','p':'𝗽','q':'𝗾','r':'𝗿','s':'𝘀','t':'𝘁','u':'𝘂','v':'𝘃','w':'𝘄','x':'𝘅','y':'𝘆','z':'𝘇','A':'𝗔','B':'𝗕','C':'𝗖','D':'𝗗','E':'𝗘','F':'𝗙','G':'𝗚','H':'𝗛','I':'𝗜','J':'𝗝','K':'𝗞','L':'𝗟','M':'𝗠','N':'𝗡','O':'𝗢','P':'𝗣','Q':'𝗤','R':'𝗥','S':'𝗦','T':'𝗧','U':'𝗨','V':'𝗩','W':'𝗪','X':'𝗫','Y':'𝗬','Z':'𝗭'}
    res = "".join([mapping.get(c, c) for c in name])
    res = res.replace('Q','𝗤').replace('S','𝗦').replace('M','𝗠').replace('q','𝗤').replace('s','𝗦').replace('m','𝗠')
    return f"𓏺 {res} ."

def style_8(name):
    mapping = {'a':'𝖺','b':'𝖻','c':'𝖼','d':'𝖽','e':'𝖾','f':'𝖿','g':'𝗀','h':'𝗁','i':'𝗂','j':'𝗃','k':'𝗄','l':'𝗅','m':'𝗆','n':'𝗇','o':'𝗈','p':'𝗉','q':'𝗊','r':'𝗋','s':'𝗌','t':'𝗍','u':'𝗎','v':'𝗏','w':'𝗐','x':'𝗑','y':'𝗒','z':'𝗓','A':'𝖠','B':'𝖡','C':'𝖢','D':'𝖣','E':'𝖤','F':'𝖥','G':'𝖦','H':'𝖧','I':'𝖨','J':'𝖩','K':'𝖪','L':'𝖫','M':'𝖬','N':'𝖭','O':'𝖮','P':'𝖯','Q':'𝖰','R':'𝖱','S':'𝖲','T':'𝖳','U':'𝖴','V':'𝖵','W':'𝖶','X':'𝖷','Y':'𝖸','Z':'𝖹'}
    res = "".join([mapping.get(c, c) for c in name])
    res = res.replace('Q','𝖰').replace('S','𝖲').replace('M','𝖬').replace('q','𝖰').replace('s','𝖲').replace('m','𝖬')
    return f"𓏺 {res} ."

def style_9(name):
    mapping = {'a':'𝚨','b':'𝚩','c':'𝘾','d':' 𝚫','e':'𝛆','f':'𝛗','g':'𝛾','h':'𝛈','i':'ι','j':'ϳ','k':'𝛋','l':'𝛌','m':'𝚳','n':'𝚴','o':'𝛐','p':'𝛑','q':'𝛉','r':'𝛠','s':'𝘚','t':'𝛕','u':'𝛖','v':'𝛎','w':'𝛚','x':'𝛘','y':'𝛙','z':'𝛇','A':'𝚨','B':'𝚩','C':'𝘾','D':' 𝚫','E':'𝛆','F':'𝛗','G':'𝛾','H':'𝛈','I':'ι','J':'ϳ','K':'𝛋','L':'𝛌','M':'𝚳','N':'𝚴','O':'𝛐','P':'𝛑','Q':'𝛉','R':'𝛠','S':'𝘚','T':'𝛕','U':'𝛖','V':'𝛎','W':'𝛚','X':'𝛘','Y':'𝛙','Z':'𝛇'}
    res = "".join([mapping.get(c, c) for c in name])
    return f"𓏺 {res} ."

def style_10(name):
    mapping = {'a':'𝒂','b':'𝒃','c':'𝒄','d':'𝒅','e':'𝒆','f':'𝒇','g':'𝒈','h':'𝒉','i':'𝒊','j':'𝒋','k':'𝒌','l':'𝒍','m':'𝒎','n':'𝒏','o':'𝒐','p':'𝒑','q':'𝒒','r':'𝒓','s':'𝒔','t':'𝒕','u':'𝒖','v':'𝒗','w':'𝒘','x':'𝒙','y':'𝒚','z':'𝒛','A':'𝑨','B':'𝑩','C':'𝑪','D':'𝑫','E':'𝑬','F':'𝑭','G':'𝑮','H':'𝑯','I':'𝑰','J':'𝑱','K':'𝑲','L':'𝑳','M':'𝑴','N':'𝑵','O':'𝑶','P':'𝑷','Q':'𝑸','R':'𝑹','S':'𝑺','T':'𝑻','U':'𝑼','V':'𝑽','W':'𝑾','X':'𝑿','Y':'𝒀','Z':'𝒁'}
    res = "".join([f"َِ{mapping.get(c, c)}" for c in name])
    return f"𓏺 {res} ."

def style_11(name):
    mapping = {'a':'𝐚','b':'𝐛','c':'𝐜','d':'𝐝','e':'𝐞','f':'𝐟','g':'𝐠','h':'𝐡','i':'𝐢','j':'𝐣','k':'𝐤','l':'𝐥','m':'𝐦','n':'𝐧','o':'𝐨','p':'𝐩','q':'𝐪','r':'𝐫','s':'𝐬','t':'𝐭','u':'𝐮','v':'𝐯','w':'𝐰','x':'𝐱','y':'𝐲','z':'𝐳','A':'𝐀','B':'𝐁','C':'𝐂','D':'𝐃','E':'𝐄','F':'𝐅','G':'𝐆','H':'𝐇','I':'𝐈','J':'𝐉','K':'𝐊','L':'𝐋','M':'𝐌','N':'𝐍','O':'𝐎','P':'𝐏','Q':'𝐐','R':'𝐑','S':'𝐒','T':'𝐓','U':'𝐔','V':'𝐕','W':'𝐖','X':'𝐗','Y':'𝐘','Z':'𝐙'}
    res = "".join([f"َِ{mapping.get(c, c)}" for c in name])
    return f"𓏺 {res} ."

def style_12(name):
    mapping = {'a':'𝑎','b':'𝑏','c':'𝑐','d':'𝑑','e':'𝑒','f':'𝑓','g':'𝑔','h':'ℎ','i':'𝑖','j':'𝑗','k':'𝑘','l':'𝑙','m':'𝑚','n':'𝑛','o':'𝑜','p':'𝑝','q':'𝑞','r':'𝑟','s':'𝑠','t':'𝑡','u':'𝑢','v':'𝑣','w':'𝑤','x':'𝑥','y':'𝑦','z':'𝑧','A':'𝐴','B':'𝐵','C':'𝐶','D':'𝐷','E':'𝐸','F':'𝐹','G':'𝐺','H':'𝐻','I':'𝐼','J':'𝐽','K':'𝐾','L':'𝐿','M':'𝑀','N':'𝑁','O':'𝑂','P':'𝑃','Q':'𝑄','R':'𝑅','S':'𝑆','T':'𝑇','U':'𝑈','V':'𝑉','W':'𝑊','X':'𝑋','Y':'𝑌','Z':'𝑍'}
    res = "".join([f"َِ{mapping.get(c, c)}" for c in name])
    return f"𓏺 {res} ."

CUSTOM_STYLES_NEW = [style_1, style_2, style_3, style_4, style_5, style_6, style_7, style_8, style_9, style_10, style_11, style_12]

# ==========================================
# 4. دوال الواجهات (Keyboards)
# ==========================================

def kb_welcome():
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("(: English 🧘‍♂️ :)", callback_data='start_english'),
            InlineKeyboardButton("(: Special English :)", callback_data='start_special')
        ],
        [InlineKeyboardButton("(: Arabic Zakhrafa :)", callback_data='start_arabic')],
        [InlineKeyboardButton("(: Numbers :)", callback_data='start_numbers')],
        [InlineKeyboardButton("(: Symbols :)", callback_data='start_symbols')],
        [InlineKeyboardButton("دليل الاستخدام", callback_data='guide')],
        [InlineKeyboardButton("معلومات البوت", callback_data='info')]
    ])

def kb_back_to_welcome():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("العودة 🚫", callback_data='back_home')]
    ])

def kb_request_name():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("العودة 🚫", callback_data='back_home')]
    ])

def kb_zakhrafa_card():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("طلب اسم جديد", callback_data='back_home'), InlineKeyboardButton("رجوع للقائمة", callback_data='back_home')],
        [InlineKeyboardButton("حذف الكليشة", callback_data='delete_card')]
    ])

# ==========================================
# 5. دوال المعالجة الأساسية
# ==========================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        await update.message.delete()
    except Exception:
        pass
    
    try:
        await context.bot.delete_message(chat_id=update.effective_chat.id, message_id=update.message.message_id - 1)
    except Exception:
        pass
    
    context.user_data.pop('style_type', None)
    context.user_data.pop('request_msg_id', None)
    
    user = update.effective_user
    user_mention = f'<a href="tg://user?id={user.id}">{html.escape(user.first_name)}</a>'
    text = WELCOME_TEXT.format(user_mention=user_mention)
    
    await context.bot.send_message(chat_id=update.effective_chat.id, text=text, reply_markup=kb_welcome(), parse_mode='HTML')

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    chat_id = query.message.chat_id

    try:
        await query.message.delete()
    except Exception:
        pass

    if data == 'start_english':
        context.user_data['style_type'] = 'english'
        msg = await context.bot.send_message(chat_id=chat_id, text="<b>النظام الأول (English)</b>\n\nأرسل الاسم الآن للبدء.\nمثال: <code>Hasan</code>\n\nإذا أردت التراجع، اضغط على زر (العودة 🚫).", reply_markup=kb_request_name(), parse_mode='HTML')
        context.user_data['request_msg_id'] = msg.message_id
    
    elif data == 'start_special':
        context.user_data['style_type'] = 'special'
        msg = await context.bot.send_message(chat_id=chat_id, text="<b>النظام الثاني (Special English)</b>\n\nأرسل الاسم الآن للبدء.\nمثال: <code>ToMe</code>\n\nإذا أردت التراجع، اضغط على زر (العودة 🚫).", reply_markup=kb_request_name(), parse_mode='HTML')
        context.user_data['request_msg_id'] = msg.message_id

    elif data == 'start_arabic':
        context.user_data['style_type'] = 'arabic'
        msg = await context.bot.send_message(chat_id=chat_id, text="<b>النظام الثالث (Arabic)</b>\n\nأرسل الاسم باللغة العربية للبدء.\nمثال: <code>حبيبي</code>\n\nإذا أردت التراجع، اضغط على زر (العودة 🚫).", reply_markup=kb_request_name(), parse_mode='HTML')
        context.user_data['request_msg_id'] = msg.message_id

    elif data == 'start_numbers':
        context.user_data['style_type'] = 'numbers'
        msg = await context.bot.send_message(chat_id=chat_id, text="<b>النظام الرابع (Numbers)</b>\n\nأرسل الأرقام للبدء.\nمثال: <code>1234567890</code>\n\nإذا أردت التراجع، اضغط على زر (العودة 🚫).", reply_markup=kb_request_name(), parse_mode='HTML')
        context.user_data['request_msg_id'] = msg.message_id

    elif data == 'start_symbols':
        context.user_data['symbols_page'] = 0
        await send_symbols_page(query, context, 0)

    elif data == 'back_home':
        context.user_data.pop('style_type', None)
        context.user_data.pop('request_msg_id', None)
        
        user = update.effective_user
        user_mention = f'<a href="tg://user?id={user.id}">{html.escape(user.first_name)}</a>'
        text = WELCOME_TEXT.format(user_mention=user_mention)
        await context.bot.send_message(chat_id=chat_id, text=text, reply_markup=kb_welcome(), parse_mode='HTML')

    elif data == 'guide':
        await context.bot.send_message(chat_id=chat_id, text=TEXTS["guide"], reply_markup=kb_back_to_welcome(), parse_mode='HTML')
    
    elif data == 'info':
        await context.bot.send_message(chat_id=chat_id, text=TEXTS["info"], reply_markup=kb_back_to_welcome(), parse_mode='HTML')

    elif data == 'delete_card':
        pass
        
    elif data.startswith('sym_'):
        page = int(data.split('_')[1])
        await send_symbols_page(query, context, page)
        # ==========================================
# 6. الأنظمة الإضافية (عربي، أرقام، رموز)
# ==========================================

# دوال زخرفة الأرقام
def num_bold(t): return t.translate(str.maketrans("0123456789", "𝟎𝟏𝟐𝟑𝟒𝟓𝟔𝟕𝟖𝟗"))
def num_double(t): return t.translate(str.maketrans("0123456789", "𝟘𝟙𝟚𝟛𝟜𝟝𝟞𝟟𝟠𝟡"))
def num_sans(t): return t.translate(str.maketrans("0123456789", "𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵"))
def num_circled(t): return t.translate(str.maketrans("0123456789", "⓪①②③④⑤⑥⑦⑧⑨"))
def num_parenthesized(t): return t.translate(str.maketrans("0123456789", "⑴⑵⑶⑷⑸⑹⑺⑻⑼⑽"))
def num_roman(t):
    roman_map = {1000:'M',900:'CM',500:'D',400:'CD',100:'C',90:'XC',50:'L',40:'XL',10:'X',9:'IX',5:'V',4:'IV',1:'I'}
    if not t.isdigit(): return t
    num = int(t)
    if num > 3999: return t
    res = ''
    for value, numeral in roman_map.items():
        while num >= value:
            res += numeral
            num -= value
    return res
def num_dots(t): return ''.join([f"{c}." for c in t])
def num_commas(t): return ''.join([f"{c}," for c in t])

NUMBER_STYLES = [
    num_bold, num_double, num_sans, num_circled, num_parenthesized,
    num_roman, num_dots, num_commas
]

# دوال الزخرفة العربية (أمثلة)
def arabic_style_1(t):
    mapping = {'ا': 'ٱ', 'ب': 'ب', 'ت': 'ت', 'ث': 'ث', 'ج': 'ج', 'ح': 'ح', 'خ': 'خ', 'د': 'د', 'ذ': 'ذ', 'ر': 'ر', 'ز': 'ز', 'س': 'س', 'ش': 'ش', 'ص': 'ص', 'ض': 'ض', 'ط': 'ط', 'ظ': 'ظ', 'ع': 'ع', 'غ': 'غ', 'ف': 'ف', 'ق': 'ق', 'ك': 'ك', 'ل': 'ل', 'م': 'م', 'ن': 'ن', 'ه': 'ه', 'و': 'و', 'ي': 'ي', ' ': ' '}
    return " ".join([mapping.get(c, c) for c in t])

def arabic_style_2(t):
    return t.replace(" ", " ۣ ")

ARABIC_STYLES = [arabic_style_1, arabic_style_2]

# قائمة الرموز (مقسمة لصفحات)
SYMBOLS = [
    "™", "♭", "★", "♦", "♣", "♠", "©", "®", "§", "¥", "€", "£", "₩", "₽", "∆", "∑", "∞", "☼",
    "☻", "☺", "☹", "☠", "☢", "☣", "☮", "☯", "☸", "☹", "☺", "☻", "☼", "☽", "☾", "♈", "♉", "♊",
    "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓", "♔", "♕", "♖", "♗", "♘", "♙", "♚", "♛", "♜",
    "♝", "♞", "♟", "♤", "♡", "♢", "♧", "♨", "♩", "♪", "♫", "♬", "♭", "♮", "♯", "⚀", "⚁", "⚂",
    "⚃", "⚄", "⚅", "⚐", "⚑", "⚔", "⚖", "⚗", "⚙", "⚚", "⚛", "⚜", "⚝", "⚞", "⚟", "⚠", "⚡",
    "⚢", "⚣", "⚤", "⚥", "⚦", "⚧", "⚨", "⚩", "⚪", "⚫", "⚬", "⚭", "⚮", "⚯", "⚰", "⚱", "⚲",
    "⚳", "⚴", "⚵", "⚶", "⚷", "⚸", "⚹", "⚺", "⚻", "⚼", "⚽", "⚾", "⚿", "⛀", "⛁", "⛂", "⛃",
    "⛄", "⛅", "⛆", "⛇", "⛈", "⛉", "⛊", "⛋", "⛌", "⛍", "⛎", "⛏", "⛐", "⛑", "⛒", "⛓", "⛔",
    "⛕", "⛖", "⛗", "⛘", "⛙", "⛚", "⛛", "⛜", "⛝", "⛞", "⛟", "⛠", "⛡", "⛢", "⛣", "⛤", "⛥",
    "⛦", "⛧", "⛨", "⛩", "⛪", "⛫", "⛬", "⛭", "⛮", "⛯", "⛰", "⛱", "⛲", "⛳", "⛴", "⛵", "⛶",
    "⛷", "⛸", "⛹", "⛺", "⛻", "⛼", "⛽", "⛾", "⛿", "✁", "✂", "✃", "✄", "✅", "✆", "✇", "✈",
    "✉", "✊", "✋", "✌", "✍", "✎", "✏", "✐", "✑", "✒", "✓", "✔", "✕", "✖", "✗", "✘", "✙",
    "✚", "✛", "✜", "✝", "✞", "✟", "✠", "✡", "✢", "✣", "✤", "✥", "✦", "✧", "✨", "✩", "✪",
    "✫", "✬", "✭", "✮", "✯", "✰", "✱", "✲", "✳", "✴", "✵", "✶", "✷", "✸", "✹", "✺", "✻",
    "✼", "✽", "✾", "✿", "❀", "❁", "❂", "❃", "❄", "❅", "❆", "❇", "❈", "❉", "❊", "❋", "❌",
    "❍", "❎", "❏", "❐", "❑", "❒", "❓", "❔", "❕", "❗", "❖", "❘", "❙", "❚", "❛", "❜", "❝",
    "❞", "❟", "❠", "❡", "❢", "❣", "❤", "❥", "❦", "❧", "❨", "❩", "❪", "❫", "❬", "❭", "❮",
    "❯", "❰", "❱", "❲", "❳", "❴", "❵", "❶", "❷", "❸", "❹", "❺", "❻", "❼", "❽", "❾", "❿"
]

def get_symbols_page(page):
    items_per_page = 30
    start = page * items_per_page
    end = start + items_per_page
    current_symbols = SYMBOLS[start:end]
    
    text = "<b>الرموز الخاصة</b>\n\n"
    text += " ".join(current_symbols)
    text += f"\n\n<i>الصفحة {page + 1}</i>"
    
    buttons = []
    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton("⬅️ السابق", callback_data=f'sym_{page - 1}'))
    if end < len(SYMBOLS):
        nav_row.append(InlineKeyboardButton("التالي ➡️", callback_data=f'sym_{page + 1}'))
        
    if nav_row:
        buttons.append(nav_row)
        
    buttons.append([InlineKeyboardButton("العودة 🚫", callback_data='back_home')])
    
    return text, InlineKeyboardMarkup(buttons)

async def send_symbols_page(query, context, page):
    text, keyboard = get_symbols_page(page)
    await context.bot.send_message(chat_id=query.message.chat_id, text=text, reply_markup=keyboard, parse_mode='HTML')

# ==========================================
# 7. دالة معالجة النصوص (توزيع الأنظمة)
# ==========================================

async def handle_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    
    if 'style_type' not in context.user_data:
        return

    try:
        await update.message.delete()
    except Exception:
        pass

    if 'request_msg_id' in context.user_data:
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=context.user_data['request_msg_id'])
        except Exception:
            pass

    name = update.message.text.strip()
    if not name:
        return

    wait_msg = await context.bot.send_message(chat_id=chat_id, text="<i>جاري توليد الزخارف، يرجى الانتظار...</i>", parse_mode='HTML')
    
    card_text = f"<b>النص:</b> {name}\n\n"
    style_type = context.user_data.get('style_type', 'english')
    
    if style_type == 'english':
        for i, style_func in enumerate(ENGLISH_STYLES_OLD):
            card_text += f"{i+1}. <code>{style_func(name)}</code>\n"
            
    elif style_type == 'special':
        for i, style_func in enumerate(CUSTOM_STYLES_NEW):
            card_text += f"{i+1}. <code>{style_func(name)}</code>\n"

    elif style_type == 'arabic':
        for i, style_func in enumerate(ARABIC_STYLES):
            card_text += f"{i+1}. <code>{style_func(name)}</code>\n"

    elif style_type == 'numbers':
        for i, style_func in enumerate(NUMBER_STYLES):
            card_text += f"{i+1}. <code>{style_func(name)}</code>\n"

    card_text += "\n<i>اضغط على أي زخرفة لنسخها منفردة.</i>"
    
    try:
        await wait_msg.delete()
    except Exception:
        pass
        
    await context.bot.send_message(chat_id=chat_id, text=card_text, reply_markup=kb_zakhrafa_card(), parse_mode='HTML')
    
    context.user_data.pop('style_type', None)
    context.user_data.pop('request_msg_id', None)

# ==========================================
# 8. التشغيل الرئيسي
# ==========================================
def main():
    application = ApplicationBuilder().token(TOKEN).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_name))
    application.add_handler(CallbackQueryHandler(button_handler))
    
    logger.info("بوت الزخرفة الشامل يعمل الآن...")
    application.run_polling()

if __name__ == '__main__':
    main()
