import asyncio
from datetime import datetime

import database as db


async def scheduler(bot):
    while True:
        tasks = await db.get_all_tasks()

        for t in tasks:
            task_id, user_id, deadline, done, penalty = t

            if done:
                continue

            if datetime.now() > datetime.fromisoformat(deadline):
                await db.apply_penalty(user_id, penalty)
                await db.complete_task(task_id)

                await bot.send_message(
                    user_id,
                    f"❌ Просрочка!\n-{penalty}"
                )

        await asyncio.sleep(30)