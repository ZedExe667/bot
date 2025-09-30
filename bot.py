import json
import os
import asyncio
import logging
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    Update,
)
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8401554951:AAHZ3viikotZEY4xauxVs9ZAnlz91cwMkXE"
ADMIN_ID = 5020632436
PHOTO_URL = "https://www.elma-ai.kesug.com/Assets/img/logo/Logo.png"
SUBS_FILE = "subscribers.json"

WELCOME_TEXT = (
    "سلام! 🤖\n"
    "من ربات هوش مصنوعی دوست دختر هستم 💕\n"
    "با من میتونی گفتگوهای عاشقانه و شیرین داشته باشی. 🌹\n"
    "برای شروع روی دکمه زیر کلیک کن. 🔽"
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
subscribers = set()


def load_subscribers():
    global subscribers
    if os.path.exists(SUBS_FILE):
        try:
            with open(SUBS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                subscribers = set(data)
        except:
            subscribers = set()
    else:
        subscribers = set()


def save_subscribers():
    with open(SUBS_FILE, "w", encoding="utf-8") as f:
        json.dump(list(subscribers), f, ensure_ascii=False)


def register_user(user_id: int):
    if user_id not in subscribers:
        subscribers.add(user_id)
        save_subscribers()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    register_user(user.id)

    keyboard = [[InlineKeyboardButton("🚀 شروع ارتباط", url="https://www.elma-ai.kesug.com/check")]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_photo(photo=PHOTO_URL, caption=WELCOME_TEXT, reply_markup=reply_markup)

    if user.id == ADMIN_ID:
        admin_kb = ReplyKeyboardMarkup([["🛠 پنل ادمین"]], resize_keyboard=True)
        await update.message.reply_text("ادمین عزیز، پنل شما فعال شد.", reply_markup=admin_kb)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    register_user(user.id)
    text = update.message.text.strip()

    if user.id != ADMIN_ID:
        return

    state = context.user_data.get("state")

    if text == "🛠 پنل ادمین":
        kb = ReplyKeyboardMarkup([["📊 آمار بات", "📢 ارسال پیام همگانی"], ["🔙 بازگشت"]], resize_keyboard=True)
        await update.message.reply_text("به پنل ادمین خوش آمدید:", reply_markup=kb)
        context.user_data["state"] = "admin_panel"
        return

    if state == "admin_panel":
        if text == "📊 آمار بات":
            await update.message.reply_text(f"📊 تعداد کاربران: {len(subscribers)}")
            return
        if text == "📢 ارسال پیام همگانی":
            kb = ReplyKeyboardMarkup([["🔁 فوروارد", "✍️ بدون فوروارد"], ["🔙 بازگشت"]], resize_keyboard=True)
            context.user_data["state"] = "awaiting_broadcast_mode"
            await update.message.reply_text("میخوای پیامو فوروارد کنی یا بدون فوروارد؟", reply_markup=kb)
            return

    if state == "awaiting_broadcast_mode" and text in ["🔁 فوروارد", "✍️ بدون فوروارد"]:
        context.user_data["broadcast_mode"] = text
        context.user_data["state"] = "awaiting_broadcast_message"
        await update.message.reply_text("پیام یا مدیای مورد نظر را ارسال کنید.", reply_markup=ReplyKeyboardMarkup([["🔙 بازگشت"]], resize_keyboard=True))
        return

    if text == "🔙 بازگشت":
        context.user_data.clear()
        await update.message.reply_text("بازگشت انجام شد.", reply_markup=ReplyKeyboardRemove())
        return

    if state == "awaiting_broadcast_message":
        mode = context.user_data.get("broadcast_mode")
        total, sent, failed = len(subscribers), 0, 0
        for uid in list(subscribers):
            try:
                if mode == "🔁 فوروارد":
                    await update.message.forward(chat_id=uid)
                else:
                    await context.bot.copy_message(chat_id=uid, from_chat_id=update.message.chat.id, message_id=update.message.message_id)
                sent += 1
                await asyncio.sleep(0.05)
            except:
                failed += 1
        await update.message.reply_text(f"✅ پخش تمام شد.\nکل: {total}\nموفق: {sent}\nناموفق: {failed}", reply_markup=ReplyKeyboardMarkup([["📊 آمار بات", "📢 ارسال پیام همگانی"], ["🔙 بازگشت"]], resize_keyboard=True))
        context.user_data.clear()
        return


def main():
    load_subscribers()
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & filters.ChatType.PRIVATE, handle_text))

    app.run_polling()


if __name__ == "__main__":
    main()