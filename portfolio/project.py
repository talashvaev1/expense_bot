import sqlite3
import io
import csv
import logging
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

# ─────────────────────────────────────────────
# ЛОГИРОВАНИЕ
# ─────────────────────────────────────────────
logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────
# КОНФИГ — вставь свой токен сюда
# ─────────────────────────────────────────────
TOKEN = "8947014542:AAEJvR2FwioAz1Wi_YVEDjjiYQYRXFAS5ng"
DB = "expenses.db"


# ═════════════════════════════════════════════
# БАЗА ДАННЫХ
# ═════════════════════════════════════════════

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    # Создаём таблицы если их нет
    c.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id  INTEGER NOT NULL,
            category TEXT    NOT NULL,
            amount   REAL    NOT NULL,
            note     TEXT    DEFAULT '',
            date     TEXT    NOT NULL
        )
    """)

    # Добавляем колонку note если её нет (для старых баз данных)
    try:
        c.execute("ALTER TABLE expenses ADD COLUMN note TEXT DEFAULT ''")
        logger.info("Колонка note добавлена в таблицу expenses")
    except sqlite3.OperationalError:
        pass  # Колонка уже существует — всё хорошо

    c.execute("""
        CREATE TABLE IF NOT EXISTS limits (
            user_id       INTEGER NOT NULL,
            category      TEXT    NOT NULL,
            monthly_limit REAL    NOT NULL,
            PRIMARY KEY (user_id, category)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            user_id        INTEGER PRIMARY KEY,
            monthly_budget REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()
    logger.info("База данных готова: %s", DB)


def add_expense(user_id: int, category: str, amount: float, note: str = "") -> int:
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "INSERT INTO expenses (user_id, category, amount, note, date) VALUES (?, ?, ?, ?, ?)",
        (user_id, category.lower().strip(), amount, note.strip(), datetime.now().strftime("%Y-%m-%d"))
    )
    row_id = c.lastrowid
    conn.commit()
    conn.close()
    return row_id


def delete_last(user_id: int) -> bool:
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "DELETE FROM expenses WHERE id = (SELECT MAX(id) FROM expenses WHERE user_id = ?)",
        (user_id,)
    )
    deleted = c.rowcount > 0
    conn.commit()
    conn.close()
    return deleted


def get_stats(user_id: int, period: str = "month"):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    if period == "month":
        date_filter = "strftime('%Y-%m', date) = strftime('%Y-%m', 'now')"
    elif period == "week":
        date_filter = "date >= date('now', '-7 days')"
    else:
        date_filter = "strftime('%Y', date) = strftime('%Y', 'now')"
    c.execute(f"""
        SELECT category, SUM(amount), COUNT(*)
        FROM expenses
        WHERE user_id = ? AND {date_filter}
        GROUP BY category
        ORDER BY SUM(amount) DESC
    """, (user_id,))
    rows = c.fetchall()
    conn.close()
    return rows


def get_total(user_id: int, period: str = "month") -> float:
    return sum(r[1] for r in get_stats(user_id, period))


def get_history(user_id: int, limit: int = 10):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "SELECT id, category, amount, note, date FROM expenses WHERE user_id = ? ORDER BY id DESC LIMIT ?",
        (user_id, limit)
    )
    rows = c.fetchall()
    conn.close()
    return rows


def set_limit(user_id: int, category: str, amount: float):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "INSERT OR REPLACE INTO limits (user_id, category, monthly_limit) VALUES (?, ?, ?)",
        (user_id, category.lower().strip(), amount)
    )
    conn.commit()
    conn.close()


def get_limits(user_id: int):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT category, monthly_limit FROM limits WHERE user_id = ?", (user_id,))
    rows = c.fetchall()
    conn.close()
    return rows


def get_limit_for_category(user_id: int, category: str):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "SELECT monthly_limit FROM limits WHERE user_id = ? AND category = ?",
        (user_id, category.lower().strip())
    )
    row = c.fetchone()
    conn.close()
    return row[0] if row else None


