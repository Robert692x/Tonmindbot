import random


def get_top_wallets():
    wallets = []

    for i in range(10):
        wallets.append({
            "address": f"EQC{random.randint(10000,99999)}FAKE{i}",
            "balance": random.randint(100, 5000),
            "pnl": random.randint(-20, 150),
            "activity": random.choice(["High", "Medium", "Low"])
        })

    return wallets