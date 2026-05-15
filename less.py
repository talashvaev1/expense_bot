import telebot
from selenium import webdriver
from selenium.webdriver import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
import threading
import time
from yt_dlp.utils import find_element

BOT = '8518203744:AAGawgUMBx7xIJTQy1xepxOaPQNfpMTvVio'
bot = telebot.TeleBot(BOT)



options = webdriver.ChromeOptions()
options.add_experimental_option("detach", True)
browser = webdriver.Chrome(options=options)


def open():
    browser.get("https://www.google.com")
    search = browser.find_element(By.NAME,'q')
    search.click()
    search.send_keys('Gamma')
    search.send_keys(Keys.ENTER)



@bot.message_handler(commands=['start'])
def send_start(message):
    user_name = message.from_user.first_name or message.from_user.username or "друг"
    bot.send_message(
        message.chat.id,
        f"👋 Привет, {user_name}!\n"
        f"Отправь мне любой текст — я сразу отправлю его в Selenium!"
    )




if __name__ == "__main__":
    print("✅ Бот запущен!")
    bot.polling(none_stop=True)