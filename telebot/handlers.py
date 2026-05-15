from aiogram import Router, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from datetime import datetime, timedelta

import database as db

router = Router()


@router.message(Command("start"))
async def start(message: types.Message):
    await db.add_user(message.from_user.id)

    await message.answer(
        "🔥 Привет!\n\n"
        "/add задача | минуты | штраф\n"
        "/tasks\n"
        "/stats"
    )


@router.message(Command("add"))
async def add_task(message: types.Message):
    try:
        data = message.text.split(" ", 1)[1]
        text, minutes, penalty = data.split("|")

        deadline = datetime.now() + timedelta(minutes=int(minutes))

        await db.add_task(
            message.from_user.id,
            text.strip(),
            deadline.isoformat(),
            int(penalty)
        )

        await message.answer("✅ Задача добавлена")

    except:
        await message.answer("❌ Пример:\n/add Кодить | 60 | 500")


@router.message(Command("tasks"))
async def tasks(message: types.Message):
    tasks = await db.get_tasks(message.from_user.id)

    if not tasks:
        await message.answer("Нет задач")
        return

    for t in tasks:
        task_id, text, deadline, done = t

        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text="✅",
                callback_data=f"done_{task_id}"
            )]
        ])

        status = "✅" if done else "❌"

        await message.answer(
            f"{status} {text}\n{deadline}",
            reply_markup=kb
        )


@router.callback_query()
async def done(callback: types.CallbackQuery):
    task_id = int(callback.data.split("_")[1])
    await db.complete_task(task_id)

    await callback.message.edit_text("✅ Выполнено")
    await callback.answer()


@router.message(Command("stats"))
async def stats(message: types.Message):
    total, done, balance = await db.get_stats(message.from_user.id)

    await message.answer(
        f"📊 Всего: {total}\n"
        f"✅ Выполнено: {done}\n"
        f"💰 Баланс: {balance}"
    )