from re import search
import requests
import telebot
from telebot import TeleBot, types
import sqlite3
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
import threading
import time
from datetime import datetime

options = webdriver.ChromeOptions()
options.add_experimental_option("detach", True)
browser = webdriver.Chrome(options=options)

BOT = '8557886591:AAGmZ8B-1Fncd5erGMfVZ2PftxfjnfR8hg0'

bot = telebot.TeleBot(BOT)

conn = sqlite3.connect("weather.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS weather (
    city TEXT,
    date TEXT,
    temp TEXT,
    wind TEXT,
    scraped_at TEXT
)
""")
conn.commit()

CITIES = {
    '1': 'Шымкент',
    '2': 'Алматы',
    '3': 'Астана',
    '4': 'Тараз'
}

def scrape_weather():
    while True:
        for key, city_name in CITIES.items():
            try:
                browser.get('https://www.kazhydromet.kz/ru/?utm_source=chatgpt.com')
                browser.maximize_window()
                search_input = browser.find_element(By.CLASS_NAME, 'middle-header__city')
                search_input.click()
                search_input = browser.find_element(By.CLASS_NAME, 'middle-header__city__sub')
                for l in search_input.find_elements(By.TAG_NAME, 'li'):
                    if l.text == city_name:
                        l.click()
                        break
                weather = browser.find_element(By.ID, "weather_day")
                date = weather.find_element(By.TAG_NAME, "p").text
                temp = weather.find_element(By.TAG_NAME, "h2").text
                wind = weather.find_element(By.TAG_NAME, "h5").text
                cur.execute("INSERT INTO weather (city, date, temp, wind, scraped_at) VALUES (?, ?, ?, ?, ?)",
                            (city_name, date, temp, wind, datetime.utcnow().isoformat()))
                conn.commit()
            except Exception as e:
                print(f"Ошибка при скрапинге {city_name}: {e}")
        time.sleep(60)

threading.Thread(target=scrape_weather, daemon=True).start()

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user = message.from_user.first_name or message.from_user.username or " "
    bot.send_message(message.chat.id, f"Здраствуйте {user} \nДобро пожаловать на наш Бот!")
    markup = types.InlineKeyboardMarkup()
    btn1 = types.InlineKeyboardButton('Шымкент', callback_data='1')
    btn2 = types.InlineKeyboardButton('Алмата', callback_data='2')
    btn3 = types.InlineKeyboardButton('Астана', callback_data='3')
    btn4 = types.InlineKeyboardButton('Тараз', callback_data='4')
    markup.add(btn1, btn2,)
    markup.add(btn3, btn4)
    bot.send_message(message.from_user.id, f"Какую Город хотите посмотреть?", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
def callback(call):
    city_name = CITIES.get(call.data)
    if not city_name:
        return
    bot.send_message(call.message.chat.id, f"Подождите минуточку")
    cur.execute("SELECT date, temp, wind FROM weather WHERE city=? ORDER BY scraped_at DESC LIMIT 1", (city_name,))
    row = cur.fetchone()
    if row:
        date, temp, wind = row
        bot.send_message(call.message.chat.id, f"Дата: {date}\nТемпература: {temp}\nВетер: {wind}")
    else:
        bot.send_message(call.message.chat.id, f"Данных пока нет, попробуйте через минуту.")

if __name__ == "__main__":
    print("✅ Бот запущен без ошибок!")
    bot.infinity_polling()
