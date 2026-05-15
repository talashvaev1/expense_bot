import os
import sqlite3
from telebot import TeleBot, types
from datetime import datetime
from dotenv import load_dotenv

# === НАСТРОЙКИ ===
load_dotenv()
TOKEN = '8246221654:AAGn3T8BZR6934mrYCGKKGGAQMBcTLkOatY'
ADMIN_ID = 7598741454  # твой ID для помощи
DB_PATH = "users.db"

bot = TeleBot(TOKEN, parse_mode="HTML")


# === БАЗА ДАННЫХ ===
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            lang TEXT DEFAULT 'ru',
            joined_at TEXT DEFAULT '',
            notifications INTEGER DEFAULT 1
        )
    """)
    cur.execute("PRAGMA table_info(users)")
    columns = [r[1] for r in cur.fetchall()]
    if "joined_at" not in columns:
        cur.execute("ALTER TABLE users ADD COLUMN joined_at TEXT DEFAULT ''")
    if "notifications" not in columns:
        cur.execute("ALTER TABLE users ADD COLUMN notifications INTEGER DEFAULT 1")
    conn.commit()
    conn.close()


def save_user(user_id, lang):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO users (user_id, lang, joined_at)
        VALUES (?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET lang=excluded.lang
    """, (user_id, lang, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()


def get_user_lang(user_id):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT lang FROM users WHERE user_id=?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return row[0] if row else 'ru'


# === ТЕКСТЫ ===
TEXTS = {
    'ru': {
        'start': '👋 Привет! Выберите язык интерфейса:',
        'about': (
            "🤖 <b>Добро пожаловать!</b>\n\n"
            "Это мощный Telegram-бот на базе искусственного интеллекта (как ChatGPT).\n\n"
            "💡 Он умеет:\n"
            "• Отвечать на любые вопросы\n"
            "• Помогать с учебой и проектами\n"
            "• Писать тексты, статьи и идеи\n"
            "• Переводить и улучшать текст\n"
            "• Объяснять код и ошибки в Python\n\n"
            "💰 Здесь есть <b>платные тарифы</b>, которые дают полный доступ к функциям ИИ.\n"
            "Нажмите кнопку <b>«Тарифы»</b>, чтобы узнать подробнее 👇"
        ),
        'tariffs': '💳 Выберите тарифный план:',
        'profile': '👤 Ваш профиль:\n\nИмя: {name}\nID: <code>{id}</code>\n\nБлагодарим, что вы с нами 💙',
        'help': f'❓ Если у вас возникли вопросы, напишите разработчику: <code>{ADMIN_ID}</code>',
        'payment': '💵 Выберите способ оплаты:',
        'payment_done': '✅ Отлично! После оплаты отправьте чек администратору.\nID администратора: <code>{admin}</code>'
    },
    'kk': {
        'start': '👋 Сәлем! Тілді таңдаңыз:',
        'about': (
            "🤖 <b>Қош келдіңіз!</b>\n\n"
            "Бұл жасанды интеллектке негізделген Telegram-бот (ChatGPT секілді).\n\n"
            "💡 Ол мыналарды істей алады:\n"
            "• Кез келген сұраққа жауап беру\n"
            "• Сабаққа және жобаларға көмектесу\n"
            "• Мәтін және идея жазу\n"
            "• Аудару және түзету\n"
            "• Python кодын түсіндіру\n\n"
            "💰 Мұнда толық мүмкіндіктерді ашатын <b>тарифтер</b> бар.\n"
            "Толығырақ көру үшін <b>«Тарифтер»</b> батырмасын басыңыз 👇"
        ),
        'tariffs': '💳 Тариф жоспарын таңдаңыз:',
        'profile': '👤 Сіздің профиліңіз:\n\nАты: {name}\nID: <code>{id}</code>\n\nБізбен болғаныңызға рахмет 💙',
        'help': f'❓ Сұрақтарыңыз болса, әкімшіге жазыңыз: <code>{ADMIN_ID}</code>',
        'payment': '💵 Төлем әдісін таңдаңыз:',
        'payment_done': '✅ Керемет! Төлем жасағаннан кейін түбіртекті әкімшіге жіберіңіз.\nӘкімші ID: <code>{admin}</code>'
    },
    'en': {
        'start': '👋 Hello! Choose your language:',
        'about': (
            "🤖 <b>Welcome!</b>\n\n"
            "This is an AI-powered Telegram bot (like ChatGPT).\n\n"
            "💡 It can:\n"
            "• Answer any questions\n"
            "• Help with studies or projects\n"
            "• Write essays, posts, and texts\n"
            "• Translate and fix grammar\n"
            "• Explain Python code and errors\n\n"
            "💰 There are <b>premium tariffs</b> for full access.\n"
            "Press <b>“Tariffs”</b> below to learn more 👇"
        ),
        'tariffs': '💳 Choose your plan:',
        'profile': '👤 Your profile:\n\nName: {name}\nID: <code>{id}</code>\n\nThanks for using our bot 💙',
        'help': f'❓ For help, contact admin: <code>{ADMIN_ID}</code>',
        'payment': '💵 Choose a payment method:',
        'payment_done': '✅ Great! After payment, send a receipt to the admin.\nAdmin ID: <code>{admin}</code>'
    }
}


# === КНОПКИ ===
def get_lang_menu():
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("Русский 🇷🇺", callback_data="setlang:ru"),
        types.InlineKeyboardButton("Қазақша 🇰🇿", callback_data="setlang:kk"),
        types.InlineKeyboardButton("English 🇬🇧", callback_data="setlang:en")
    )
    return markup


