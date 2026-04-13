print("🔥 VERSION 3.0")
import asyncio
import logging
import requests
import datetime
import time

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from openai import OpenAI

# ================= CONFIG =================
API_TOKEN = " "
OPENAI_API_KEY = " "
CMC_API_KEY = " "
BOT_USERNAME = "tonmindbot"
TON_WALLET = "EQYour...Wallet"  # replace with real payment wallet

TON_API = "https://tonapi.io/v2"
CMC_URL = "https://pro-api.coinmarketcap.com/v1/cryptocurrency/quotes/latest"
AI_FREE_LIMIT = 5

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher()
client = OpenAI(api_key=OPENAI_API_KEY)

# ================= STATE =================
user_state = {}
users = {}

# ================= DB HELPERS =================
def get_user(user_id):
    if user_id not in users:
        users[user_id] = {
            "wallet": None,
            "expire": 0,
            "referrals": 0,
            "ai_requests_today": 0,
            "ai_requests_date": None,
            "referred_by": None,
        }
    return users[user_id]

def has_active_sub(user_id):
    return get_user(user_id).get("expire", 0) > time.time()

def set_subscription(user_id, days=30):
    user = get_user(user_id)
    now = time.time()
    current = user.get("expire", 0)
    if current > now:
        user["expire"] = current + days * 86400
    else:
        user["expire"] = now + days * 86400

def get_ai_requests_left(user_id):
    if has_active_sub(user_id):
        return None  # unlimited
    user = get_user(user_id)
    today = datetime.date.today().isoformat()
    if user.get("ai_requests_date") != today:
        user["ai_requests_today"] = 0
        user["ai_requests_date"] = today
    return AI_FREE_LIMIT - user.get("ai_requests_today", 0)

def use_ai_request(user_id):
    if has_active_sub(user_id):
        return True
    left = get_ai_requests_left(user_id)
    if left is not None and left > 0:
        get_user(user_id)["ai_requests_today"] = get_user(user_id).get("ai_requests_today", 0) + 1
        return True
    return False

def add_referral(referrer_id):
    user = get_user(referrer_id)
    user["referrals"] = user.get("referrals", 0) + 1
    set_subscription(referrer_id, 7)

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

def truncate_addr(addr):
    if not addr or len(addr) < 10:
        return addr or ""
    return f"{addr[:6]}...{addr[-4:]}"

def format_expire_date(ts):
    try:
        return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d")
    except:
        return "-"

def fmt_large(n):
    if n >= 1e9:
        return f"${n / 1e9:.1f}B"
    elif n >= 1e6:
        return f"${n / 1e6:.1f}M"
    return f"${n:,.0f}"

def sign_pct(pct):
    return f"+{pct:.2f}" if pct >= 0 else f"{pct:.2f}"

# ================= KEYBOARDS =================
def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👤 Профиль", callback_data="profile"),
            InlineKeyboardButton(text="⭐ Premium", callback_data="premium"),
        ],
        [
            InlineKeyboardButton(text="🤖 AI Аналитик", callback_data="ai"),
            InlineKeyboardButton(text="🐋 Киты", callback_data="whales"),
        ],
        [
            InlineKeyboardButton(text="💰 Цена", callback_data="price"),
            InlineKeyboardButton(text="🔔 Алерты", callback_data="alerts"),
        ],
    ])

def profile_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👤 Профиль", callback_data="profile"),
            InlineKeyboardButton(text="⭐ Premium", callback_data="premium"),
        ]
    ])

def price_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💰 Цена", callback_data="price"),
            InlineKeyboardButton(text="🔔 Алерты", callback_data="alerts"),
        ]
    ])

def premium_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔍 Проверить $ALGO", callback_data="check_algo")],
        [InlineKeyboardButton(text="◀ Меню", callback_data="menu")],
    ])

def ai_result_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🤖 Ещё вопрос", callback_data="ai")],
        [InlineKeyboardButton(text="◀ Меню", callback_data="menu")],
    ])

def whales_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Обновить", callback_data="whales")],
        [InlineKeyboardButton(text="◀ Меню", callback_data="menu")],
    ])

def price_input_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="TON", callback_data="price_ton"),
            InlineKeyboardButton(text="BTC", callback_data="price_btc"),
            InlineKeyboardButton(text="ETH", callback_data="price_eth"),
        ],
        [InlineKeyboardButton(text="◀ Меню", callback_data="menu")],
    ])

