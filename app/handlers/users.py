users_lang = {}

def set_lang(user_id, lang):
    users_lang[user_id] = lang

def get_lang(user_id):
    return users_lang.get(user_id, "en")