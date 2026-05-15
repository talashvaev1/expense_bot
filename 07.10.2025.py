import telebot
import webbrowser
from telebot import types


bot = telebot.TeleBot('8235032825:AAHFxtOP3IwtBRXrIY5iUdkpKgQWpsiVg6s')


@bot.message_handler(commands=['help'])
def send_help(message):
    bot.send_message(message.chat.id, 'Доступные команды: /start, /help, /info, /site, /photo, /audio')


@bot.message_handler(commands=['calc'])
def send_calc(message):
    try:
        expression = message.text.replace("/calc ", "")
        result = eval(expression)
        bot.send_message(message.chat.id, f"Результат: {result}")
    except:
        bot.send_message(message.chat.id, "Ошибка! Проверь выражение 😅")

@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = telebot.types.KeyboardButton("📊 Инфо")
    btn2 = telebot.types.KeyboardButton("🌐 Сайт")
    markup.add(btn1, btn2)
    bot.send_message(message.chat.id, "Выбери кнопку 👇", reply_markup=markup)

@bot.message_handler(content_types=['text'])
def handle_text(message):
    if message.text == "📊 Инфо":
        bot.send_message(message.chat.id, "Ты нажал кнопку 'Инфо' 🧠")
    elif message.text == "🌐 Сайт":
        photo_1 = open('apple.jpg', 'rb')
        bot.send_message(message.chat.id, "Открываю сайт... 🌍",)
    else:
        bot.send_message(message.chat.id, "Не понимаю, попробуй снова 😅")


@bot.message_handler(commands=['bye'])
def send_bye(message):
    bot.send_message(message.chat.id, 'До скорой встречи!')

@bot.message_handler(commands=['info'])
def send_info(message):
    bot.send_message(
        message.chat.id,
        f"Информация:\nИмя: {message.from_user.first_name}\nФамилия: {message.from_user.last_name or ''}\nID: {message.from_user.id}")


@bot.message_handler(commands=['site'])
def send_site(message):
    site = 'https://youtube.com'
    webbrowser.open(site)
    bot.send_message(message.chat.id, "Открыл YouTube!")

@bot.message_handler(commands=['photo'])
def send_photo(message):
    photo = open('apple.jpg', 'rb')
    bot.send_photo(message.chat.id, photo)
    photo.close()

@bot.message_handler(commands=['audio'])
def send_audio(message):
    audio = open('jim.mp3', 'rb')
    bot.send_audio(message.chat.id, audio)
    audio.close()

bot.infinity_polling()
