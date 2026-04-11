TON_WALLET = "YOUR_TON_WALLET"
SUB_PRICE = 1  # TON

def get_payment_link(user_id):
    amount = int(SUB_PRICE * 1e9)
    comment = f"sub_{user_id}"

    return f"https://app.tonkeeper.com/transfer/{TON_WALLET}?amount={amount}&text={comment}"