import asyncio
from aiogram import Bot, Dispatcher

from config import TOKEN
import database
from handlers import router
from scheduler import scheduler


async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher()

    dp.include_router(router)

    await database.init_db()

    asyncio.create_task(scheduler(bot))

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())