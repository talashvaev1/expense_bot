from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton
import asyncio

# 🔑 Твой токен от BotFather
TOKEN = "8235032825:AAHFxtOP3IwtBRXrIY5iUdkpKgQWpsiVg6s"

bot = Bot(token=TOKEN)
dp = Dispatcher()


# --- Главное меню ---
@dp.message(Command("start"))
async def start_handler(message: Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎨 ИИ для фото", callback_data="photo_ai")],
        [InlineKeyboardButton(text="✍️ ИИ для текста", callback_data="text_ai")],
        [InlineKeyboardButton(text="🎧 ИИ для озвучки", callback_data="voice_ai")],
        [InlineKeyboardButton(text="📹 ИИ для видео", callback_data="video_ai")],
        [InlineKeyboardButton(text="🧠 Все ИИ вместе", callback_data="all_ai")]
    ])

    await message.answer(
        "👋 Привет! Я AI Planet Bot.\n\n"
        "Выбери нужный ИИ-сервис ниже:",
        reply_markup=keyboard
    )


# --- Когда пользователь нажимает кнопку ---
@dp.callback_query()
async def handle_callback(callback: types.CallbackQuery):
    if callback.data == "photo_ai":
        await callback.message.answer(
            "🎨 Перед тем как получить список ИИ для фото, зайди на этот сайт 👇\n"
            "🔗 https://твой_партнерский_сайт.com\n\n"
            "После этого я покажу лучшие ИИ для фото 📸"
        )

    elif callback.data == "text_ai":
        await callback.message.answer(
            "✍️ Перейди по ссылке и вернись сюда:\n"
            "🔗 https://твой_партнерский_сайт.com\n\n"
            "Вот топ ИИ для текста:\n"
            "• ChatGPT\n• Claude\n• Gemini\n• Perplexity"
        )

    elif callback.data == "voice_ai":
        await callback.message.answer(
            "🎧 Перейди по ссылке для активации:\n"
            "🔗 https://твой_партнерский_сайт.com\n\n"
            "Вот лучшие ИИ для озвучки:\n"
            "• ElevenLabs\n• Play.ht\n• Speechify"
        )

    elif callback.data == "video_ai":
        await callback.message.answer(
            "📹 Зайди на сайт 👇\n"
            "🔗 https://твой_партнерский_сайт.com\n\n"
            "ИИ для видео:\n"
            "• RunwayML\n• Pika Labs\n• Synthesia"
        )

    elif callback.data == "all_ai":
        await callback.message.answer(
            "🧠 Перейди на сайт 👇\n"
            "🔗 https://твой_партнерский_сайт.com\n\n"
            "Вот список всех ИИ-сервисов 🔥:\n"
            "• ChatGPT\n• Midjourney\n• Runway\n• ElevenLabs\n• Synthesia\n• Stable Diffusion\n• Claude\n• D-ID и др."
        )

    await callback.answer()  # чтобы кнопка не зависала


# --- Запуск бота ---
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
