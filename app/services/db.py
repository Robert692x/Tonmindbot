import time

users = {}
processed_txs = set()

def save_user_wallet(user_id, wallet):
    users.setdefault(user_id, {})["wallet"] = wallet

def get_user_wallet(user_id):
    return users.get(user_id, {}).get("wallet")

def set_subscription(user_id, days=30):
    expire = time.time() + days * 86400
    users.setdefault(user_id, {})["expire"] = expire

def has_active_sub(user_id):
    user = users.get(user_id, {})
    return user.get("expire", 0) > time.time()

def extend_subscription(user_id, days=30):
    now = time.time()
    current = users.get(user_id, {}).get("expire", 0)

    if current > now:
        users[user_id]["expire"] = current + days * 86400
    else:
        users[user_id]["expire"] = now + days * 86400

def is_tx_processed(tx_hash):
    return tx_hash in processed_txs

def mark_tx_processed(tx_hash):
    processed_txs.add(tx_hash)
