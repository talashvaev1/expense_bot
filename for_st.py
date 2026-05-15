import sqlite3
from telebot import types
import telebot
import os
from datetime import datetime


TOKEN = '8334239615:AAGlOUh1GoVlcsHHebJXaGDf_dRUePaUd88'
ADMIN_CHAT_ID = 7598741454  # замени на свой chat_id
DB = "bot_help.db"


bot = telebot.TeleBot(TOKEN)


def get_conn():
    return sqlite3.connect(DB)


@bot.message_handler(commands=['start'])
def start(message):
    user_name = message.from_user.first_name or "Гость"
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("Все Курсы")
    markup.add("Записываться на курс", "Вопрос к преподавателю")
    markup.add("Отзывы и рейтинг", "Помощь / Связаться с оператором")
    bot.send_message(message.chat.id,f"Привет, {user_name}! 👋\nЧем могу помочь?",reply_markup=markup)



@bot.message_handler(func=lambda m: m.text == "Все Курсы")
def show_curs(message):
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton(text='📘 Курс по Математике',url='https://youtu.be/HqebtRQrXFE?si=6El2bVwQIjNIK7ed')
    btn2 = types.InlineKeyboardButton(text='🧬 Курс по Биологии',url='https://youtu.be/iRbVcruh6uM?si=dBxQbOI8-G2piYXh')

    markup.add(btn1, btn2)
    bot.send_message(message.chat.id,"Выбери один курс:",reply_markup=markup)



if __name__ == "__main__":
    print("✅ Бот запущен! База готова:", os.path.abspath(DB))
    bot.polling(none_stop=True)
