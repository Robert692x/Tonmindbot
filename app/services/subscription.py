from services.db import has_active_sub

async def require_sub(message):
    if not has_active_sub(message.from_user.id):
        await message.answer(
            "❌ Доступ только по подписке\n\n"
            "💰 1 TON / 30 дней\n"
            "👉 /upgrade"
        )
        return False
    return True