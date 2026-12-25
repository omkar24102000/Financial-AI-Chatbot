
import asyncio
import json
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT_ROOT = Path(__file__).resolve().parents[2]

SERVERS = [
    "src.mcp_server.portfolio_server",
    "src.mcp_server.gmail_server",
]

# tool name -> server module, filled by get_ollama_tool_definitions()
TOOL_SERVER = {}


def server_params(module):
    return StdioServerParameters(
        command=sys.executable,
        args=["-m", module],
        cwd=str(PROJECT_ROOT),
    )


async def get_mcp_tools(module):
    async with stdio_client(server_params(module)) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return (await session.list_tools()).tools


async def call_mcp_tool(module, tool_name, arguments):
    async with stdio_client(server_params(module)) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            return await session.call_tool(tool_name, arguments)


def get_ollama_tool_definitions():
    definitions = []

    for module in SERVERS:
        for tool in asyncio.run(get_mcp_tools(module)):
            TOOL_SERVER[tool.name] = module

            # Hide account_id so the LLM cannot choose it
            schema = dict(tool.input_schema)
            schema["properties"] = {
                key: value
                for key, value in schema.get("properties", {}).items()
                if key != "account_id"
            }
            schema["required"] = [
                name for name in schema.get("required", [])
                if name != "account_id"
            ]

            definitions.append({
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": schema,
                },
            })

    return definitions


def execute_mcp_tool(tool_name, arguments, account_id):
    module = TOOL_SERVER[tool_name]
    args = dict(arguments)

    if module.endswith("portfolio_server"):
        args["account_id"] = account_id  # overrides anything the LLM sent

    result = asyncio.run(call_mcp_tool(module, tool_name, args))
    text = "\n".join(getattr(item, "text", str(item)) for item in result.content)

    if result.is_error:
        return f"Tool error: {text}"
    if result.structured_content is not None:
        return json.dumps(result.structured_content)
    return text


if __name__ == "__main__":
    for definition in get_ollama_tool_definitions():
        print("MCP Tool:", definition["function"]["name"])