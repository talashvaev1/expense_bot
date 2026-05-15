import telebot
from click import command
from telebot import types
import webbrowser


bot = telebot.TeleBot('8557886591:AAGmZ8B-1Fncd5erGMfVZ2PftxfjnfR8hg0')







@bot.message_handler(content_types=['photo'])
def get_photo(message):
    markup = types.InlineKeyboardMarkup()
    print(type(markup))
    btn1 = types.InlineKeyboardButton('1', callback_data='one')
    btn2 = types.InlineKeyboardButton('2', callback_data='two')
    btn3 = types.InlineKeyboardButton('3', callback_data='three')
    btn4 = types.InlineKeyboardButton('4', callback_data='four')
    btn5 = types.InlineKeyboardButton('5', callback_data='five')
    btn6 = types.InlineKeyboardButton('6', callback_data='six')
    markup.row(btn1, btn2, btn3)
    markup.row(btn5, btn6, btn4)
    bot.send_message(message.chat.id, 'Выберите одну кнопку', reply_markup=markup)

@bot.callback_query_handler(func=lambda callback: True)
def callback_message(callback):
    if callback.data == 'one':
        audio = open('sound/Michael Jackson - Smooth Criminal.mp3', 'rb')
        bot.send_audio(callback.message.chat.id, audio)



@bot.message_handler(commands = ['menu'])
def menu(message):
    markup = types.ReplyKeyboardMarkup()
    btn1 = types.KeyboardButton('📸 Send Photo')
    markup.row(btn1)
    btn2 = types.KeyboardButton('🎵 Send Music')
    markup.row(btn2)
    btn3 = types.KeyboardButton('🌐 Open Site')
    markup.row(btn3)



@bot.message_handler(func=lambda message: True)
def callback_message(message):
    if message.text == '📸 Send Photo':
        bot.send_message(message.chat.id, 'bot sends your local image')
    elif message.text == '🎵 Send Music':
        bot.send_message(message.chat.id, 'bot sends your local music')
    elif message.text == '🌐 Open Site':
        bot.send_message(message.chat.id, 'use webbrowser.open("https://youtube.com")')



print("Бот запущен...")
bot.infinity_polling()
