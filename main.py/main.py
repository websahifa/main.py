import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import WebAppInfo, ReplyKeyboardMarkup, KeyboardButton
from aiogram.exceptions import TelegramConflictError
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

# 1. Sozlamalar va Log
logging.basicConfig(level=logging.INFO)
load_dotenv()

# Tokenlar
BOT_TOKEN = os.getenv("BOT_TOKEN")
HF_TOKEN = os.getenv("HF_TOKEN")

# 2. Obyektlarni yaratish (Bular tepadagi funksiyalardan oldin turishi shart)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
client = InferenceClient(model="Qwen/Qwen2.5-72B-Instruct", token=HF_TOKEN)

# Foydalanuvchilar xotirasi
user_history = {}

# 3. Funksiyalar (Handlers)

@dp.message(CommandStart())
async def on_start(message: types.Message):
    user_id = message.from_user.id
    user_history[user_id] = [{"role": "system", "content": "Sen foydali yordamchisan."}]
    
    # Netlify havolasi
    web_info = WebAppInfo(url="https://beautiful-churros-c4d707.netlify.app/")
    
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Ilovani ochish", web_app=web_info)]],
        resize_keyboard=True
    )
    
    await message.answer("Hisob-kitob qilish uchun pastdagi tugmani bosing:", reply_markup=kb)

@dp.message(F.web_app_data)
async def on_web_app_data(message: types.Message):
    data = message.web_app_data.data
    user_id = message.from_user.id
    
    # Kelgan ma'lumotni AI xotirasiga qo'shish
    if user_id not in user_history:
        user_history[user_id] = []
    user_history[user_id].append({"role": "user", "content": f"Hisobot: {data}"})
    
    await message.answer(f"✅ Web ilovadan ma'lumot qabul qilindi:\n\n{data}")

@dp.message()
async def handle_message(message: types.Message):
    if not message.text: return
    
    user_id = message.from_user.id
    if user_id not in user_history:
        user_history[user_id] = [{"role": "system", "content": "Sen foydali yordamchisan."}]

    try:
        await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")
        user_history[user_id].append({"role": "user", "content": message.text})

        # Xotirani cheklash
        if len(user_history[user_id]) > 10:
            user_history[user_id] = [user_history[user_id][0]] + user_history[user_id][-9:]

        # AI dan javob olish
        response = client.chat_completion(messages=user_history[user_id], max_tokens=500)
        
        # TO'G'RILANGAN QATOR:
        reply = response.choices[0].message.content
        
        user_history[user_id].append({"role": "assistant", "content": reply})
        await message.answer(str(reply))
        
    except Exception as e:
        logging.error(f"Xato: {e}")
        await message.answer("Xatolik yuz berdi. Iltimos, qayta urinib ko'ring.")


# 4. Botni ishga tushirish
async def main():
    try:
        print("Bot ishga tushdi!")
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except TelegramConflictError:
        print("XATO: Bot boshqa joyda ishlayapti!")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
