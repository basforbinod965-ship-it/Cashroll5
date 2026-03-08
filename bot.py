#!/usr/bin/env python3
import logging
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

BOT_TOKEN    = os.environ.get('BOT_TOKEN', '8089580303:AAEalL9NmuTiYPpbJga9N-3I9NBF386ro4w')
BOT_USERNAME = os.environ.get('BOT_USERNAME', 'CashRollMoneyBoT')
MINIAPP_URL  = os.environ.get('MINIAPP_URL', 'https://saathigateway.com/cashroll/miniapp/')
DB_HOST      = os.environ.get('DB_HOST', 'er212.nethost.in')
DB_NAME      = os.environ.get('DB_NAME', 'hldlfxrf_youruser_cashroll')
DB_USER      = os.environ.get('DB_USER', 'hldlfxrf_cashroll')
DB_PASS      = os.environ.get('DB_PASS', 'T4XGg-5h+PGR')

def get_db():
    try:
        import mysql.connector
        return mysql.connector.connect(
            host=DB_HOST, database=DB_NAME,
            user=DB_USER, password=DB_PASS,
            charset='utf8mb4', port=3306,
            connect_timeout=5,
            connection_timeout=5
        )
    except Exception as e:
        logger.warning(f"DB unavailable: {e}")
        return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user     = update.effective_user
    ref_code = context.args[0] if context.args else None

    miniapp_url = MINIAPP_URL
    if ref_code:
        miniapp_url += f"?ref={ref_code}"

    welcome_text = (
        f"👋 *Welcome to CashRoll, {user.first_name}!*\n\n"
        f"💰 *Refer friends & earn ₹10 per referral!*\n\n"
        f"📋 *How it works:*\n"
        f"1️⃣ Share your referral link\n"
        f"2️⃣ Friend joins & verifies channels\n"
        f"3️⃣ You earn instantly! 🎉\n\n"
        f"👇 *Tap below to open the app:*"
    )

    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton(
            text="🚀 Open CashRoll",
            web_app=WebAppInfo(url=miniapp_url)
        )
    ]])

    await update.message.reply_text(
        welcome_text,
        parse_mode='Markdown',
        reply_markup=keyboard
    )
    logger.info(f"Start command from {user.id} - {user.first_name}")

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db   = get_db()
    if not db:
        await update.message.reply_text("⚠️ Server busy. Try again later.")
        return
    try:
        cur = db.cursor(dictionary=True)
        cur.execute(
            "SELECT balance, refer_code, "
            "(SELECT COUNT(*) FROM cr_referrals WHERE referrer_id=cr_users.id AND status='credited') as rc "
            "FROM cr_users WHERE telegram_id=%s", (user.id,)
        )
        row = cur.fetchone()
        db.close()
        if not row:
            await update.message.reply_text("⚠️ Account nahi mila. /start karein pehle.")
            return
        await update.message.reply_text(
            f"💰 *Your Balance*\n\nBalance: *₹{row['balance']}*\nRefers: *{row['rc']}*\nCode: `{row['refer_code']}`",
            parse_mode='Markdown'
        )
    except Exception as e:
        await update.message.reply_text("⚠️ Error. Try again.")

async def refer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db   = get_db()
    if not db:
        await update.message.reply_text("⚠️ Server busy. Try again.")
        return
    try:
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT refer_code FROM cr_users WHERE telegram_id=%s", (user.id,))
        row = cur.fetchone()
        db.close()
        if not row:
            await update.message.reply_text("⚠️ Pehle /start karein.")
            return
        ref_link = f"https://t.me/{BOT_USERNAME}?start={row['refer_code']}"
        await update.message.reply_text(
            f"🔗 *Your Referral Link*\n\n`{ref_link}`\n\n💰 Har refer pe: *₹10*\n\nShare karo aur kamao! 🚀",
            parse_mode='Markdown'
        )
    except Exception as e:
        await update.message.reply_text("⚠️ Error. Try again.")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "📋 *CashRoll Commands*\n\n/start — App open karo\n/balance — Balance check karo\n/refer — Link lo\n/help — Help",
        parse_mode='Markdown'
    )

async def unknown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton("🚀 Open CashRoll", web_app=WebAppInfo(url=MINIAPP_URL))
    ]])
    await update.message.reply_text("👇 App kholne ke liye button dabao:", reply_markup=keyboard)

def main():
    logger.info("🤖 CashRoll Bot starting...")
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",   start))
    app.add_handler(CommandHandler("balance", balance))
    app.add_handler(CommandHandler("refer",   refer))
    app.add_handler(CommandHandler("help",    help_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown))
    logger.info("✅ Polling started!")
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == '__main__':
    main()
