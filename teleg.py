from google import genai
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes


GEMINI_API_KEY = "AIzaSyCWnMLmSr5Hf0l5jKFG0PPVafkOWeWAjys"
BOT_TOKEN = "7981608118:AAHbKQWW6kTABNbKg6rkvqIRSgKyBlMtnRQ"


client = genai.Client(api_key=GEMINI_API_KEY)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привет 👋 Я бот на Google Gemini! Напиши что-нибудь 🙂")

async def ai_reply(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    try:
        # Запрос к Gemini
        response = client.models.generate_content(
            model="gemini-1.5-flash",   # можно поменять на gemini-1.5-pro
            contents=user_text
        )
        answer = response.text
    except Exception as e:
        answer = f"Ошибка при запросе к Gemini: {e}"

    await update.message.reply_text(answer)

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, ai_reply))
    app.run_polling()

if __name__ == "__main__":
    main()
