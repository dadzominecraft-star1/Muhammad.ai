
import os
import logging
import asyncio

from groq import Groq
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
GROQ_KEY = os.environ["GROQ_API_KEY"]
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]
HOSTNAME = os.environ["RENDER_EXTERNAL_HOSTNAME"]
PORT = int(os.environ.get("PORT", 10000))

client = Groq(api_key=GROQ_KEY)
histories = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Men Muhammad AI 🤖\n"
        "Endi men sening shaxsiy AI yordamchingman!"
    )

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    message = update.message.text

    if user_id not in histories:
        histories[user_id] = []

    histories[user_id].append({
        "role": "user",
        "content": message
    })

    try:
        messages = [
            {
                "role": "system",
                "content": (
                    "Sen Muhammad AI nomli aqlli shaxsiy "
                    "yordamchisan. O'zbek tilida javob ber. "
                    "Foydali, aniq va samimiy bo'l."
                )
            }
        ] + histories[user_id][-20:]

        response = await asyncio.to_thread(
            client.chat.completions.create,
            model="llama-3.3-70b-versatile",
            messages=messages
        )

        answer = response.choices[0].message.content

        histories[user_id].append({
            "role": "assistant",
            "content": answer
        })

        await update.message.reply_text(answer[:4000])

    except Exception:
        logger.exception("AI xatosi")
        await update.message.reply_text(
            "Hozir xatolik yuz berdi. Qayta urinib ko'r!"
        )

async def main():
    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, chat)
    )

    await app.initialize()
    await app.start()

    await app.updater.start_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path=WEBHOOK_SECRET,
        webhook_url=f"https://{HOSTNAME}/{WEBHOOK_SECRET}",
        secret_token=WEBHOOK_SECRET
    )

    await asyncio.Event().wait()

if __name__ == "__main__":
    asyncio.run(main())
