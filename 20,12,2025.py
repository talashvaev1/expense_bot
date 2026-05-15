import os
import asyncio
import uuid
import shutil
import time

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, FSInputFile

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ================= НАСТРОЙКИ =================
TOKEN = "8561548622:AAEdqyk0s0NCB_zjlQaBpn9ufY96FYW8PDs"

bot = Bot(token=TOKEN)
dp = Dispatcher()


# ================= FSM =================
class DownloadState(StatesGroup):
    waiting_for_link = State()
    waiting_for_format = State()


# ================= ВСПОМОГАТЕЛЬНО =================
def get_latest_file(folder: str):
    files = [
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if not f.endswith(".crdownload")
    ]
    if not files:
        return None
    return max(files, key=os.path.getctime)


# ================= SELENIUM =================
def snap_tik_downloader(video_url: str, download_type: str, download_path: str):
    options = webdriver.ChromeOptions()
    options.add_experimental_option("detach", True)

    prefs = {
        "download.default_directory": os.path.abspath(download_path),
        "download.prompt_for_download": False,
        "safebrowsing.enabled": True
    }
    options.add_experimental_option("prefs", prefs)

    browser = webdriver.Chrome(options=options)

    try:
        browser.get("https://snaptik.net/en")
        wait = WebDriverWait(browser, 30)

        # поле для ссылки
        input_box = wait.until(
            EC.element_to_be_clickable((By.CLASS_NAME, "search__input"))
        )
        input_box.send_keys(video_url)

        # кнопка поиска (ВАЖНО: CSS_SELECTOR)
        search_btn = wait.until(
            EC.element_to_be_clickable((By.CLASS_NAME, "btn-red.flex-center"))
        )
        browser.execute_script("arguments[0].click();", search_btn)

        # кнопка скачивания
        if download_type == "mp4":
            selector = ".tik-button-dl.button.dl-success.btn-render"
        else:  # hd / mp3
            selector = ".tik-button-dl.button.dl-success"

        download_btn = wait.until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
        )
        browser.execute_script("arguments[0].click();", download_btn)

        # ждём файл
        timeout = 60
        while timeout > 0:
            file_path = get_latest_file(download_path)
            if file_path:
                return file_path
            time.sleep(1)
            timeout -= 1

        return None

    finally:
        pass  # браузер не закрываем


# ================= BOT =================
@dp.message(Command("start"))
async def start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "🔥 **TikTok Downloader**\n\n"
        "📥 Видео без водяных знаков\n\n"
        "🔗 Отправь ссылку",
        parse_mode="Markdown"
    )
    await state.set_state(DownloadState.waiting_for_link)


@dp.message(DownloadState.waiting_for_link, F.text.contains("tiktok.com"))
async def get_link(message: types.Message, state: FSMContext):
    await state.update_data(video_url=message.text)

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎬 MP4", callback_data="format_mp4")],
        [InlineKeyboardButton(text="💎 MP4 HD", callback_data="format_hd")],
        [InlineKeyboardButton(text="🎵 MP3", callback_data="format_mp3")]
    ])

    await message.answer("⚡ **Выбери формат:**", reply_markup=kb)
    await state.set_state(DownloadState.waiting_for_format)


@dp.callback_query(DownloadState.waiting_for_format)
async def download(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    url = data["video_url"]
    fmt = callback.data.replace("format_", "")

    status = await callback.message.edit_text("⏳ **Скачиваю видео...**")

    task_id = str(uuid.uuid4())
    download_path = os.path.join("downloads", task_id)
    os.makedirs(download_path, exist_ok=True)

    loop = asyncio.get_event_loop()
    file_path = await loop.run_in_executor(
        None,
        snap_tik_downloader,
        url,
        fmt,
        download_path
    )

    if file_path and os.path.exists(file_path):
        size_mb = os.path.getsize(file_path) / (1024 * 1024)

        await status.edit_text("📤 **Отправляю файл...**")

        if size_mb <= 50:
            await callback.message.answer_video(
                FSInputFile(file_path),
                caption="✅ **Готово!**"
            )
        else:
            await callback.message.answer_document(
                FSInputFile(file_path),
                caption="✅ **Готово! (большой файл)**"
            )

        shutil.rmtree(download_path)
    else:
        await status.edit_text("❌ Не удалось получить файл")

    await state.clear()


# ================= MAIN =================
async def main():
    os.makedirs("downloads", exist_ok=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
