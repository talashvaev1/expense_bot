import sqlite3
from telebot import types
import telebot
import os

TOKEN_TEACHER = '8003722830:AAGxCI4KFffJTrbvvTG0PveXb-ebNZ7PHEo'
TOKEN_STUDENT = '8334239615:AAGlOUh1GoVlcsHHebJXaGDf_dRUePaUd88'
DB = "school.db"
TEACHER_CHAT_ID = 7598741454


def get_conn():
    return sqlite3.connect(DB)

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        content TEXT,
        type TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS st_for_courses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        last_name TEXT NOT NULL,
        name_student TEXT NOT NULL,
        course_name TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()

init_db()

teacher_bot = telebot.TeleBot(TOKEN_TEACHER)
student_bot = telebot.TeleBot(TOKEN_STUDENT)

@teacher_bot.message_handler(commands=['start'])
def start_teacher(message):
    name = message.from_user.first_name or ""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("➕ Добавить курс")
    markup.add("Посмотреть Студентов")
    teacher_bot.send_message(message.chat.id, f"Привет, учитель 👩‍🏫 {name}", reply_markup=markup)

@teacher_bot.message_handler(func=lambda m: m.text == "➕ Добавить курс")
def add_course(message):
    msg = teacher_bot.send_message(message.chat.id, "Введите название курса:")
    teacher_bot.register_next_step_handler(msg, get_course_title)

def get_course_title(message):
    title = message.text
    msg = teacher_bot.send_message(message.chat.id, "Отправьте ссылку или видео:")
    teacher_bot.register_next_step_handler(msg, save_course, title)

def save_course(message, title):
    conn = get_conn()
    cur = conn.cursor()
    if message.content_type == 'video':
        file_id = message.video.file_id
        cur.execute("INSERT INTO courses (title, content, type) VALUES (?, ?, ?)", (title, file_id, 'video'))
    else:
        content = message.text
        cur.execute("INSERT INTO courses (title, content, type) VALUES (?, ?, ?)", (title, content, 'link'))
    conn.commit()
    conn.close()
    teacher_bot.send_message(message.chat.id, "✅ Курс успешно добавлен!")

@student_bot.message_handler(commands=['start'])
def start_student(message):
    name = message.from_user.first_name or ''
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add("📚 Посмотреть Курсы")
    markup.add("Записываться На Курсы")
    markup.add("Задавать Вопросы Учителью")
    markup.add("Оставить Отзыв Курсу")
    student_bot.send_message(message.chat.id, f"Привет {name}", reply_markup=markup)

@student_bot.message_handler(func=lambda m: m.text == "Задавать Вопросы Учителью")
def ask_teacher(message):
    msg = student_bot.send_message(message.chat.id, "✏️ Напиши сообщение для учителя:")
    student_bot.register_next_step_handler(msg, send_to_teacher)

def send_to_teacher(message):
    text = message.text
    student_name = message.from_user.first_name or "Ученик"
    student_bot.send_message(message.chat.id, "✅ Сообщение отправлено учителю!")
    teacher_bot.send_message(TEACHER_CHAT_ID, f"📩 Сообщение от {student_name}:\n\n{text}")


@student_bot.message_handler(func=lambda m: m.text == "Записываться На Курсы")
def save_student(message):
    msg1 = student_bot.send_message(message.chat.id, "Введите Вашу фамилию, имя и курс через запятую:")
    student_bot.register_next_step_handler(msg1, save_student_data)

def save_student_data(message):
    try:
        last_name, name_student, course_name = [x.strip() for x in message.text.split(',')]
        conn = get_conn()
        cur = conn.cursor()
        cur.execute("INSERT INTO st_for_courses (last_name, name_student, course_name) VALUES (?, ?, ?)",
                    (last_name, name_student, course_name))
        conn.commit()
        conn.close()
        student_bot.send_message(message.chat.id, "✅ Вы успешно записались на курс!")
    except:
        student_bot.send_message(message.chat.id, "Ошибка! Введите данные правильно: Фамилия, Имя, Название курса")

@teacher_bot.message_handler(func=lambda m: m.text == "Посмотреть Студентов")
def send_for_teach(message):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT last_name, name_student, course_name FROM st_for_courses")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        teacher_bot.send_message(message.chat.id, "Пока нет записанных студентов.")
        return
    for last_name, name_student, course_name in rows:
        teacher_bot.send_message(message.chat.id, f"{last_name} {name_student} — {course_name}")

@student_bot.message_handler(func=lambda m: m.text == "📚 Посмотреть Курсы")
def show_courses(message):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT title, content, type FROM courses")
    rows = cur.fetchall()
    conn.close()
    if not rows:
        student_bot.send_message(message.chat.id, "Пока нет доступных курсов 📭")
        return
    for title, content, ctype in rows:
        student_bot.send_message(message.chat.id, f"📘 {title}")
        if ctype == 'link':
            student_bot.send_message(message.chat.id, content)
        elif ctype == 'video':
            student_bot.send_video(message.chat.id, content)

if __name__ == "__main__":
    from threading import Thread
    Thread(target=lambda: teacher_bot.polling(none_stop=True)).start()
    Thread(target=lambda: student_bot.polling(none_stop=True)).start()
    print("✅ Бот запущен! База готова:", os.path.abspath(DB))
