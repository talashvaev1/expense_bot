from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import bbc_feeds
from deep_translator import GoogleTranslator

TOKEN = "8426670331:AAFHx-uMixGPHw4RpnmeO9dV4omJPnzg3is"

async def news_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = context.args
    category = None
    if args:
        category = args[0].lower()

    # Получаем новости BBC
    if category:
        try:
            stories = getattr(bbc_feeds.news(), category)(limit=5)
        except AttributeError:
            await update.message.reply_text("Не знаю такую категорию 😕")
            return
    else:
        stories = bbc_feeds.news().all(limit=5)

    if not stories:
        await update.message.reply_text("Не удалось получить новости.")
        return

    # Собираем текст сразу для перевода
    resp_lines = ["📰 Главные новости от BBC:"]
    for i, st in enumerate(stories, start=1):
        title = st.title
        summary = getattr(st, "summary", "")
        link = st.link
        resp_lines.append(f"\n{i}. {title}")
        if summary:
            resp_lines.append(f"   {summary}")
        resp_lines.append(f"   {link}")

    full_text = "\n".join(resp_lines)

    # Переводим всё одним запросом на русский
    try:
        translated_text = GoogleTranslator(source="auto", target="ru").translate(full_text)
    except Exception as e:
        translated_text = full_text + f"\n\n⚠ Ошибка перевода: {e}"

    await update.message.reply_text(translated_text)

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("news", news_command))
    app.run_polling()

if __name__ == "__main__":
    main()
