import os
import datetime
import sqlite3
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")
DB = "bot.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        coins INTEGER DEFAULT 0,
        last_daily TEXT DEFAULT ''
    )""")
    conn.commit()
    conn.close()

def get_user(user_id):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT coins, last_daily FROM users WHERE user_id=?", (user_id,))
    row = c.fetchone()
    if not row:
        c.execute("INSERT INTO users (user_id) VALUES (?)", (user_id,))
        conn.commit()
        row = (0, '')
    conn.close()
    return row

def add_coins(user_id, amount):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE users SET coins = coins + ? WHERE user_id=?", (amount, user_id))
    conn.commit()
    conn.close()

def set_daily(user_id, date):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("UPDATE users SET last_daily=? WHERE user_id=?", (date, user_id))
    conn.commit()
    conn.close()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    get_user(user_id)
    keyboard = [
        [InlineKeyboardButton("📋 ماموریت‌ها", callback_data="missions")],
        [InlineKeyboardButton("💰 سکه‌های من", callback_data="coins")],
        [InlineKeyboardButton("🛒 فروشگاه", callback_data="shop")],
    ]
    await update.message.reply_text(
        "سلام! به ربات خوش آمدی.\nاز منوی زیر انتخاب کن:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    if query.data == "missions":
        keyboard = [
            [InlineKeyboardButton("✅ چک‌این روزانه (+10 سکه)", callback_data="daily")],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="back")],
        ]
        await query.edit_message_text(
            "ماموریت‌ها:\n1. چک‌این روزانه: +10 سکه\n2. دعوت دوستان: +20 سکه (به زودی)",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data == "daily":
        today = datetime.date.today().isoformat()
        coins, last = get_user(user_id)
        if last == today:
            await query.edit_message_text("امروز قبلاً چک‌این کردی! فردا دوباره بیا.")
        else:
            add_coins(user_id, 10)
            set_daily(user_id, today)
            await query.edit_message_text("✅ چک‌این موفق! 10 سکه گرفتی.")

    elif query.data == "coins":
        coins, _ = get_user(user_id)
        await query.edit_message_text(f"💰 سکه‌های شما: {coins}")

    elif query.data == "shop":
        keyboard = [
            [InlineKeyboardButton("🎁 گیفت 100 سکه", callback_data="buy_gift")],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="back")],
        ]
        await query.edit_message_text(
            "🛒 فروشگاه:\n- گیفت تلگرام: 100 سکه",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data == "buy_gift":
        coins, _ = get_user(user_id)
        if coins < 100:
            await query.edit_message_text(f"سکه کافی نداری! ({coins}/100)")
        else:
            add_coins(user_id, -100)
            await query.edit_message_text("🎉 تبریک! گیفت خریدی. (تحویل به زودی)")

    elif query.data == "back":
        keyboard = [
            [InlineKeyboardButton("📋 ماموریت‌ها", callback_data="missions")],
            [InlineKeyboardButton("💰 سکه‌های من", callback_data="coins")],
            [InlineKeyboardButton("🛒 فروشگاه", callback_data="shop")],
        ]
        await query.edit_message_text(
            "منوی اصلی:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

def main():
    init_db()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))
    app.run_polling()

if __name__ == "__main__":
    main()
