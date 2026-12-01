import asyncio
import logging
import os
import random
import re
import string
from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import (
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    FSInputFile,
    URLInputFile,
)

# إعدادات البوت - يقرأ التوكن من إعدادات Render بأمان
API_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = 667318787

# إعدادات شام كاش
SHAMCASH_ADDRESS = "348d6e79d3ea4b65b5d298ee830e2dee"
SHAMCASH_OWNER = '"" احمد عبد الوهاب مرهج ""'
SHAMCASH_QR_PATH = "shamcash_qr.png"
SHAMCASH_QR_URL = ""
SHAMCASH_LINK = ""

SHAMCASH_CAPTION = (
    "🔐 <b>شحن عبر شام كاش Auto</b>\n\n"
    "📥 <b>عنوان الاستلام</b> 👇 انقر على العنوان للنسخ\n\n"
    "<code>" + SHAMCASH_ADDRESS + "</code>\n\n"
    "👤 <b>العنوان :</b>   " + SHAMCASH_OWNER + "\n\n"
    "⚠️ يمكنك تحويل سوري أو دولار وسيتعرف البوت على العملة تلقائيا.\n"
    "بعد التحويل أرسل رقم العملية هنا.\n\n"
    "💱 <b>سعر الصرف:</b> 146 ل.س جديدة\n"
    "⚠️ تأكد من مطابقة العنوان قبل تأكيد التحويل.\n\n"
    "💳 <b>الحد الأدنى للشحن:</b> 100 ل.س جديدة\n"
    "💵 <b>الحد الأدنى بالدولار:</b> 0.68 USD"
)

# إعدادات سيرياتل كاش
SYRIATEL_SECRET_CODE = "62661123"
SYRIATEL_MIN_AMOUNT = 100

SYRIATEL_STEP1_CAPTION = (
    "📱 <b>شحن عبر سيرياتل كاش</b>\n\n"
    "أرسل المبلغ الذي تريد تحويله.\n"
    "الحد الأدنى: 100 ليرة سورية جديدة."
)

# إعدادات USDT
USDT_ADDRESS = "TN8AEjhA22WUYHtp2MwCsKeyRqgGbaoLHw"

USDT_CAPTION = (
    "💎 <b>شحن عبر عملات رقمية (USDT)</b>\n\n"
    "📥 <b>عنوان الاستلام (TRC20)</b> 👇 انقر على العنوان للنسخ\n\n"
    "<code>" + USDT_ADDRESS + "</code>\n\n"
    "⚠️ تأكد من مطابقة العنوان والشبكة قبل التحويل.\n"
    "بعد التحويل أرسل هاش المعاملة (TxID) أو رقم العملية هنا."
)

# إعدادات منصة Texas4win
TEXAS_PLATFORM_URL = "/https://m.texas4win30.com"

logging.basicConfig(level=logging.INFO)

bot = Bot(
    token=API_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML),
)
dp = Dispatcher()

user_states: dict[int, str] = {}
user_temp_data: dict[int, dict] = {}
user_accounts: dict[int, dict] = {}

main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎮 إنشاء وشحن حساب")],
        [
            KeyboardButton(text="💰 شحن رصيد إلى البوت"),
            KeyboardButton(text="💸 سحب رصيد من البوت"),
        ],
        [
            KeyboardButton(text="🎁 إهداء رصيد"),
            KeyboardButton(text="🎟️ استرداد كود هدية"),
        ],
        [KeyboardButton(text="📦 السجل")],
        [
            KeyboardButton(text="📞 الدعم"),
            KeyboardButton(text="📝 رسالة للإدارة"),
        ],
        [KeyboardButton(text="🎡 عجلة الحظ")],
        [KeyboardButton(text="🎲 الألعاب")],
    ],
    resize_keyboard=True,
)

deposit_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🔑 شام كاش (USD , SYP) Auto")],
        [KeyboardButton(text="📱 سيرياتل كاش")],
        [KeyboardButton(text="💎 عملات رقمية USDT")],
        [KeyboardButton(text="⬅️ القائمة الرئيسية BACK")],
    ],
    resize_keyboard=True,
)

texas_account_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="⚡ شحن كامل الرصيد الى Texas4win")],
        [
            KeyboardButton(text="📥 شحن الى Texas4win"),
            KeyboardButton(text="📤 سحب من Texas4win"),
        ],
        [KeyboardButton(text="🗑️ حذف حساب Texas4win")],
        [KeyboardButton(text="🎲 دخول تلقائي Texas4win")],
        [KeyboardButton(text="⬅️ القائمة الرئيسية BACK")],
    ],
    resize_keyboard=True,
)


