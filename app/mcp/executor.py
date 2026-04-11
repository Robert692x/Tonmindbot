from app.mcp.tools import handle_tool

async def execute(decision):

    if "text" in decision:
        return decision["text"]

    return await handle_tool(decision["name"], decision["args"])