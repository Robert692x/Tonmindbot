import requests
from aiogram import types

async def tx_handler(message: types.Message, TON_HEADERS):
    address = message.text.replace("/tx", "").strip()

    if not address:
        await message.answer("❗ Пример: /tx EQ...")
        return

    try:
        url = f"https://tonapi.io/v2/accounts/{address}/events"
        res = requests.get(url, headers=TON_HEADERS).json()

        events = res.get("events", [])[:5]

        if not events:
            await message.answer("Нет транзакций")
            return

        text = "📊 <b>TX</b>\n\n"

        for tx in events:
            for act in tx.get("actions", []):
                if act.get("type") == "TonTransfer":
                    amount = int(act["TonTransfer"]["amount"]) / 1e9
                    sender = act["TonTransfer"]["sender"]["address"]
                    receiver = act["TonTransfer"]["recipient"]["address"]

                    direction = "⬇️ IN" if receiver == address else "⬆️ OUT"

                    text += f"{direction} {amount} TON\n"

        await message.answer(text, parse_mode="HTML")

    except Exception as e:
        print(e)
        await message.answer("❌ Ошибка TX")