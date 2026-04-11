from aiogram import Router, types
from aiogram.filters import Command

from app.services.subscription import require_sub
from app.services.db import get_user_wallet

router = Router()

@router.message(Command("portfolio"))
async def portfolio_handler(message: types.Message):
    if not await require_sub(message):
        return

    wallet = get_user_wallet(message.from_user.id)

    if not wallet:
        return await message.answer("❌ Сначала подключи кошелек:\n/connect EQ...")

    # 🔥 пока заглушка
    await message.answer(
        f"📊 Портфель\n\n"
        f"Кошелек: {wallet}\n\n"
        f"TON: 0.0\n"
        f"Jettons: скоро\n"
    )