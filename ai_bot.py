import os
import telebot
from transformers import pipeline

BOT_TOKEN = "8235032825:AAHFxtOP3IwtBRXrIY5iUdkpKgQWpsiVg6s"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

bot = telebot.TeleBot(BOT_TOKEN)

print("⏳ Загружается русская модель, подожди немного...")
chatbot = pipeline("text-generation", model="sberbank-ai/rugpt3small_based_on_gpt2")
print("✅ Русская модель загружена! Бот готов к работе.")

@bot.message_handler(commands=['start'])
def start_message(message):
    bot.send_message(message.chat.id, "Привет! Я умный ИИ-бот 🤖. Пиши по-русски, я всё пойму!")

@bot.message_handler(content_types=['text'])
def handle_message(message):
    user_text = message.text.strip()
    print(f"💬 Сообщение от {message.chat.first_name}: {user_text}")

    result = chatbot(user_text, max_length=70, num_return_sequences=1)
    reply = result[0]["generated_text"]

    # Убираем лишнее
    reply = reply.replace(user_text, "").strip().split(".")[0] + "."

    bot.send_message(message.chat.id, reply)

print("🚀 Бот запущен и слушает сообщения...")
bot.polling(non_stop=True)
