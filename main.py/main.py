import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import Message
from aiogram.enums import ParseMode
from aiogram.utils import executor
from dotenv import load_dotenv
import asyncio
import google.generativeai as genai
from aiogram.client.default import DefaultBotProperties
# Load environment variables
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Gemini AI
genai.configure(api_key=GEMINI_API_KEY)
gemini = genai.GenerativeModel("gemini-pro")

# Initialize bot and dispatcher
bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher()

@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer("Assalomu alaykum! Xarajat yoki hisob-kitobga oid savolingizni yoki matningizni yuboring, Gemini AI javob beradi.")

@dp.message()
async def handle_text(message: Message):
    user_text = message.text
    try:
        response = gemini.generate_content(user_text)
        reply = response.text if hasattr(response, "text") else str(response)
        # Gemini javobi uzun bo'lishi mumkin, Telegram 4096 belgidan oshirmaydi
        for i in range(0, len(reply), 4096):
            await message.answer(reply[i:i+4096])
    except Exception as e:
        await message.answer(f"AI xizmatidan javob olishda xatolik yuz berdi:\n{e}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())