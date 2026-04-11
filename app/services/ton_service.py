import requests

TON_API = "https://tonapi.io/v2"


def get_wallet(address):
    return requests.get(f"{TON_API}/accounts/{address}").json()


def get_transactions(address, limit=10):
    data = requests.get(f"{TON_API}/accounts/{address}/events").json()
    return data.get("events", [])[:limit]


def get_tokens(address):
    data = requests.get(f"{TON_API}/accounts/{address}/jettons").json()
    return data.get("balances", [])