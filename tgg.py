import telebot
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import threading
import time

BOT = '8518203744:AAGawgUMBx7xIJTQy1xepxOaPQNfpMTvVio'
bot = telebot.TeleBot(BOT)

# --- Selenium настройка ---
chrome_options = webdriver.ChromeOptions()
chrome_options.add_experimental_option("detach", True)

service = Service("chromedriver.exe")
browser = webdriver.Chrome(service=service, options=chrome_options)
browser.get("https://www.google.com")   # открываем заранее



@bot.message_handler(commands=['start'])
def send_start(message):
    user_name = message.from_user.first_name or message.from_user.username or "друг"
    bot.send_message(
        message.chat.id,
        f"👋 Привет, {user_name}!\n"
        f"Отправь мне любой текст — я сразу отправлю его в Selenium!"
    )


@bot.message_handler(content_types=['text'])
def handle_text(message):
    user_text = message.text
    bot.send_message(message.chat.id, "✅ Текст отправлен в Selenium!")




if __name__ == "__main__":
    print("✅ Бот запущен!")
    bot.polling(none_stop=True)
