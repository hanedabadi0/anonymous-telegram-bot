from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
import os
import time

TOKEN = os.getenv("8926537766:AAEBc1u4flbjiT6hdOcknZnIEBah_2i5T0Y")

GROUP_ID = -1003980369312

SPAM_DELAY = 10
last_message_time = {}

allowed_users = set()

keyboard = ReplyKeyboardMarkup(
    [["📩 ارسال پیام ناشناس"]],
    resize_keyboard=True
)

WELCOME_TEXT = """
📨 به سامانه پیام ناشناس خوش آمدید

برای ارسال پیام ناشناس روی دکمه زیر بزنید.
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        WELCOME_TEXT,
        reply_markup=keyboard
    )

async def send_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    current_time = time.time()

    if user_id in last_message_time:
        remaining = SPAM_DELAY - (
            current_time - last_message_time[user_id]
        )

        if remaining > 0:
            await update.message.reply_text(
                f"⏳ لطفاً {int(remaining)} ثانیه صبر کنید."
            )
            return

    allowed_users.add(user_id)

    await update.message.reply_text(
        "✍️ حالا پیام، عکس، ویدیو یا فایل خود را ارسال کنید."
    )

async def handle_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message:
        return

    if update.message.chat.type != "private":
        return

    user_id = update.effective_user.id

    if user_id not in allowed_users:
        await update.message.reply_text(
            "⚠️ ابتدا روی دکمه «📩 ارسال پیام ناشناس» بزنید.",
            reply_markup=keyboard
        )
        return

    try:
        waiting_message = await update.message.reply_text(
            "⏳ در حال ارسال پیام ناشناس..."
        )

        await context.bot.copy_message(
            chat_id=GROUP_ID,
            from_chat_id=update.message.chat_id,
            message_id=update.message.message_id
        )

        last_message_time[user_id] = time.time()

        allowed_users.discard(user_id)

        await waiting_message.delete()

        await update.message.reply_text(
            "✅ پیام شما به صورت ناشناس ارسال شد.\n\nبرای ارسال پیام جدید دوباره روی دکمه «📩 ارسال پیام ناشناس» بزنید.",
            reply_markup=keyboard
        )

    except Exception as e:
        await update.message.reply_text(
            f"❌ خطا:\n{e}"
        )

app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))

app.add_handler(
    MessageHandler(
        filters.Regex("^📩 ارسال پیام ناشناس$"),
        send_button
    )
)

app.add_handler(
    MessageHandler(
        (filters.TEXT & ~filters.COMMAND)
        | filters.PHOTO
        | filters.VIDEO
        | filters.Document.ALL,
        handle_content
    )
)

print("Bot Started Successfully...")

app.run_polling(drop_pending_updates=True)
