print("🔥 VERSION 2.0")
import asyncio
import logging
import requests
import datetime

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from openai import OpenAI

# ================= CONFIG =================
API_TOKEN = " "
OPENAI_API_KEY = " "
CMC_API_KEY = " "

TON_API = "https://tonapi.io/v2"
CMC_URL = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
client = OpenAI(api_key=OPENAI_API_KEY)

# ================= STATE =================
user_state = {}

# ================= UI =================
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💼 Wallet", callback_data="wallet")],
        [InlineKeyboardButton(text="📊 Analytics", callback_data="analytics")],
        [InlineKeyboardButton(text="💰 Price", callback_data="price")],
        [InlineKeyboardButton(text="🤖 AI", callback_data="ai")]
    ])

# ================= UTILS =================
def safe_get(url, headers=None, params=None):
    try:
        return requests.get(url, headers=headers, params=params, timeout=10).json()
    except:
        return {}

def format_time(ts):
    try:
        return datetime.datetime.fromtimestamp(ts).strftime("%d %b %H:%M")
    except:
        return "-"

# ================= START =================
@dp.message(Command("start"))
async def start(message: types.Message):
    await message.answer(
        "🚀 TON AI BOT\n\nВыбери действие:",
        reply_markup=main_menu()
    )

# ================= CALLBACKS =================
@dp.callback_query(F.data == "wallet")
async def wallet_btn(callback: types.CallbackQuery):
    user_state[callback.from_user.id] = "wallet"
    await callback.message.answer("Введите адрес кошелька:")

@dp.callback_query(F.data == "analytics")
async def analytics_btn(callback: types.CallbackQuery):
    user_state[callback.from_user.id] = "analytics"
    await callback.message.answer("Введите адрес кошелька:")

@dp.callback_query(F.data == "price")
async def price_btn(callback: types.CallbackQuery):
    user_state[callback.from_user.id] = "price"
    await callback.message.answer("Введите символ (BTC, ETH):")

@dp.callback_query(F.data == "ai")
async def ai_btn(callback: types.CallbackQuery):
    user_state[callback.from_user.id] = "ai"
    await callback.message.answer("Введите вопрос:")

# ================= MAIN INPUT =================
@dp.message()
async def handle_input(message: types.Message):
    user_id = message.from_user.id
    state = user_state.get(user_id)

    if not state:
        return

    text = message.text.strip()

    # ===== WALLET =====
    if state == "wallet":
        address = text

        acc = safe_get(f"{TON_API}/accounts/{address}")
        balance = int(acc.get("balance", 0)) / 1e9

        data = safe_get(f"{TON_API}/accounts/{address}/events")
        events = data.get("events", [])[:5]

        tx_text = ""
        for e in events:
            ts = e.get("timestamp", 0)

            for act in e.get("actions", []):
                if act.get("type") == "TonTransfer":
                    info = act["TonTransfer"]

                    amt = int(info["amount"]) / 1e9
                    receiver = info["recipient"]["address"]

                    direction = "⬇️ IN" if receiver == address else "⬆️ OUT"

                    tx_text += f"{format_time(ts)} | {direction} {round(amt,4)} TON\n"

        if not tx_text:
            tx_text = "Нет транзакций"

        await message.answer(
            f"💼 Wallet\n{address}\n\n"
            f"💰 {round(balance,2)} TON\n\n"
            f"📊 TX:\n{tx_text}",
            reply_markup=main_menu()
        )

    # ===== ANALYTICS =====
    elif state == "analytics":
        address = text

        data = safe_get(f"{TON_API}/accounts/{address}/events")
        events = data.get("events", [])[:50]

        ins, outs = 0, 0

        for e in events:
            for act in e.get("actions", []):
                if act.get("type") == "TonTransfer":
                    if act["TonTransfer"]["recipient"]["address"] == address:
                        ins += 1
                    else:
                        outs += 1

        await message.answer(
            f"📊 Analytics\n\nIN: {ins}\nOUT: {outs}\nTX: {len(events)}",
            reply_markup=main_menu()
        )

    # ===== PRICE =====
    elif state == "price":
        symbol = text.upper()

        headers = {"X-CMC_PRO_API_KEY": CMC_API_KEY}
        res = safe_get(CMC_URL, headers=headers, params={"symbol": symbol})

        try:
            data = res["data"][symbol]["quote"]["USD"]

            await message.answer(
                f"{symbol}\n${data['price']:.2f}\n24h: {round(data['percent_change_24h'],2)}%",
                reply_markup=main_menu()
            )
        except:
            await message.answer("❌ Ошибка цены", reply_markup=main_menu())

    # ===== AI =====
    elif state == "ai":
        question = text.lower()

        if "price" in question or "цена" in question:
            await message.answer("Используй /price BTC", reply_markup=main_menu())
            return

        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "Crypto assistant for TON"},
                    {"role": "user", "content": question}
                ],
                temperature=0.5
            )

            await message.answer(
                response.choices[0].message.content,
                reply_markup=main_menu()
            )
        except Exception as e:
            print("AI ERROR:", e)
            await message.answer("❌ AI ошибка", reply_markup=main_menu())

    # сброс состояния
    user_state[user_id] = None

# ================= MAIN =================
async def main():
    print("🚀 BOT STARTED UI FINAL")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())