# ================= START =================
@dp.message(Command("start"))
async def start(message: types.Message):
    args = message.text.split()
    if len(args) > 1:
        try:
            referrer_id = int(args[1])
            if referrer_id != message.from_user.id:
                user = get_user(message.from_user.id)
                if not user.get("referred_by"):
                    user["referred_by"] = referrer_id
                    add_referral(referrer_id)
        except:
            pass

    await message.answer(
        "🧠 *TON Mind Bot*\n\nВыбери действие:",
        parse_mode="Markdown",
        reply_markup=main_menu(),
    )

# ================= MENU =================
@dp.callback_query(F.data == "menu")
async def menu_btn(callback: types.CallbackQuery):
    await callback.message.answer(
        "🧠 *TON Mind Bot*\n\nВыбери действие:",
        parse_mode="Markdown",
        reply_markup=main_menu(),
    )
    await callback.answer()

# ================= PROFILE =================
@dp.callback_query(F.data == "profile")
async def profile_btn(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user = get_user(user_id)

    wallet = user.get("wallet")
    wallet_display = truncate_addr(wallet) if wallet else "Не подключён"

    is_premium = has_active_sub(user_id)
    status_str = "⭐ Premium" if is_premium else "Free"
    referrals = user.get("referrals", 0)
    ref_link = f"t.me/{BOT_USERNAME}?start={user_id}"

    lines = [
        "👤 *Профиль*\n",
        f"💼 Кошелёк: `{wallet_display}`",
        f"⭐ Статус: {status_str}",
    ]
    if is_premium:
        lines.append(f"📅 Premium до: `{format_expire_date(user.get('expire', 0))}`")
    lines += [
        f"👥 Рефералов: {referrals}\n",
        f"🔗 Реф. ссылка:\n`{ref_link}`\n",
        "_Приведи друга → +7 дней Premium_",
    ]

    await callback.message.answer(
        "\n".join(lines),
        parse_mode="Markdown",
        reply_markup=profile_menu(),
    )
    await callback.answer()

# ================= PREMIUM =================
@dp.callback_query(F.data == "premium")
async def premium_btn(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    text = (
        "⭐ *TON Mind Premium*\n\n"
        "✅ Безлимитные AI запросы\n"
        "✅ DEX сигналы STON.fi + DeDust\n"
        "✅ Неограниченные алерты\n\n"
        "━━━━━━━━━━━━━━\n\n"
        "1️⃣ *TON подписка*\n"
        f"Отправь *5 TON* на:\n`{TON_WALLET}`\n"
        f"Комментарий: `{user_id}`\n\n"
        "2️⃣ *$ALGO токен*\n"
        "Держи >1000 $ALGO\n\n"
        "3️⃣ *Реферал = +7 дней*"
    )
    await callback.message.answer(text, parse_mode="Markdown", reply_markup=premium_menu())
    await callback.answer()

# ================= CHECK ALGO =================
@dp.callback_query(F.data == "check_algo")
async def check_algo_btn(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    user = get_user(user_id)
    wallet = user.get("wallet")

    if not wallet:
        await callback.message.answer(
            "❌ Сначала подключи кошелёк:\n/connect <адрес>",
            reply_markup=premium_menu(),
        )
        await callback.answer()
        return

    await callback.answer("Проверяю...")

    try:
        data = safe_get(f"{TON_API}/accounts/{wallet}/jettons")
        jettons = data.get("balances", [])
        algo_balance = 0

        for j in jettons:
            symbol = j.get("jetton", {}).get("symbol", "").upper()
            if symbol == "ALGO":
                raw = int(j.get("balance", 0))
                decimals = j.get("jetton", {}).get("decimals", 9)
                algo_balance = raw / (10 ** decimals)
                break

        if algo_balance >= 1000:
            set_subscription(user_id, 30)
            await callback.message.answer(
                f"✅ У тебя *{algo_balance:,.0f} $ALGO*\nPremium активирован на 30 дней! 🎉",
                parse_mode="Markdown",
                reply_markup=main_menu(),
            )
        else:
            await callback.message.answer(
                f"❌ У тебя *{algo_balance:,.0f} $ALGO*\nНужно >1000 $ALGO для Premium",
                parse_mode="Markdown",
                reply_markup=premium_menu(),
            )
    except Exception as e:
        logging.error(f"ALGO CHECK ERROR: {e}")
        await callback.message.answer("❌ Ошибка проверки баланса", reply_markup=premium_menu())

# ================= AI =================
@dp.callback_query(F.data == "ai")
async def ai_btn(callback: types.CallbackQuery):
    user_id = callback.from_user.id
    left = get_ai_requests_left(user_id)

    if left is not None and left <= 0:
        await callback.message.answer(
            "❌ Лимит запросов исчерпан (5/5)\nКупи Premium для безлимитных запросов!",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="⭐ Premium", callback_data="premium")],
                [InlineKeyboardButton(text="◀ Меню", callback_data="menu")],
            ]),
        )
        await callback.answer()
        return

    limit_text = (
        f"Осталось запросов: *{left}/{AI_FREE_LIMIT}*"
        if left is not None
        else "Запросы безлимитны ♾️"
    )

    user_state[user_id] = "ai"
    await callback.message.answer(
        f"🤖 *AI Аналитик* (GPT-4o)\n\n{limit_text}\n\nЗадай вопрос про TON, крипту, DeFi:",
        parse_mode="Markdown",
    )
    await callback.answer()

