from aiogram import types
from app.services.ton_service import get_balance, get_transactions
from app.services.analytics_service import analyze_wallet
from app.utils.formatter import format_link

async def wallet_handler(message: types.Message):
    address = message.text.split()[1]

    balance = get_balance(address)
    txs = get_transactions(address)
    analysis = analyze_wallet(txs, address, balance)

    await message.answer(
        f"{address}\n"
        f"{balance} TON\n"
        f"{analysis['activity']}\n"
        f"{format_link(address)}"
    )
    