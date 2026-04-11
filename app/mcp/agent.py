from app.mcp.router import route
from app.mcp.executor import execute

async def run_agent(text, lang="en"):

    decision = await route(text, lang)

    return await execute(decision)