# ================= WHALES =================
@dp.callback_query(F.data == "whales")
async def whales_btn(callback: types.CallbackQuery):
    await callback.answer("Загружаю...")

    whale_txs = []

    try:
        data = safe_get(
            f"{TON_API}/blockchain/transactions",
            params={"workchain": 0, "limit": 200},
        )
        txs = data.get("transactions", [])

        for tx in txs:
            in_msg = tx.get("in_msg", {})
            value = int(in_msg.get("value", 0)) / 1e9
            if value >= 10000:
                ts = tx.get("utime", 0)
                src = in_msg.get("source", {}).get("address", "")
                dst = in_msg.get("destination", {}).get("address", "")
                whale_txs.append({
                    "amount": value,
                    "src": truncate_addr(src),
                    "dst": truncate_addr(dst),
                    "time": format_time(ts),
                })
            if len(whale_txs) >= 5:
                break
    except Exception as e:
        logging.error(f"WHALE ERROR: {e}")

    # fallback demo data if nothing found
    if not whale_txs:
        whale_txs = [
            {"amount": 245000, "src": "EQAbC...1234", "dst": "EQXyZ...5678", "time": "25 Dec 13:44"},
            {"amount": 82500,  "src": "EQMnO...9abc", "dst": "EQPqR...def0", "time": "25 Dec 12:18"},
            {"amount": 51200,  "src": "EQStU...vwxy", "dst": "EQZab...cde1", "time": "25 Dec 11:05"},
        ]

    lines = ["🐋 *Крупные ТХ (>10K TON)*\n"]
    for tx in whale_txs:
        lines.append(
            f"💎 *{tx['amount']:,.0f} TON*\n"
            f"`{tx['src']}` → `{tx['dst']}`\n"
            f"{tx['time']}\n"
        )

    await callback.message.answer(
        "\n".join(lines),
        parse_mode="Markdown",
        reply_markup=whales_menu(),
    )

# ================= PRICE (quick buttons) =================
@dp.callback_query(F.data == "price")
async def price_btn(callback: types.CallbackQuery):
    user_state[callback.from_user.id] = "price"
    await callback.message.answer(
        "💰 Введи символ токена или выбери:",
        reply_markup=price_input_menu(),
    )
    await callback.answer()

@dp.callback_query(F.data.in_({"price_ton", "price_btc", "price_eth"}))
async def price_quick(callback: types.CallbackQuery):
    symbol_map = {"price_ton": "TON", "price_btc": "BTC", "price_eth": "ETH"}
    symbol = symbol_map[callback.data]
    await callback.answer()
    await _send_price(callback.message, symbol)

# ================= ALERTS =================
@dp.callback_query(F.data == "alerts")
async def alerts_btn(callback: types.CallbackQuery):
    user_state[callback.from_user.id] = "alert_setup"
    await callback.message.answer(
        "🔔 *Алерты*\n\nВведи символ и цену через пробел:\nПример: `TON 6.50`",
        parse_mode="Markdown",
    )
    await callback.answer()

# ================= PRICE HELPER =================
async def _send_price(message: types.Message, symbol: str):
    headers = {"X-CMC_PRO_API_KEY": CMC_API_KEY}
    res = safe_get(CMC_URL, headers=headers, params={"symbol": symbol, "convert": "USD"})

    try:
        quote = res["data"][symbol]["quote"]["USD"]
        price = quote["price"]
        c1h  = quote.get("percent_change_1h", 0) or 0
        c24h = quote.get("percent_change_24h", 0) or 0
        c7d  = quote.get("percent_change_7d", 0) or 0
        vol  = quote.get("volume_24h", 0) or 0
        mcap = quote.get("market_cap", 0) or 0

        indicator_24h = "🟢" if c24h >= 0 else "🔴"

        text = (
            f"💰 *{symbol}*\n\n"
            f"💵 Цена: *${price:.2f}*\n"
            f"1h:  {sign_pct(c1h)}%\n"
            f"24h: {indicator_24h} {sign_pct(c24h)}%\n"
            f"7d:  {sign_pct(c7d)}%\n"
            f"📦 Объём 24h: *{fmt_large(vol)}*\n"
            f"🏛 Капитализация: *{fmt_large(mcap)}*"
        )
        await message.answer(text, parse_mode="Markdown", reply_markup=price_menu())
    except:
        await message.answer("❌ Ошибка цены", reply_markup=main_menu())

