from app.services.ton import get_balance
from app.services.ai import analyze_wallet
from app.services.aml import aml_check

async def handle_tool(name, args):

    if name == "get_balance":
        return await get_balance(args["address"])

    if name == "analyze_wallet":
        ai = await analyze_wallet(args["address"])
        risk = await aml_check(args["address"])
        return f"{ai}\n{risk}"