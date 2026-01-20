from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes
import sqlite3
import os

TOKEN = os.getenv("BOT_TOKEN")

db = sqlite3.connect("users.db", check_same_thread=False)
cur = db.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    refs INTEGER DEFAULT 0,
    ref_by INTEGER
)
""")
db.commit()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    cur.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
    user = cur.fetchone()

    if not user:
        ref = None
        if context.args:
            try:
                ref = int(context.args[0])
            except:
                pass

        cur.execute(
            "INSERT INTO users (user_id, ref_by) VALUES (?,?)",
            (user_id, ref)
        )
        db.commit()

        if ref:
            cur.execute("UPDATE users SET refs = refs + 1 WHERE user_id=?", (ref,))
            db.commit()

    cur.execute("SELECT refs FROM users WHERE user_id=?", (user_id,))
    refs = cur.fetchone()[0]

    link = f"https://t.me/YOUR_BOT_USERNAME?start={user_id}"

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📘 Manga", callback_data="manga")],
        [InlineKeyboardButton("👥 Referallarim", callback_data="refs")]
    ])

    await update.message.reply_text(
        f"🔥 Manga Referral Bot\n\n"
        f"👥 Referallar: {refs}\n\n"
        f"🔗 Referal link:\n{link}",
        reply_markup=keyboard
    )

app = Application.builder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.run_polling()
