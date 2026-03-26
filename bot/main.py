from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters
from bot.handlers import handle_file, start, handle_text
from config.settings import BOT_TOKEN
import sys

def run_bot():
    if not BOT_TOKEN:
        print("Error: BOT_TOKEN not set in .env")
        sys.exit(1)
        
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL, handle_file))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("Bot running...")
    app.run_polling()