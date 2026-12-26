import asyncio
import sys

from mcp import Client, StdioServerParameters


SERVERS = {
    "analytics": "mcp_servers/analytics_server.py",
    "calendar": "mcp_servers/calendar_server.py",
    "knowledge": "mcp_servers/knowledge_server.py"
}


EXAMPLE_CALLS = {
    "analytics": {
        "tool": "calculate_total_revenue",
        "arguments": {}
    },
    "calendar": {
        "tool": "find_free_slots",
        "arguments": {
            "date": "2026-01-12",
            "duration_minutes": 30
        }
    },
    "knowledge": {
        "tool": "search_company_documents",
        "arguments": {
            "query": "How do I request reimbursement?",
            "top_k": 1
        }
    }
}


async def main():

    for server_name, server_path in SERVERS.items():

        print("\n" + "=" * 60)
        print(f"SERVER: {server_name.upper()}")
        print("=" * 60)

        server = StdioServerParameters(
            command=sys.executable,
            args=[server_path]
        )

        async with Client(server) as client:

            result = await client.list_tools()

            print("\nAvailable tools:")

            for tool in result.tools:

                print(f"- {tool.name}")
                print(f"  {tool.description}")

            example = EXAMPLE_CALLS[server_name]

            print(f"\nCalling: {example['tool']}")

            tool_result = await client.call_tool(
                example["tool"],
                example["arguments"]
            )

            if tool_result.is_error:

                print("Tool call failed:")
                print(tool_result.content)

            else:

                print("Tool call succeeded:")
                print(tool_result.content)


if __name__ == "__main__":
    asyncio.run(main())
