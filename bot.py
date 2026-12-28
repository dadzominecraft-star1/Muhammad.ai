
import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from groq import Groq

logging.basicConfig(level=logging.INFO)

client = Groq(api_key=os.environ["GROQ_API_KEY"])

histories = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Salom! Men Muhammad AI 🤖\nMenga istalgan savolingni yoz!"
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
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Sen Muhammad AI nomli aqlli shaxsiy yordamchisan. O'zbek tilida javob ber."}
            ] + histories[user_id][-20:]
        )

        answer = response.choices[0].message.content

        histories[user_id].append({
            "role": "assistant",
            "content": answer
        })

        await update.message.reply_text(answer)

    except Exception:
        logging.exception("AI xatosi")
        await update.message.reply_text("Xatolik yuz berdi. Keyinroq urinib ko'r!")

def main():
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    app.run_polling()

if __name__ == "__main__":
    main()
