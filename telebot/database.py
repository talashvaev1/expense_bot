import aiosqlite
from config import DB_NAME


async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            balance INTEGER DEFAULT 1000
        )
        """)

        await db.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            text TEXT,
            deadline TEXT,
            done INTEGER DEFAULT 0,
            penalty INTEGER
        )
        """)
        await db.commit()


async def add_user(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
            (user_id,)
        )
        await db.commit()


async def add_task(user_id, text, deadline, penalty):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        INSERT INTO tasks (user_id, text, deadline, penalty)
        VALUES (?, ?, ?, ?)
        """, (user_id, text, deadline, penalty))
        await db.commit()


async def get_tasks(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("""
        SELECT id, text, deadline, done FROM tasks
        WHERE user_id = ?
        """, (user_id,)) as cursor:
            return await cursor.fetchall()


async def complete_task(task_id):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE tasks SET done = 1 WHERE id = ?",
            (task_id,)
        )
        await db.commit()


async def get_stats(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("""
        SELECT COUNT(*), SUM(done) FROM tasks
        WHERE user_id = ?
        """, (user_id,)) as cursor:
            total, done = await cursor.fetchone()

        async with db.execute("""
        SELECT balance FROM users WHERE user_id = ?
        """, (user_id,)) as cursor:
            balance = (await cursor.fetchone())[0]

    return total, done or 0, balance


async def apply_penalty(user_id, penalty):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        UPDATE users SET balance = balance - ?
        WHERE user_id = ?
        """, (penalty, user_id))
        await db.commit()


async def get_all_tasks():
    async with aiosqlite.connect(DB_NAME) as db:
        async with db.execute("""
        SELECT id, user_id, deadline, done, penalty
        FROM tasks
        """) as cursor:
            return await cursor.fetchall()