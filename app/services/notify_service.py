import json
import os

FILE = "notifications.json"

def load_settings():
    if not os.path.exists(FILE):
        return {}
    with open(FILE, "r") as f:
        return json.load(f)

def save_settings(data):
    with open(FILE, "w") as f:
        json.dump(data, f)

def set_notification(user_id, status):
    data = load_settings()
    data[str(user_id)] = status
    save_settings(data)