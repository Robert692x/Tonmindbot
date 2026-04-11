import requests
import time

TON_API = "https://tonapi.io/v2"

# список кошельков для копирования
copy_wallets = {}

# последние tx чтобы не дублировать
last_tx_cache = {}


# ================== ADD ==================
def add_copy_wallet(user_id, address):
    if user_id not in copy_wallets:
        copy_wallets[user_id] = []

    if address not in copy_wallets[user_id]:
        copy_wallets[user_id].append(address)

    return True


# ================== REMOVE ==================
def remove_copy_wallet(user_id, address):
    if user_id in copy_wallets:
        if address in copy_wallets[user_id]:
            copy_wallets[user_id].remove(address)
            return True
    return False


# ================== LIST ==================
def get_copy_wallets(user_id):
    return copy_wallets.get(user_id, [])


# ================== GET EVENTS ==================
def get_wallet_events(address):
    try:
        url = f"{TON_API}/accounts/{address}/events"
        res = requests.get(url).json()
        return res.get("events", [])
    except:
        return []


# ================== PARSE TX ==================
def parse_event(event, address):
    for act in event.get("actions", []):
        t = act.get("type")

        # TON transfer
        if t == "TonTransfer":
            info = act["TonTransfer"]

            amount = int(info["amount"]) / 1e9
            to = info["recipient"]["address"]
            sender = info["sender"]["address"]

            if to != address:
                return {
                    "type": "TRANSFER",
                    "amount": amount,
                    "from": address,
                    "to": to
                }

        # swap (упрощённо)
        if "swap" in str(act).lower():
            return {
                "type": "SWAP"
            }

    return None


# ================== CHECK NEW TX ==================
def check_copy_signals(user_id):
    signals = []

    wallets = get_copy_wallets(user_id)

    for addr in wallets:
        events = get_wallet_events(addr)

        if not events:
            continue

        last_event = events[0]
        event_id = str(last_event)

        if addr not in last_tx_cache:
            last_tx_cache[addr] = event_id
            continue

        if last_tx_cache[addr] != event_id:
            last_tx_cache[addr] = event_id

            parsed = parse_event(last_event, addr)

            if parsed:
                signals.append({
                    "wallet": addr,
                    "data": parsed
                })

    return signals