def generate_texas_credentials() -> tuple[str, str]:
    username = "pro-" + "".join(
        random.choices(string.ascii_lowercase + string.digits, k=8)
    )
    password = "".join(
        random.choices(string.ascii_lowercase + string.digits, k=6)
    )
    return username, password


def get_shamcash_inline_menu():
    if not SHAMCASH_LINK:
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💳 فتح رابط شام كاش", url=SHAMCASH_LINK)]
        ]
    )


def get_channel_inline_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="🌟 اضغط هنا للانضمام إلى العرض الملكي",
                    url="https://t.me/YourChannelLink",
                )
            ]
        ]
    )


async def notify_admin(message: types.Message, header: str, details: str):
    if not ADMIN_ID:
        return
    username = (
        "@" + message.from_user.username
        if message.from_user.username
        else "لا يوجد معرف"
    )
    body = (
        header + "\n"
        "👤 الاسم: " + str(message.from_user.full_name) + "\n"
        "🔗 المعرف: " + username + "\n"
        "🆔 الآيدي: <code>" + str(message.from_user.id) + "</code>\n"
        + details
    )
    await bot.send_message(ADMIN_ID, body)


@dp.message(Command("start"))
async def send_welcome(message: types.Message):
    user_id = message.from_user.id
    user_states.pop(user_id, None)
    user_name = message.from_user.first_name or "المشترك"

    ad_text = (
        "📢 <b>إعلان مميز:</b>\n"
        "تميز مع خدماتنا الحصرية وبونص ملكي مباشر يصل إلى 15% 💙\n"
        "عمولة السحب لدينا 0% بشكل دائم.\n"
    )
    await message.answer(ad_text, reply_markup=get_channel_inline_menu())

    welcome_text = (
        "أهلاً بك يا <b>" + user_name + "</b> في بوت الخدمات الشامل 🚀\n"
        "يرجى استخدام الأزرار أدناه للتحكم بحسابك وتنفيذ العمليات:"
    )
    await message.answer(welcome_text, reply_markup=main_menu)


@dp.message(Command("myid"))
async def send_my_id(message: types.Message):
    await message.answer(
        "🆔 معرف حسابك (User ID): <code>"
        + str(message.from_user.id)
        + "</code>\n"
        "انسخ هذا الرقم وضعه في متغير <code>ADMIN_ID</code> داخل الكود."
    )