def get_spent_category(user_id: int, category: str) -> float:
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        SELECT SUM(amount) FROM expenses
        WHERE user_id = ? AND category = ?
        AND strftime('%Y-%m', date) = strftime('%Y-%m', 'now')
    """, (user_id, category.lower().strip()))
    row = c.fetchone()
    conn.close()
    return row[0] or 0.0


def set_budget(user_id: int, amount: float):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "INSERT OR REPLACE INTO budgets (user_id, monthly_budget) VALUES (?, ?)",
        (user_id, amount)
    )
    conn.commit()
    conn.close()


def get_budget(user_id: int):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT monthly_budget FROM budgets WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else None


def get_daily_average(user_id: int) -> float:
    day_of_month = datetime.now().day
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        SELECT SUM(amount) FROM expenses
        WHERE user_id = ? AND strftime('%Y-%m', date) = strftime('%Y-%m', 'now')
    """, (user_id,))
    row = c.fetchone()
    conn.close()
    total = row[0] or 0.0
    return total / day_of_month if day_of_month > 0 else 0.0


def export_to_csv(user_id: int) -> str:
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute(
        "SELECT date, category, amount, note FROM expenses WHERE user_id = ? ORDER BY date DESC",
        (user_id,)
    )
    rows = c.fetchall()
    conn.close()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Дата", "Категория", "Сумма", "Заметка"])
    writer.writerows(rows)
    return output.getvalue()