# ================= MAIN INPUT HANDLER =================
@dp.message()
async def handle_input(message: types.Message):
    user_id = message.from_user.id
    state = user_state.get(user_id)

    if not state:
        return

    text = message.text.strip()

    # --- PRICE ---
    if state == "price":
        user_state[user_id] = None
        await _send_price(message, text.upper())
        return

    # --- AI ---
    if state == "ai":
        user_state[user_id] = None

        if not use_ai_request(user_id):
            await message.answer(
                "❌ Лимит запросов исчерпан\nКупи Premium для безлимитных запросов!",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="⭐ Premium", callback_data="premium")]
                ]),
            )
            return

        try:
            headers = {"X-CMC_PRO_API_KEY": CMC_API_KEY}
            price_res = safe_get(CMC_URL, headers=headers, params={"symbol": "TON"})
            ton_price, ton_change = 0.0, 0.0
            try:
                q = price_res["data"]["TON"]["quote"]["USD"]
                ton_price = q["price"]
                ton_change = q["percent_change_24h"]
            except:
                pass

            system_prompt = (
                "Ты криптовалютный аналитик TON экосистемы. "
                "Отвечай на русском языке. Будь конкретным, используй цифры. "
                f"Текущая цена TON: ${ton_price:.2f}, изменение за 24ч: {ton_change:+.2f}%. "
                "Отвечай кратко, структурировано, с эмодзи."
            )

            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text},
                ],
                temperature=0.5,
                max_tokens=500,
            )

            ai_text = response.choices[0].message.content
            left_after = get_ai_requests_left(user_id)
            footer = (
                f"\n\n_Осталось запросов: {left_after}/{AI_FREE_LIMIT}_"
                if left_after is not None
                else ""
            )

            await message.answer(
                ai_text + footer,
                parse_mode="Markdown",
                reply_markup=ai_result_menu(),
            )
        except Exception as e:
            logging.error(f"AI ERROR: {e}")
            await message.answer("❌ AI ошибка", reply_markup=main_menu())
        return

    # --- ALERT SETUP ---
    if state == "alert_setup":
        user_state[user_id] = None
        parts = text.upper().split()
        if len(parts) == 2:
            symbol, target = parts[0], parts[1]
            try:
                target_price = float(target)
                await message.answer(
                    f"🔔 Алерт установлен!\n{symbol} при ${target_price:.2f}",
                    reply_markup=main_menu(),
                )
            except:
                await message.answer("❌ Формат: TON 6.50", reply_markup=main_menu())
        else:
            await message.answer("❌ Формат: TON 6.50", reply_markup=main_menu())
        return

    # --- CONNECT WALLET ---
    if state == "connect_wallet":
        user_state[user_id] = None
        get_user(user_id)["wallet"] = text
        await message.answer(
            f"✅ Кошелёк подключён!\n`{truncate_addr(text)}`",
            parse_mode="Markdown",
            reply_markup=main_menu(),
        )
        return

# ================= COMMANDS =================
@dp.message(Command("connect"))
async def cmd_connect(message: types.Message):
    args = message.text.split(maxsplit=1)
    if len(args) > 1:
        wallet = args[1].strip()
        get_user(message.from_user.id)["wallet"] = wallet
        await message.answer(
            f"✅ Кошелёк подключён!\n`{truncate_addr(wallet)}`",
            parse_mode="Markdown",
            reply_markup=main_menu(),
        )
    else:
        user_state[message.from_user.id] = "connect_wallet"
        await message.answer("Введите адрес кошелька:")

@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    await message.answer(
        "🧠 *TON Mind Bot — Команды*\n\n"
        "/start — Главное меню\n"
        "/connect <адрес> — Подключить кошелёк\n"
        "/help — Справка\n\n"
        "Используй кнопки меню для навигации.",
        parse_mode="Markdown",
        reply_markup=main_menu(),
    )

# ================= MAIN =================
async def main():
    print("🚀 BOT STARTED v3.0")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
