import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.utils.markdown import hbold
import asyncio
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

# Tokenlarni .env faylidan yuklab olamiz
load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')
HF_TOKEN = os.getenv('HF_TOKEN')

# HuggingFace modeli
MODEL_ID = "HuggingFaceH4/zephyr-7b-beta"
hf_client = InferenceClient(MODEL_ID, token=HF_TOKEN)

bot = Bot(token=BOT_TOKEN, parse_mode="HTML")
dp = Dispatcher()

system_prompt = (
    "Siz foydalanuvchi yozgan xarajatlarni tahlil qiluvchi va unga o'zbek tilida foydali maslahat bera oladigan AI yordamchisiz. "
    "Foydalanuvchi xarajat yozuvini yuboradi, siz uni qisqacha tahlil qiling va foydali maslahat bering. "
    "Masalan: 'Bugun 50000 so'mga go'sht oldim' deb yozilsa, uni analiz qiling va maslahatingizni o'zbek tilida yozing."
)

async def analyze_expense(expense_text: str) -> str:
    prompt = (
        f"<s>[INST] {system_prompt}\n"
        f"{expense_text}\n[/INST]\n"
    )
    # Ma'lumotni modelga yuboramiz
    response = hf_client.text_generation(prompt, max_new_tokens=200, temperature=0.7, do_sample=True)
    return response.strip()

@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer(
        "Assalomu alaykum! Menga xarajatlaringizni yozing, men ularni tahlil qilib, o'zbek tilida maslahat beraman.\n"
        "Masalan: 'Bugun 50000 so'mga go'sht oldim'"
    )

@dp.message(F.text)
async def handle_expense(message: Message):
    user_input = message.text
    await message.answer("<i>Xabaringiz tahlil qilinmoqda, iltimos kuting...</i>")
    analysis = await asyncio.to_thread(analyze_expense, user_input)
    # AI javobini foydalanuvchiga yuboramiz
    await message.answer(hbold("AI tavsiyasi:") + f"\n{analysis}")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())