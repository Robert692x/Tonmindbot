from aiogram import Router, types
from aiogram.filters import Command

router = Router()

HELP_TEXT = (
    "🤖 AlgoTradeHub AI Bot\n\n"
    "🚀 AI-инструмент для TON\n\n"

    "📋 Команды:\n\n"
    "/connect <адрес>\n"
    "/wallet\n"
    "/portfolio\n"
    "/track <адрес>\n"
    "/ask <вопрос>\n"
    "/upgrade\n"
    "/command\n\n"

    "💰 Подписка: 1 TON / 30 дней\n"
)

COMMAND_TEXT = (
    "📋 Команды:\n\n"
    "/connect <адрес>\n"
    "/wallet\n"
    "/portfolio\n"
    "/track <адрес>\n"
    "/ask <вопрос>\n"
    "/upgrade\n"
    "/help\n"
)

@router.message(Command("help"))
async def help_handler(message: types.Message):
    await message.answer(HELP_TEXT)

@router.message(Command("command"))
async def command_handler(message: types.Message):
    await message.answer(COMMAND_TEXT)