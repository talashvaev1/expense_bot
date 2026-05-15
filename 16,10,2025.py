import sqlite3 as sq
from tkinter.constants import INSERT

from telebot import types
import telebot
import os
from datetime import datetime

# ⚠️ Замени токен на свой (если этот уже публичен — обязательно сгенерируй новый через @BotFather)
BOT_TOKEN = '8081711895:AAG8gS9-PwvqH2gAx0g5O8_pZeUK39uX8UQ'
bot = telebot.TeleBot(BOT_TOKEN)

# Временное хранилище выбранных блюд
user_choice = {}

# Путь к базе данных
DB_PATH = 'orders.db'


# === 1. Создание таблицы при запуске ===
def init_db():
    with sq.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                user_name TEXT,
                food TEXT,
                quantity INTEGER,
                created_at TEXT
            )
        ''')


        conn.commit()

init_db()


# === 2. Команда /start ===
@bot.message_handler(commands=['start'])
def start(message):
    user_name = message.from_user.first_name or "Гость"
    bot.send_message(
        message.chat.id,
        f"👋 Привет, {user_name}!\n"
        f"Это бот для заказа еды онлайн 🍴\n\n"
        f"Чтобы сделать заказ, напиши /menu"
    )


# === 3. Меню блюд ===
@bot.message_handler(commands=['menu'])
def get_menu(message):
    markup = types.InlineKeyboardMarkup(row_width=2)
    menu_items = [
        ('🍕 Пицца', 'pizza'),
        ('🌯 Донер (куриный)', 'doner_chicken'),
        ('🥙 Донер (ПП)', 'doner_pp'),
        ('🍜 Лагман', 'lagman'),
        ('🥩 Стейк', 'steak'),
        ('🍔 Бургер', 'burger'),
        ('🍟 Картошка фри', 'fries'),
        ('🥗 Цезарь', 'salad')
    ]
    for text, data in menu_items:
        markup.add(types.InlineKeyboardButton(text, callback_data=data))
    bot.send_message(message.chat.id, "📋 Выберите блюдо:", reply_markup=markup)


# === 4. Обработка выбора блюда ===
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    chat_id = call.message.chat.id
    dish_map = {
        'pizza': 'Пицца',
        'doner_chicken': 'Донер (куриный)',
        'doner_pp': 'Донер (ПП)',
        'lagman': 'Жареный лагман',
        'steak': 'Стейк',
        'burger': 'Бургер',
        'fries': 'Картошка фри',
        'salad': 'Салат Цезарь'
    }
    dish_name = dish_map.get(call.data, "Блюдо")

    # Запоминаем выбор пользователя
    user_choice[chat_id] = dish_name
    bot.send_message(chat_id, f"🍽️ Вы выбрали: {dish_name}\nВведите количество (числом):")
    bot.answer_callback_query(call.id)


# === 5. Обработка количества и запись в БД ===
@bot.message_handler(func=lambda message: message.text.isdigit())
def get_quantity(message):
    chat_id = message.chat.id
    if chat_id not in user_choice:
        bot.send_message(chat_id, "⚠️ Сначала выберите блюдо — команда /menu")
        return

    dish = user_choice.pop(chat_id)
    quantity = int(message.text)
    user_id = message.from_user.id
    user_name = (message.from_user.first_name or '') + ' ' + (message.from_user.last_name or '')

    # === Сохраняем заказ в БД ===
    try:
        with sq.connect(DB_PATH) as conn:
            cur = conn.cursor()
            cur.execute('''
                INSERT INTO orders (user_id, user_name, food, quantity, created_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, user_name.strip(), dish, quantity, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()
        bot.send_message(chat_id, f"✅ Заказ добавлен!\nВы заказали: {dish} — {quantity} шт.")
    except Exception as e:
        print("Ошибка при добавлении в БД:", e)
        bot.send_message(chat_id, "❌ Ошибка при сохранении заказа. Попробуйте снова.")


# === 6. Команда /orders для просмотра заказов (только для проверки) ===
@bot.message_handler(commands=['orders'])
def show_orders(message):
    try:
        with sq.connect(DB_PATH) as conn:
            cur = conn.cursor()
            cur.execute("SELECT user_name, food, quantity, created_at FROM orders ORDER BY id DESC LIMIT 10")
            rows = cur.fetchall()
            if not rows:
                bot.send_message(message.chat.id, "📭 Пока заказов нет.")
                return
            text = "📦 Последние заказы:\n\n"
            for row in rows:
                text += f"👤 {row[0]}\n🍽️ {row[1]} — {row[2]} шт.\n🕒 {row[3]}\n\n"
            bot.send_message(message.chat.id, text)
    except Exception as e:
        print("Ошибка чтения из БД:", e)
        bot.send_message(message.chat.id, "⚠️ Ошибка при получении заказов.")


# === 7. Запуск бота ===
if __name__ == '__main__':
    print("📂 Путь к базе:", os.path.abspath(DB_PATH))
    bot.polling(none_stop=True)
