from aiogram import Router, types
from aiogram.filters import Command

from app.services.subscription import require_sub

router = Router()

@router.message(Command("track"))
async def track_handler(message: types.Message):
    if not await require_sub(message):
        return

    args = message.text.split()

    if len(args) < 2:
        return await message.answer("❌ Пример:\n/track EQC...")

    wallet = args[1]

    # пока просто сохраняем (или можно позже в БД)
    await message.answer(f"👀 Отслеживание включено:\n{wallet}")