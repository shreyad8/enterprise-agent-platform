import asyncio
import sys

from mcp import Client, StdioServerParameters


async def main():
    server = StdioServerParameters(
        command=sys.executable,
        args=["mcp_servers/analytics_server.py"],
    )

    async with Client(server) as client:

        tools = await client.list_tools()

        print("Available tools:")

        for tool in tools.tools:
            print(tool.name)
            print(tool.description)

        result = await client.call_tool(
            "calculate_total_revenue",
            {}
        )

        print("\nTool result:")
        print(result)


if __name__ == "__main__":
    asyncio.run(main())