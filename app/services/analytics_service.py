def analyze_wallet(address, txs, balance):
    ins = 0
    outs = 0
    swaps = 0
    suspicious = 0

    for tx in txs:
        if tx.get("type") == "swap":
            swaps += 1

        elif tx.get("to") == address:
            ins += 1
            if tx["amount"] < 0.05:
                suspicious += 1

        else:
            outs += 1

    # Поведение
    if ins > outs:
        behavior = "Accumulation"
    elif outs > ins:
        behavior = "Distribution"
    else:
        behavior = "Neutral"

    # Активность
    total = len(txs)
    if total > 7:
        activity = "High"
    elif total > 3:
        activity = "Medium"
    else:
        activity = "Low"

    # Баланс
    if balance > 1000:
        level = "Whale"
    elif balance > 100:
        level = "Strong"
    else:
        level = "Retail"

    return {
        "ins": ins,
        "outs": outs,
        "swaps": swaps,
        "suspicious": suspicious,
        "behavior": behavior,
        "activity": activity,
        "level": level
    }