import json
import os

FILE = "memory.json"

def load():
    if not os.path.exists(FILE):
        return {}
    with open(FILE, "r") as f:
        return json.load(f)

def save(data):
    with open(FILE, "w") as f:
        json.dump(data, f)

def save_memory(user_id, text):
    data = load()
    data.setdefault(str(user_id), []).append(text)
    save(data)

def get_memory(user_id):
    return load().get(str(user_id), [])