async def aml_check(address):

    if address.endswith("999"):
        return "⚠️ HIGH RISK"

    return "✅ LOW RISK"