def get_top_day(user_id: int):
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        SELECT date, SUM(amount) as total FROM expenses
        WHERE user_id = ? AND strftime('%Y-%m', date) = strftime('%Y-%m', 'now')
        GROUP BY date ORDER BY total DESC LIMIT 1
    """, (user_id,))
    row = c.fetchone()
    conn.close()
    return row


# ═════════════════════════════════════════════
# ВСПОМОГАТЕЛЬНЫЕ
# ═════════════════════════════════════════════

def progress_bar(spent: float, limit: float) -> str:
    percent = min(spent / limit, 1.0)
    filled = int(percent * 10)
    bar = "█" * filled + "░" * (10 - filled)
    emoji = "🔴" if percent >= 1.0 else "🟡" if percent >= 0.8 else "🟢"
    return f"{emoji} [{bar}] {percent * 100:.0f}%"


# ═════════════════════════════════════════════
# ОБРАБОТЧИКИ
# ═════════════════════════════════════════════

async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.message.from_user.first_name
    await update.message.reply_text(
        f"Привет, {name}! 👋 Я твой бот для трекинга расходов.\n\n"
        "📝 *Как добавить трату:*\n"
        "   еда 1500\n"
        "   кофе 450 латте в центре\n\n"
        "📋 *Все команды:*\n"
        "/stats — расходы за месяц\n"
        "/week — расходы за неделю\n"
        "/year — итоги года\n"
        "/history — последние 10 трат\n"
        "/limit еда 20000 — лимит на категорию\n"
        "/limits — все лимиты с прогрессом\n"
        "/budget 150000 — бюджет на месяц\n"
        "/forecast — прогноз до конца месяца\n"
        "/top — самый дорогой день\n"
        "/export — скачать CSV\n"
        "/delete — удалить последнюю трату",
        parse_mode="Markdown"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw = update.message.text.strip()
    user_id = update.message.from_user.id

    parts = raw.split(maxsplit=2)

    if len(parts) < 2:
        await update.message.reply_text(
            "Напиши: *категория сумма*\n"
            "Примеры:\n"
            "  еда 1500\n"
            "  кофе 450 латте\n"
            "  такси 2000 поездка домой",
            parse_mode="Markdown"
        )
        return

    category = parts[0].lower().strip()
    amount_str = parts[1].replace(",", ".").replace(" ", "")

    try:
        amount = float(amount_str)
        if amount <= 0:
            raise ValueError
    except ValueError:
        await update.message.reply_text(
            f"❌ Не могу распознать сумму: *{parts[1]}*\n"
            "Напиши обычное число, например: еда *1500*",
            parse_mode="Markdown"
        )
        return

    note = parts[2].strip() if len(parts) == 3 else ""

    try:
        add_expense(user_id, category, amount, note)
    except Exception as e:
        logger.error("Ошибка записи в БД: %s", e)
        await update.message.reply_text(f"❌ Ошибка: {e}")
        return

    reply = f"✅ *{category.capitalize()}* — {amount:,.0f} тг"
    if note:
        reply += f" _{note}_"

    lim = get_limit_for_category(user_id, category)
    if lim:
        spent = get_spent_category(user_id, category)
        bar = progress_bar(spent, lim)
        reply += f"\n\n{bar}\n{spent:,.0f} / {lim:,.0f} тг"
        if spent >= lim:
            reply += "\n⚠️ Лимит превышен!"
        elif spent >= lim * 0.8:
            reply += "\n⚠️ Лимит почти исчерпан!"

    await update.message.reply_text(reply, parse_mode="Markdown")


async def handle_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    rows = get_stats(user_id, "month")
    if not rows:
        await update.message.reply_text("Нет записей за этот месяц.\n\nДобавь трату: еда 1500")
        return

    month = datetime.now().strftime("%B %Y")
    text = f"📊 *Расходы за {month}:*\n\n"
    total = 0.0
    for category, amount, count in rows:
        text += f"• {category.capitalize()}: {amount:,.0f} тг ({count} раз)\n"
        total += amount

    text += f"\n💰 *Итого: {total:,.0f} тг*"

    budget = get_budget(user_id)
    if budget:
        bar = progress_bar(total, budget)
        text += f"\n\nБюджет месяца:\n{bar}\n{total:,.0f} / {budget:,.0f} тг"

    await update.message.reply_text(text, parse_mode="Markdown")


async def handle_week(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    rows = get_stats(user_id, "week")
    if not rows:
        await update.message.reply_text("Нет записей за последние 7 дней.")
        return

    text = "📅 *Расходы за последние 7 дней:*\n\n"
    total = 0.0
    for category, amount, count in rows:
        text += f"• {category.capitalize()}: {amount:,.0f} тг\n"
        total += amount
    text += f"\n💰 *Итого: {total:,.0f} тг*"
    await update.message.reply_text(text, parse_mode="Markdown")


async def handle_history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    rows = get_history(user_id, 10)
    if not rows:
        await update.message.reply_text("История пуста.")
        return

    text = "🕘 *Последние траты:*\n\n"
    for row_id, category, amount, note, date in rows:
        note_str = f" — {note}" if note else ""
        text += f"#{row_id} `{date}`  {category.capitalize()}: {amount:,.0f} тг{note_str}\n"
    await update.message.reply_text(text, parse_mode="Markdown")


async def handle_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if delete_last(user_id):
        await update.message.reply_text("🗑 Последняя запись удалена.")
    else:
        await update.message.reply_text("Нет записей для удаления.")


async def handle_set_limit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    args = context.args
    if len(args) != 2:
        await update.message.reply_text("Формат: /limit категория сумма\nПример: /limit еда 20000")
        return
    category = args[0].lower()
    try:
        amount = float(args[1].replace(",", "."))
    except ValueError:
        await update.message.reply_text("Сумма должна быть числом.")
        return
    set_limit(user_id, category, amount)
    await update.message.reply_text(f"✅ Лимит для «{category}» установлен: {amount:,.0f} тг/месяц")


async def handle_limits(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    limits = get_limits(user_id)
    if not limits:
        await update.message.reply_text("Нет установленных лимитов.\nУстанови: /limit еда 20000")
        return

    text = "🎯 *Лимиты на этот месяц:*\n\n"
    for category, lim in limits:
        spent = get_spent_category(user_id, category)
        bar = progress_bar(spent, lim)
        text += f"*{category.capitalize()}*\n{bar}\n{spent:,.0f} / {lim:,.0f} тг\n\n"
    await update.message.reply_text(text, parse_mode="Markdown")


async def handle_set_budget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    args = context.args
    if len(args) != 1:
        await update.message.reply_text("Формат: /budget сумма\nПример: /budget 150000")
        return
    try:
        amount = float(args[0].replace(",", "."))
    except ValueError:
        await update.message.reply_text("Сумма должна быть числом.")
        return
    set_budget(user_id, amount)
    await update.message.reply_text(f"✅ Бюджет на месяц: {amount:,.0f} тг")


async def handle_forecast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    daily_avg = get_daily_average(user_id)
    if daily_avg == 0:
        await update.message.reply_text("Недостаточно данных для прогноза.\nДобавь несколько трат.")
        return

    today = datetime.now()
    days_left = 30 - today.day
    spent_so_far = get_total(user_id, "month")
    forecast_total = spent_so_far + (daily_avg * days_left)

    text = (
        f"🔮 *Прогноз на месяц:*\n\n"
        f"Потрачено сейчас: {spent_so_far:,.0f} тг\n"
        f"Средний день: {daily_avg:,.0f} тг\n"
        f"Осталось дней: {days_left}\n"
        f"Прогноз итого: {forecast_total:,.0f} тг\n"
    )

    budget = get_budget(user_id)
    if budget:
        diff = budget - forecast_total
        if diff < 0:
            text += f"\n⚠️ Превысишь бюджет на {abs(diff):,.0f} тг!"
        else:
            text += f"\n✅ Уложишься в бюджет, останется {diff:,.0f} тг"

    await update.message.reply_text(text, parse_mode="Markdown")


async def handle_top(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    row = get_top_day(user_id)
    if not row:
        await update.message.reply_text("Нет данных за этот месяц.")
        return
    date, total = row
    await update.message.reply_text(
        f"📈 *Самый дорогой день месяца:*\n\n📅 {date}\n💸 {total:,.0f} тг",
        parse_mode="Markdown"
    )


async def handle_export(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    csv_data = export_to_csv(user_id)
    if not csv_data.strip():
        await update.message.reply_text("Нет данных для экспорта.")
        return
    bio = io.BytesIO(csv_data.encode("utf-8-sig"))
    bio.name = f"expenses_{datetime.now().strftime('%Y_%m')}.csv"
    await update.message.reply_document(
        document=bio,
        filename=bio.name,
        caption="📁 Все твои расходы"
    )


async def handle_year(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""
        SELECT strftime('%m', date) as month, SUM(amount)
        FROM expenses
        WHERE user_id = ? AND strftime('%Y', date) = strftime('%Y', 'now')
        GROUP BY month ORDER BY month
    """, (user_id,))
    rows = c.fetchall()
    conn.close()

    if not rows:
        await update.message.reply_text("Нет данных за этот год.")
        return

    month_names = {
        "01": "Январь",  "02": "Февраль", "03": "Март",
        "04": "Апрель",  "05": "Май",     "06": "Июнь",
        "07": "Июль",    "08": "Август",  "09": "Сентябрь",
        "10": "Октябрь", "11": "Ноябрь",  "12": "Декабрь"
    }

    text = f"📆 *Расходы по месяцам {datetime.now().year}:*\n\n"
    grand_total = 0.0
    max_amount = max(r[1] for r in rows)

    for month_num, amount in rows:
        name = month_names.get(month_num, month_num)
        bar_len = int((amount / max_amount) * 12)
        bar = "█" * bar_len
        text += f"`{name[:3]}` {bar} {amount:,.0f} тг\n"
        grand_total += amount

    text += f"\n💰 *Всего за год: {grand_total:,.0f} тг*"
    await update.message.reply_text(text, parse_mode="Markdown")


# ═════════════════════════════════════════════
# ЗАПУСК
# ═════════════════════════════════════════════

def main():
    init_db()

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start",    handle_start))
    app.add_handler(CommandHandler("stats",    handle_stats))
    app.add_handler(CommandHandler("week",     handle_week))
    app.add_handler(CommandHandler("year",     handle_year))
    app.add_handler(CommandHandler("history",  handle_history))
    app.add_handler(CommandHandler("delete",   handle_delete))
    app.add_handler(CommandHandler("limit",    handle_set_limit))
    app.add_handler(CommandHandler("limits",   handle_limits))
    app.add_handler(CommandHandler("budget",   handle_set_budget))
    app.add_handler(CommandHandler("forecast", handle_forecast))
    app.add_handler(CommandHandler("top",      handle_top))
    app.add_handler(CommandHandler("export",   handle_export))

    # Этот обработчик ВСЕГДА последним
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Бот запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()