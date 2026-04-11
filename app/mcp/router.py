async def route(text, lang="en"):

    t = text.lower()

    if "баланс" in t or "balance" in t:
        return {"name": "get_balance", "args": {"address": "EQ123"}}

    if "анализ" in t or "analyze" in t:
        return {"name": "analyze_wallet", "args": {"address": "EQ123"}}

    return {"text": "🤖 Напиши: баланс или анализ"}