def get_main_menu(lang):
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("💰 Тарифы" if lang == 'ru' else "💰 Тарифтер" if lang == 'kk' else "💰 Tariffs", callback_data="menu:tariffs"))
    markup.add(types.InlineKeyboardButton("👤 Профиль" if lang == 'ru' else "👤 Профиль" if lang == 'kk' else "👤 Profile", callback_data="menu:profile"))
    markup.add(types.InlineKeyboardButton("❓ Помощь" if lang == 'ru' else "❓ Көмек" if lang == 'kk' else "❓ Help", callback_data="menu:help"))
    return markup


def get_tariff_menu(lang):
    markup = types.InlineKeyboardMarkup()
    button = [
        types.InlineKeyboardButton("🕓 7 дней — 990₸", callback_data="tariff:7"),
        types.InlineKeyboardButton("📅 1 месяц — 2990₸", callback_data="tariff:30"),
        types.InlineKeyboardButton("🗓️ 1 год — 14900₸", callback_data="tariff:365")
        ]
    markup.row(*button)
    markup.add(types.InlineKeyboardButton("🔙 Назад" if lang == 'ru' else "🔙 Артқа" if lang == 'kk' else "🔙 Back", callback_data="back:main"))
    return markup


def get_payment_menu(lang):
    markup = types.InlineKeyboardMarkup()
    markup.add(
        types.InlineKeyboardButton("💳 Kaspi", callback_data="pay:kaspi"),
        types.InlineKeyboardButton("💠 Qiwi", callback_data="pay:qiwi"),
        types.InlineKeyboardButton("💰 Visa / MasterCard", callback_data="pay:visa")
    )
    markup.add(types.InlineKeyboardButton("🔙 Назад", callback_data="menu:tariffs"))
    return markup


# === ОБРАБОТЧИКИ ===
@bot.message_handler(commands=["start"])
def cmd_start(message):
    lang = get_user_lang(message.from_user.id)
    bot.send_message(message.chat.id, TEXTS[lang]['start'], reply_markup=get_lang_menu())


@bot.callback_query_handler(func=lambda c: c.data.startswith("setlang:"))
def callback_setlang(call):
    lang = call.data.split(":")[1]
    save_user(call.from_user.id, lang)
    bot.edit_message_text(TEXTS[lang]['about'], call.message.chat.id, call.message.message_id, reply_markup=get_main_menu(lang))


@bot.callback_query_handler(func=lambda c: c.data.startswith("menu:"))
def callback_menu(call):
    lang = get_user_lang(call.from_user.id)
    action = call.data.split(":")[1]
    if action == "tariffs":
        bot.edit_message_text(TEXTS[lang]['tariffs'], call.message.chat.id, call.message.message_id, reply_markup=get_tariff_menu(lang))
    elif action == "profile":
        bot.edit_message_text(TEXTS[lang]['profile'].format(name=call.from_user.first_name, id=call.from_user.id),
                              call.message.chat.id, call.message.message_id, reply_markup=get_main_menu(lang))
    elif action == "help":
        bot.edit_message_text(TEXTS[lang]['help'], call.message.chat.id, call.message.message_id, reply_markup=get_main_menu(lang))


@bot.callback_query_handler(func=lambda c: c.data.startswith("tariff:"))
def callback_tariff(call):
    lang = get_user_lang(call.from_user.id)
    bot.edit_message_text(TEXTS[lang]['payment'], call.message.chat.id, call.message.message_id, reply_markup=get_payment_menu(lang))


@bot.callback_query_handler(func=lambda c: c.data.startswith("pay:"))
def callback_pay(call):
    lang = get_user_lang(call.from_user.id)
    bot.edit_message_text(TEXTS[lang]['payment_done'].format(admin=ADMIN_ID),
                          call.message.chat.id, call.message.message_id, reply_markup=get_main_menu(lang))


@bot.callback_query_handler(func=lambda c: c.data == "back:main")
def callback_back_main(call):
    lang = get_user_lang(call.from_user.id)
    bot.edit_message_text(TEXTS[lang]['about'], call.message.chat.id, call.message.message_id, reply_markup=get_main_menu(lang))


# === ЗАПУСК ===
if __name__ == "__main__":
    init_db()
    print("✅ Бот запущен без ошибок!")
    bot.polling(none_stop=True)
