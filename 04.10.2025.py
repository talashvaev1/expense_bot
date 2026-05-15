from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from pycoingecko import CoinGeckoAPI


TOKEN = "8426670331:AAFHx-uMixGPHw4RpnmeO9dV4omJPnzg3is"
cg = CoinGeckoAPI()

# Сопоставление пользовательских названий с CoinGecko ID
currency_map = {
    "usd": "usd", "доллар": "usd",
    "eur": "eur", "евро": "eur",
    "rub": "rub", "рубль": "rub", "₽": "rub",
    "kzt": "kzt", "тенге": "kzt", "₸": "kzt",
    "btc": "bitcoin", "биткоин": "bitcoin", "₿": "bitcoin",
    "eth": "ethereum", "эфир": "ethereum", "этх": "ethereum", "Ξ": "ethereum"
}

# Список валют, которые будем показывать
targets = ["usd", "kzt", "rub", "eur", "cny", "btc", "eth"]

# Символы валют для красоты
symbols = {
    "usd": "$", "kzt": "₸", "rub": "₽", "eur": "€",
    "cny": "¥", "btc": "₿", "eth": "Ξ"
}

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.lower().strip()

    # Поиск числа и валюты (например "100 usd", "50тенге", "200рубль")
    match = re.match(r"(\d+(\.\d+)?)\s*([a-zа-я₽₸$€¥₿Ξ]+)", text)
    if match:
        amount = float(match.group(1))
        currency_name = match.group(3)

        if currency_name in currency_map:
            source_currency = currency_map[currency_name]

            # Получаем курсы из CoinGecko
            prices = cg.get_price(ids=source_currency, vs_currencies=targets)

            # Если это крипта (bitcoin, ethereum), то ключ другой
            if source_currency in ["bitcoin", "ethereum"]:
                price_dict = prices[source_currency]
            else:
                price_dict = prices[source_currency]

            # Формируем ответ
            response = f"💱 {amount} {currency_name.upper()}:\n\n"
            for target in targets:
                if target in price_dict:
                    converted = amount * price_dict[target]
                    symbol = symbols.get(target, "")
                    response += f"➡ {converted:,.2f} {symbol} ({target.upper()})\n"

            await update.message.reply_text(response)
            return

    await update.message.reply_text("⚠ Напиши, например: 100usd, 100тенге, 100rub, 0.5btc")

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()
