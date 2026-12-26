import asyncio

from agent.tool_registry import connect_tool_registry


async def main():

    async with connect_tool_registry() as registry:

        print(
            f"Discovered {len(registry.tools)} tools:"
        )

        for name in registry.tools:

            print(f"- {name}")

        result = await registry.execute(
            "analytics__calculate_total_revenue",
            {}
        )

        print("\nTool execution result:")
        print(result)


if __name__ == "__main__":
    asyncio.run(main())