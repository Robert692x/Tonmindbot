from aiogram import Router, types
from aiogram.filters import Command
from app.services.db import save_user_wallet

router = Router()

@router.message(Command("connect"))
async def connect_wallet(message: types.Message):
    args = message.text.split()

    if len(args) < 2:
        return await message.answer("Пример: /connect EQ...")

    wallet = args[1]

    save_user_wallet(message.from_user.id, wallet)

    await message.answer(f"✅ Кошелек привязан:\n{wallet}")