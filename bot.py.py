import json, random
from telegram import Update, ChatPermissions
from telegram.ext import ApplicationBuilder, MessageHandler, ChatMemberHandler, filters, ContextTypes

BOT_TOKEN = "7349363422:AAFwq_Map_5mYlmOfVx4UMKmOi-Vxb-RCr0"

# -------------------------------
# فایل برای ذخیره لیست کلمات ممنوعه
BANNED_FILE = "banned_words.json"
MESSAGES_FILE = "messages_count.json"

def load_json(file, default):
    try:
        with open(file, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return default

def save_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

BANNED_WORDS = load_json(BANNED_FILE, ["spam", "http://", "https://"])
MESSAGES_COUNT = load_json(MESSAGES_FILE, {})

# -------------------------------
# لیست فال حافظ
HAFEZ = [
    "به یاد یار و دیارم، همیشه می‌گریم...",
    "دوش دیدم که ملایک در میخانه زدند...",
    "صلاح کار کجا و من خراب کجا...",
    "هر آن که جانب اهل خدا نگه دارد...",
    "اگر آن ترک شیرازی به دست آرد دل ما را...",
    "به تماشای تو مشغولم و دگر یادم نیست..."
]

# -------------------------------
# خوشامدگویی
async def welcome(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.chat_member.new_chat_member:
        user = update.chat_member.new_chat_member.user
        await update.effective_chat.send_message(f"👋 سلام {user.mention_html()} خوش اومدی!", parse_mode="HTML")

# -------------------------------
# بررسی ادمین بودن
async def is_admin(update: Update):
    member = await update.effective_chat.get_member(update.effective_user.id)
    return member.status in ("administrator", "creator")

# -------------------------------
# پردازش پیام‌ها
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global BANNED_WORDS, MESSAGES_COUNT
    text = update.message.text.strip()

    user_id = str(update.effective_user.id)
    user_name = update.effective_user.first_name

    # شمارش پیام‌های کاربر
    MESSAGES_COUNT[user_id] = MESSAGES_COUNT.get(user_id, 0) + 1
    save_json(MESSAGES_FILE, MESSAGES_COUNT)

    # 🔹 دستور "سیک" → اخراج کاربر
    if text.startswith("سیک") and update.message.reply_to_message:
        if not await is_admin(update):
            return await update.message.reply_text("⛔ فقط ادمین‌ها می‌تونن اخراج کنن.")
        user_id = update.message.reply_to_message.from_user.id
        await context.bot.ban_chat_member(update.effective_chat.id, user_id)
        return await update.message.reply_text("✅ کاربر اخراج شد.")

    # 🔹 دستور "خفه" → سکوت کاربر
    if text.startswith("خفه") and update.message.reply_to_message:
        if not await is_admin(update):
            return await update.message.reply_text("⛔ فقط ادمین‌ها می‌تونن سایلنت کنن.")
        user_id = update.message.reply_to_message.from_user.id
        await context.bot.restrict_chat_member(
            update.effective_chat.id,
            user_id,
            ChatPermissions(can_send_messages=False)
        )
        return await update.message.reply_text("🔇 کاربر سایلنت شد.")

    # 🔹 دستور "ممنوعه <کلمه>" → افزودن
    if text.startswith("ممنوعه "):
        if not await is_admin(update):
            return await update.message.reply_text("⛔ فقط ادمین‌ها می‌تونن کلمه ممنوعه اضافه کنن.")
        word = text.replace("ممنوعه", "").strip().lower()
        BANNED_WORDS.append(word)
        save_json(BANNED_FILE, BANNED_WORDS)
        return await update.message.reply_text(f"🚫 کلمه '{word}' به لیست ممنوعه اضافه شد.")

    # 🔹 دستور "حذف ممنوعه <کلمه>" → حذف
    if text.startswith("حذف ممنوعه "):
        if not await is_admin(update):
            return await update.message.reply_text("⛔ فقط ادمین‌ها می‌تونن حذف کنن.")
        word = text.replace("حذف ممنوعه", "").strip().lower()
        if word in BANNED_WORDS:
            BANNED_WORDS.remove(word)
            save_json(BANNED_FILE, BANNED_WORDS)
            return await update.message.reply_text(f"🗑 کلمه '{word}' از لیست ممنوعه حذف شد.")
        else:
            return await update.message.reply_text("❌ این کلمه در لیست نبود.")

    # 🔹 دستور "فال" → فال حافظ
    if text.startswith("فال"):
        return await update.message.reply_text("📖 " + random.choice(HAFEZ))

    # 🔹 دستور "وضعیت" → تعداد پیام‌ها
    if text.startswith("وضعیت"):
        result = "📊 وضعیت تعداد پیام‌های اعضا:\n\n"
        for uid, count in MESSAGES_COUNT.items():
            try:
                member = await update.effective_chat.get_member(int(uid))
                name = member.user.first_name
            except:
                name = f"کاربر {uid}"
            result += f"👤 {name}: {count} پیام\n"
        return await update.message.reply_text(result)

    # 🔹 دستور "شروع" → نمایش دستورات
    if text.startswith("شروع"):
        return await update.message.reply_text(
            "🤖 دستورات ربات:\n\n"
            "📌 'سیک' + ریپلای = اخراج کاربر\n"
            "📌 'خفه' + ریپلای = سکوت کاربر\n"
            "📌 'ممنوعه <کلمه>' = اضافه کردن کلمه به لیست ممنوعه\n"
            "📌 'حذف ممنوعه <کلمه>' = حذف کلمه از لیست ممنوعه\n"
            "📌 'فال' = ارسال فال حافظ\n"
            "📌 'وضعیت' = تعداد پیام‌های اعضا\n"
            "📌 'شروع' = نمایش دستورات\n"
        )

    # 🔹 فیلتر کلمات ممنوعه
    lower_text = text.lower()
    if any(word in lower_text for word in BANNED_WORDS):
        await update.message.delete()
        await update.effective_chat.send_message("🚫 پیام نامناسب حذف شد.")

# -------------------------------
# اجرای ربات
app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))
app.add_handler(ChatMemberHandler(welcome, ChatMemberHandler.CHAT_MEMBER))

print("✅ ربات پیشرفته فارسی اجرا شد...")
app.run_polling()