@dp.message()
async def handle_messages(message: types.Message):
    if not message.text:
        return

    text = message.text.strip()
    user_id = message.from_user.id

    # 1. معالجة ردود الأدمن عبر البوت
    if ADMIN_ID and user_id == ADMIN_ID:
        target_id = None
        reply_body = None

        if message.reply_to_message and message.reply_to_message.text:
            match = re.search(r"الآيدي:\s*(\d+)", message.reply_to_message.text)
            if match:
                target_id = int(match.group(1))
                reply_body = text

        if target_id is None and text.startswith("رد "):
            parts = text.split(maxsplit=2)
            if len(parts) == 3 and parts[1].isdigit():
                target_id = int(parts[1])
                reply_body = parts[2]

        if target_id is not None and reply_body:
            try:
                await bot.send_message(
                    target_id,
                    "📩 <b>رد من الإدارة:</b>\n\n" + reply_body,
                )
                await message.answer(
                    "✅ تم إرسال ردك بنجاح إلى المستخدم <code>"
                    + str(target_id)
                    + "</code>."
                )
            except Exception as e:
                await message.answer("⚠️ تعذر إرسال الرد للمستخدم: " + str(e))
            return

    # 2. أزرار التنقل الرئيسية
    if text in ("⬅️ القائمة الرئيسية BACK", "⬅️ رجوع BACK"):
        user_states.pop(user_id, None)
        await message.answer("تم الرجوع إلى القائمة الرئيسية:", reply_markup=main_menu)
        return

    if text == "💰 شحن رصيد إلى البوت":
        user_states.pop(user_id, None)
        await message.answer(
            "📥 <b>شحن الرصيد</b>\n\n"
            "اختر طريقة الشحن المناسبة.\n"
            "سيتم التحقق تلقائياً بعد وصول الحوالة.",
            reply_markup=deposit_menu,
        )
        return

    if text == "🔑 شام كاش (USD , SYP) Auto":
        user_states[user_id] = "awaiting_shamcash_tx"
        markup = get_shamcash_inline_menu()

        if os.path.exists(SHAMCASH_QR_PATH):
            await message.answer_photo(
                photo=FSInputFile(SHAMCASH_QR_PATH),
                caption=SHAMCASH_CAPTION,
                reply_markup=markup,
            )
        elif SHAMCASH_QR_URL:
            await message.answer_photo(
                photo=URLInputFile(SHAMCASH_QR_URL),
                caption=SHAMCASH_CAPTION,
                reply_markup=markup,
            )
        else:
            await message.answer(SHAMCASH_CAPTION, reply_markup=markup)
        return

    if text == "📱 سيرياتل كاش":
        user_states[user_id] = "awaiting_syriatel_amount"
        await message.answer(SYRIATEL_STEP1_CAPTION)
        return

    if text == "💎 عملات رقمية USDT":
        user_states[user_id] = "awaiting_usdt_tx"
        await message.answer(USDT_CAPTION)
        return

    if text == "📝 رسالة للإدارة":
        user_states[user_id] = "awaiting_admin_message"
        await message.answer(
            "✍️ اكتب رسالتك أو شكواك، وسيتم إرسالها فوراً إلى الإدارة:"
        )
        return

    if text == "📞 الدعم":
        user_states.pop(user_id, None)
        await message.answer(
            "📞 <b>الدعم الفني</b>\n\n"
            "للتواصل مع الإدارة، اضغط على زر <b>«📝 رسالة للإدارة»</b> واكتب رسالتك."
        )
        return

    # 3. معالجة الحالات النشطة
    current_state = user_states.get(user_id)

    if current_state == "awaiting_syriatel_amount":
        if not text.isdigit() or int(text) < SYRIATEL_MIN_AMOUNT:
            await message.answer(
                "⚠️ يرجى إدخال مبلغ رقمي صحيح لا يقل عن <b>"
                + str(SYRIATEL_MIN_AMOUNT)
                + "</b> ل.س جديدة."
            )
            return

        amount = int(text)
        user_temp_data[user_id] = {"syriatel_amount": amount}
        user_states[user_id] = "awaiting_syriatel_tx"

        step2_text = (
            "📱 <b>شحن عبر سيرياتل كاش</b>\n\n"
            "المبلغ المطلوب: <b>" + str(amount) + " ل.س جديدة</b>\n\n"
            "🔑 <b>الكود السري:</b>\n"
            "<code>" + SYRIATEL_SECRET_CODE + "</code>\n\n"
            "🔺 انتباه:حوّل المبلغ إلى هذا الكود بطريقة التحويل اليدوي.\n"
            "بعد التحويل أرسل رقم العملية هنا."
        )
        await message.answer(step2_text)
        return

    if current_state == "awaiting_syriatel_tx":
        amount = user_temp_data.get(user_id, {}).get("syriatel_amount", 0)
        user_states.pop(user_id, None)
        user_temp_data.pop(user_id, None)

        await message.answer(
            "✅ تم استلام رقم العملية بنجاح:\n<code>"
            + text
            + "</code>\n"
            "💵 المبلغ: <b>"
            + str(amount)
            + " ل.س جديدة</b>\n\n"
            "⏳ جاري التحقق من الحوالة وإضافة الرصيد إلى حسابك."
        )
        await notify_admin(
            message,
            "🔔 <b>طلب شحن سيرياتل كاش جديد</b>",
            "💵 المبلغ: <b>"
            + str(amount)
            + " ل.س جديدة</b>\n🧾 رقم العملية: <code>"
            + text
            + "</code>",
        )
        return

    if current_state == "awaiting_shamcash_tx":
        user_states.pop(user_id, None)
        await message.answer(
            "✅ تم استلام رقم العملية بنجاح:\n<code>"
            + text
            + "</code>\n\n"
            "⏳ جاري التحقق من الحوالة وإضافة الرصيد إلى حسابك."
        )
        await notify_admin(
            message,
            "🔔 <b>طلب شحن شام كاش جديد</b>",
            "🧾 رقم العملية: <code>" + text + "</code>",
        )
        return

    if current_state == "awaiting_usdt_tx":
        user_states.pop(user_id, None)
        await message.answer(
            "✅ تم استلام هاش المعاملة (TxID) بنجاح:\n<code>"
            + text
            + "</code>\n\n"
            "⏳ جاري التحقق من التحويل وإضافة الرصيد إلى حسابك."
        )
        await notify_admin(
            message,
            "🔔 <b>طلب شحن USDT جديد</b>",
            "💎 هاش المعاملة: <code>" + text + "</code>",
        )
        return

    if current_state == "awaiting_admin_message":
        user_states.pop(user_id, None)
        await message.answer(
            "✅ تم إرسال رسالتك إلى الإدارة بنجاح، وسيتم الرد عليك عبر البوت."
        )
        await notify_admin(
            message,
            "📩 <b>رسالة جديدة للإدارة</b>",
            "💬 الرسالة:\n" + text,
        )
        return

    # 4. باقي الأزرار
    if text == "🎮 إنشاء وشحن حساب":
        user_states.pop(user_id, None)
        if user_id not in user_accounts:
            acc_username, password = generate_texas_credentials()
            user_accounts[user_id] = {"username": acc_username, "password": password}
        else:
            acc_username = user_accounts[user_id]["username"]
            password = user_accounts[user_id]["password"]

        account_msg = (
            "🎮 <b>حساب Texas4win</b>\n\n"
            "🔗 <b>رابط المنصة:</b> " + TEXAS_PLATFORM_URL + "\n"
            "👤 <b>اسم المستخدم:</b> <code>" + acc_username + "</code>\n"
            "🔑 <b>كلمة المرور:</b> <code>" + password + "</code>\n\n"
            "📌 اضغط زر دخول تلقائي Texas4win للعب مباشرة."
        )
        await message.answer(account_msg, reply_markup=texas_account_menu)
    elif text == "⚡ شحن كامل الرصيد الى Texas4win":
        await message.answer(
            "⚡ جاري تحويل كامل رصيد البوت إلى حساب Texas4win الخاص بك..."
        )
    elif text == "📥 شحن الى Texas4win":
        await message.answer("📥 أرسل المبلغ الذي تريد شحنه إلى حساب Texas4win:")
    elif text == "📤 سحب من Texas4win":
        await message.answer("📤 أرسل المبلغ الذي تريد سحبه من حساب Texas4win:")
    elif text == "🗑️ حذف حساب Texas4win":
        user_accounts.pop(user_id, None)
        await message.answer("🗑️ تم حذف حساب Texas4win بنجاح.", reply_markup=main_menu)
    elif text == "🎲 دخول تلقائي Texas4win":
        acc = user_accounts.get(user_id)
        if not acc:
            acc_username, password = generate_texas_credentials()
            acc = {"username": acc_username, "password": password}
            user_accounts[user_id] = acc
        await message.answer(
            "🎲 <b>دخول تلقائي Texas4win</b>\n\n"
            "🔗 الرابط: " + TEXAS_PLATFORM_URL + "\n"
            "👤 اسم المستخدم: <code>" + acc["username"] + "</code>\n"
            "🔑 كلمة المرور: <code>" + acc["password"] + "</code>"
        )
    elif text in ("🎡 عجلة الحظ", "🎡 لف العجلة الآن"):
        await message.answer(
            "🎡 <b>لقد حصلت على لفة مجانية</b>\nقم بلف العجلة الآن... حظاً موفقاً! 🎰"
        )
    elif text == "💸 سحب رصيد من البوت":
        await message.answer("💵 رصيدك الحالي غير كافٍ للسحب.")
    elif text == "🎁 إهداء رصيد":
        await message.answer(
            "🎁 أرسل آيدي (ID) الشخص الذي تريد إهداءه الرصيد والمبلغ:"
        )
    elif text == "🎟️ استرداد كود هدية":
        await message.answer(
            "🎟️ أرسل كود الهدية (Promo Code) هنا ليتم إضافته لرصيدك فوراً:"
        )
    elif text == "📦 السجل":
        await message.answer(
            "📦 سجل عملياتك الأخيرة:\n- لا توجد عمليات مسجلة حتى الآن."
        )
    elif text == "🎲 الألعاب":
        await message.answer("🎲 اختر اللعبة التي ترغب بتجربتها الآن:")
    else:
        await message.answer(
            "عذراً، لم أفهم هذا الطلب: " + text + ". يرجى استخدام الأزرار المتاحة."
        )


async def main():
    print("البوت يعمل الآن بنجاح...")
    await dp.start_polling(bot)


if __name__ == "__main__":

import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

class HealthServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"OK")
    def log_message(self, format, *args):
        pass

def run_health_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthServer)
    server.serve_forever()

if __name__ == "__main__":
    threading.Thread(target=run_health_server, daemon=True).start()
    asyncio.run(main())
