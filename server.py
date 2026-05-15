from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes

# Токен вашего бота
TOKEN = "8361988801:AAGrGkZdV_sE-06OaQDLnrr9TgeEqsJ6snw"

# Список сайтов для заработка без вложений с реферальной системой
earn_sites = [
    {
        "name": "🟢 ySense",
        "url": "https://www.ysense.com/?rb=222257617",
        "description": "Выполняйте опросы, задания, офферы и зарабатывайте деньги без вложений.\n💰 Реферальная система: 30% от заработка приглашённых.\n💵 Выплаты: PayPal, Payoneer, Skrill."
    },
    {
        "name": "🟡 Swagbucks",
        "url": "https://www.swagbucks.com/",
        "description": "Смотрите видео, проходите опросы, получайте кэшбек за покупки.\n💰 Реферальная система: 10% от заработка приглашённых.\n💵 Выплаты: PayPal, подарочные карты."
    },
    {
        "name": "🔵 Яндекс Толока",
        "url": "https://toloka.yandex.com/",
        "description": "Выполняйте простые задания онлайн: оценка фото, текста, аудио.\n💰 Реферальная система: процент от заработка приглашённых.\n💵 Выплаты: PayPal, ЮMoney, банковский счёт."
    },
    {
        "name": "🟣 PrizeRebel",
        "url": "https://www.prizerebel.com/index.php?r=16145517",
        "description": "Выполняйте опросы, задания и офферы.\n💰 Реферальная система: 20% от заработка приглашённых.\n💵 Выплаты: PayPal, подарочные карты."
    },
    {
        "name": "🔴 Clickworker",
        "url": "https://www.clickworker.com/",
        "description": "Выполняйте микрозадания, пишите тексты, собирайте данные.\n💰 Реферальная система: бонус за приглашённых.\n💵 Выплаты: PayPal, банковский счёт."
    },
    {
        "name": "🟠 Appen",
        "url": "https://appen.com/",
        "description": "Задания по анализу данных, аудио и текста.\n💰 Реферальная система: бонус за приглашённых.\n💵 Выплаты: PayPal."
    },
]

# Команда /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(site["name"], callback_data=site["name"])]
        for site in earn_sites
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "💼 Добро пожаловать в EarnBot!\n\n"
        "Выберите сайт, чтобы узнать подробности и начать зарабатывать без вложений:",
        reply_markup=reply_markup
    )

# Обработка нажатия кнопки
async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    selected_site = next((site for site in earn_sites if site["name"] == query.data), None)

    if selected_site:
        await query.edit_message_text(
            text=f"{selected_site['name']}\n\n{selected_site['description']}",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("Перейти на сайт", url=selected_site["url"])]
            ])
        )

# Основная функция
def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button))

    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
