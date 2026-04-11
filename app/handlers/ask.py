from aiogram import Router, types
from aiogram.filters import Command

router = Router()

@router.message(Command("ask"))
async def ask_handler(message: types.Message):
    text = message.text.replace("/ask", "").strip()

    if not text:
        return await message.answer("Напиши вопрос: /ask ...")

    await message.answer(f"🤖 Ответ:\n{text}")