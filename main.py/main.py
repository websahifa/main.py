import os
from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.enums import ParseMode
import asyncio
from dotenv import load_dotenv
import google.generativeai as genai

# .env faylidan tokenlarni yuklash
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Gemini API sozlamalari
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-pro')

# Bot va Dispatcher yaratish
bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

@dp.message(CommandStart())
async def on_start(message: Message):
    await message.answer("Assalomu alaykum! Siz menga xarajatlar va hisob-kitoblar bo'yicha yoki har qanday savol yuborishingiz mumkin. Men Gemini AI yordamida javob beraman.")

@dp.message()
async def handle_message(message: Message):
    user_text = message.text
    try:
        response = model.generate_content(user_text)
        reply = response.text if hasattr(response, 'text') else str(response)
    except Exception as e:
        reply = "AI dan javob olishda xatolik yuz berdi."

    await message.answer(reply)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())