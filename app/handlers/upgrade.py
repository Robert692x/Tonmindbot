from aiogram import Router, types
from aiogram.filters import Command
from app.services.payments import get_payment_link

router = Router()

@router.message(Command("upgrade"))
async def upgrade_handler(message: types.Message):
    link = get_payment_link(message.from_user.id)

    await message.answer(
        f"🚀 Подписка PRO\n\n"
        f"💰 1 TON / 30 дней\n\n"
        f"Оплатить:\n{link}"
    )