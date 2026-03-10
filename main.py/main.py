import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.enums import ParseMode
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

# .env faylidan ma'lumotlarni yuklash
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
HF_TOKEN = os.getenv("HF_TOKEN")

# Hugging Face AI sozlamalari (Llama-3 modeli)
client = InferenceClient(model="meta-llama/Meta-Llama-3-8B-Instruct", token=HF_TOKEN)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message(CommandStart())
async def on_start(message: types.Message):
    await message.answer("<b>Assalomu alaykum!</b> Men Hugging Face AI yordamida ishlovchi aqlli botman. Savolingizni yozing!", parse_mode=ParseMode.HTML)

@dp.message()
async def handle_message(message: types.Message):
    try:
        # AI ga so'rov yuborish
        prompt = f"Foydalanuvchi: {message.text}\nJavobni o'zbek tilida, qisqa va tushunarli qilib yoz."

        # AI dan javob olish
        response = client.text_generation(prompt, max_new_tokens=500)
        await message.answer(response)

    except Exception as e:
        print(f"Xato yuz berdi: {e}")
        await message.answer("AI hozircha javob bera olmayapti. Token yoki internetni tekshiring.")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
