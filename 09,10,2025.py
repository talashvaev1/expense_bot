import telebot
import webbrowser

from telebot import types



bot = telebot.TeleBot('8235032825:AAHFxtOP3IwtBRXrIY5iUdkpKgQWpsiVg6s')


@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.send_message(message.chat.id, "Привет !")



@bot.message_handler(commands=['button'])
def send_help(message):
    bot.send_message(message.chat.id, "➡ Open Google")
    site = "https://google.com"
    webbrowser.open(site)


@bot.message_handler(commands=['socials'])
def go_socials(message):
    markup = types.InlineKeyboardMarkup()
    print(type(markup))
    btn2 = types.InlineKeyboardButton('Перейти на Youtube', url='https://youtube.com')
    btn3 = types.InlineKeyboardButton('Перейти на Google', url='https://google.com')
    btn4 = types.InlineKeyboardButton('Перейти на Translate', url='https://translate.google.kz/?sl=en&tl=ru&op=translate')
    markup.row(btn3,)
    markup.row(btn2,btn4)
    bot.send_message(message.chat.id, 'Выбери одно из них', reply_markup=markup)


@bot.message_handler(content_types=['callback'])
def yes_no(message):
    markup = types.InlineKeyboardMarkup()
    print(type(markup))
    button1 = types.InlineKeyboardButton('YES')
    button2 = types.InlineKeyboardButton('NO')
    markup.row(button1)
    markup.row(button2)
    bot.send_message(message.chat.id, 'Выбери одно из них', reply_markup=markup)


@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    if call.data == 'YES':
        bot.send_message(call.message.chat.id, "You say YES")
    elif call.data == 'NO':
        bot.send_message(call.message.chat.id, "You say NO")










bot.infinity_polling()