tracked_wallets = {}
last_tx = {}


def add_wallet(user_id, address):
    tracked_wallets[user_id] = address


def get_wallets():
    return tracked_wallets


def set_last(address, tx):
    last_tx[address] = tx


def get_last(address):
    return last_tx.get(address)