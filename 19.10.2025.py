import sqlite3
from datetime import datetime
import telebot
from telebot import types
import os

# ====== Настройки ======
TOKEN = "8081711895:AAG8gS9-PwvqH2gAx0g5O8_pZeUK39uX8UQ"
ADMIN_CHAT_ID = 7598741454  # замени на свой chat_id
DB = "bot_delivery.db"
# =======================

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

# --- Создание базы и таблиц при первом запуске ---
def init_db():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER UNIQUE,
        name TEXT,
        phone TEXT,
        address TEXT,
        created_at TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        price REAL,
        photo TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS cart (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        product_id INTEGER,
        qty INTEGER DEFAULT 1,
        added_at TEXT,
        UNIQUE(user_id, product_id)
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        status TEXT,
        total REAL,
        payment_method TEXT,
        created_at TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER,
        product_id INTEGER,
        qty INTEGER,
        price REAL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS reviews (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        order_id INTEGER,
        rating INTEGER,
        comment TEXT,
        created_at TEXT
    )
    """)

    conn.commit()

    # === Добавляем тестовые товары, если их нет ===
    cur.execute("SELECT COUNT(*) FROM products")
    count = cur.fetchone()[0]
    if count == 0:
        products = [
            ("Пицца Маргарита", "Классическая пицца с сыром и томатами", 25.0, "https://cdn-icons-png.flaticon.com/512/3595/3595455.png"),
            ("Бургер Классик", "Сочный бургер с говядиной и сыром", 18.0, "https://cdn-icons-png.flaticon.com/512/1046/1046784.png"),
            ("Суши Сет", "Ассорти из роллов и суши", 30.0, "https://cdn-icons-png.flaticon.com/512/3075/3075977.png")
        ]
        cur.executemany("INSERT INTO products (title, description, price, photo) VALUES (?, ?, ?, ?)", products)
        conn.commit()

    conn.close()


# --- Подключение к БД ---
def get_conn():
    return sqlite3.connect(DB)

# --- Работа с пользователями ---
def get_user_by_tg(tg_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, telegram_id, name, phone, address FROM users WHERE telegram_id = ?", (tg_id,))
    row = cur.fetchone()
    conn.close()
    return row

def create_or_update_user(tg_id, name=None, phone=None, address=None):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id FROM users WHERE telegram_id = ?", (tg_id,))
    user = cur.fetchone()
    if user:
        cur.execute("""
            UPDATE users SET name = COALESCE(?, name), phone = COALESCE(?, phone), address = COALESCE(?, address)
            WHERE telegram_id = ?
        """, (name, phone, address, tg_id))
    else:
        cur.execute("INSERT INTO users (telegram_id, name, phone, address, created_at) VALUES (?, ?, ?, ?, ?)",
                    (tg_id, name, phone, address, datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

# --- Работа с товарами ---
def list_products():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, title, description, price, photo FROM products")
    rows = cur.fetchall()
    conn.close()
    return rows

# --- Работа с корзиной ---
def add_to_cart(user_id, product_id, qty=1):
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    try:
        cur.execute("INSERT INTO cart (user_id, product_id, qty, added_at) VALUES (?, ?, ?, ?)",
                    (user_id, product_id, qty, now))
    except sqlite3.IntegrityError:
        cur.execute("UPDATE cart SET qty = qty + ? WHERE user_id = ? AND product_id = ?", (qty, user_id, product_id))
    conn.commit()
    conn.close()

def get_cart(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.id, p.title, p.price, c.qty, p.id
        FROM cart c JOIN products p ON c.product_id = p.id
        WHERE c.user_id = ?
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

def clear_cart(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
    conn.commit()
    conn.close()

# --- Создание заказа ---
def create_order(user_id, payment_method):
    cart = get_cart(user_id)
    if not cart:
        return None
    total = sum(row[2] * row[3] for row in cart)
    conn = get_conn()
    cur = conn.cursor()
    now = datetime.utcnow().isoformat()
    cur.execute("INSERT INTO orders (user_id, status, total, payment_method, created_at) VALUES (?, ?, ?, ?, ?)",
                (user_id, "Новый", total, payment_method, now))
    order_id = cur.lastrowid
    for _, _, price, qty, product_id in cart:
        cur.execute("INSERT INTO order_items (order_id, product_id, qty, price) VALUES (?, ?, ?, ?)",
                    (order_id, product_id, qty, price))
    conn.commit()
    conn.close()
    clear_cart(user_id)
    return order_id

# --- /start ---
@bot.message_handler(commands=['start'])
def handle_start(message):
    tg_id = message.from_user.id
    name = message.from_user.first_name or ""
    create_or_update_user(tg_id, name=name)
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("Просмотр меню", "Посмотреть корзину")
    markup.add("Оформить заказ", "Отслеживание заказа")
    markup.add("Отзывы и рейтинг", "Помощь / Связаться с оператором")
    bot.send_message(message.chat.id, f"Привет, {name}! Я бот доставки. Выбери действие снизу.", reply_markup=markup)

# --- Просмотр меню ---
@bot.message_handler(func=lambda m: m.text == "Просмотр меню")
def show_menu(message):
    products = list_products()
    for pid, title, desc, price, photo in products:
        caption = f"<b>{title}</b>\n{desc}\nЦена: {price}$"
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("Добавить в корзину", callback_data=f"add_{pid}"))
        bot.send_photo(message.chat.id, photo, caption=caption, reply_markup=markup)

# --- Callback обработчик ---
@bot.callback_query_handler(func=lambda c: c.data.startswith("add_"))
def callback_add(call):
    tg_id = call.from_user.id
    user = get_user_by_tg(tg_id)
    if not user:
        bot.answer_callback_query(call.id, "Сначала /start")
        return
    user_id = user[0]
    pid = int(call.data.split("_")[1])
    add_to_cart(user_id, pid)
    bot.answer_callback_query(call.id, "Добавлено в корзину ✅")

# --- Посмотреть корзину ---
@bot.message_handler(func=lambda m: m.text == "Посмотреть корзину")
def view_cart(message):
    tg_id = message.from_user.id
    user = get_user_by_tg(tg_id)
    if not user:
        bot.send_message(message.chat.id, "Сначала /start")
        return
    user_id = user[0]
    rows = get_cart(user_id)
    if not rows:
        bot.send_message(message.chat.id, "Корзина пустая.")
        return
    text_lines = []
    total = 0
    for _, title, price, qty, product_id in rows:
        text_lines.append(f"{title} — {qty} x {price} = {qty*price}$")
        total += qty * price
    text_lines.append(f"\nИтого: {total}$")
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Оформить заказ", callback_data="checkout"))
    bot.send_message(message.chat.id, "\n".join(text_lines), reply_markup=markup)

# --- Оформление заказа ---
@bot.callback_query_handler(func=lambda c: c.data == "checkout")
def checkout(call):
    tg_id = call.from_user.id
    user = get_user_by_tg(tg_id)
    user_id = user[0]
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("Наличными", callback_data="pay_cash"))
    markup.add(types.InlineKeyboardButton("Онлайн", callback_data="pay_online"))
    bot.send_message(call.message.chat.id, "Выберите способ оплаты:", reply_markup=markup)

@bot.callback_query_handler(func=lambda c: c.data.startswith("pay_"))
def pay_method(call):
    method = call.data.split("_")[1]
    tg_id = call.from_user.id
    user = get_user_by_tg(tg_id)
    user_id = user[0]
    payment_map = {"cash": "Наличные", "online": "Онлайн"}
    order_id = create_order(user_id, payment_map.get(method, "Неизвестно"))
    if not order_id:
        bot.answer_callback_query(call.id, "Корзина пуста.")
        return
    bot.send_message(call.message.chat.id, f"Заказ оформлен! №{order_id}. Спасибо ❤️")
    bot.send_message(ADMIN_CHAT_ID, f"🆕 Новый заказ #{order_id} от {tg_id}\nСпособ оплаты: {payment_map.get(method)}")
    bot.answer_callback_query(call.id, "Оформлено ✅")

# --- Отслеживание заказов ---
@bot.message_handler(func=lambda m: m.text == "Отслеживание заказа")
def track_orders(message):
    tg_id = message.from_user.id
    user = get_user_by_tg(tg_id)
    user_id = user[0]
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, status, total, payment_method FROM orders WHERE user_id = ?", (user_id,))
    rows = cur.fetchall()
    conn.close()
    if not rows:
        bot.send_message(message.chat.id, "У вас пока нет заказов.")
        return
    msg = "\n".join([f"#{r[0]} — {r[1]} — {r[2]}$ — {r[3]}" for r in rows])
    bot.send_message(message.chat.id, msg)

# --- Помощь ---
@bot.message_handler(func=lambda m: m.text == "Помощь / Связаться с оператором")
def help_user(message):
    bot.send_message(message.chat.id, "Напиши свой вопрос, и я передам оператору.")
    bot.register_next_step_handler(message, forward_to_admin)

def forward_to_admin(message):
    text = f"📩 Сообщение от {message.from_user.id}:\n{message.text}"
    bot.send_message(ADMIN_CHAT_ID, text)
    bot.send_message(message.chat.id, "Сообщение отправлено администратору ✅")

# --- Запуск ---
if __name__ == "__main__":
    init_db()
    print("✅ Бот запущен! База готова:", os.path.abspath(DB))
    bot.polling(none_stop=True)
