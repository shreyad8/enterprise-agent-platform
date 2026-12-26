import asyncio
import json
import logging
import sys

from contextlib import AsyncExitStack, asynccontextmanager
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from jsonschema import validate
from jsonschema.exceptions import ValidationError

from mcp import Client, StdioServerParameters


logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[1]

SERVER_PATHS = {
    "analytics": "mcp_servers/analytics_server.py",
    "calendar": "mcp_servers/calendar_server.py",
    "knowledge": "mcp_servers/knowledge_server.py"
}

TOOL_TIMEOUT_SECONDS = 60
MAX_RESULT_CHARACTERS = 20000


# ======================================
# TOOL DEFINITION
# ======================================

@dataclass
class RegisteredTool:

    name: str
    original_name: str
    server_name: str
    description: str
    input_schema: dict
    client: Any

    def to_openai_tool(self) -> dict:
        """Convert MCP tool metadata into OpenAI tool format."""

        return {
            "type": "function",
            "name": self.name,
            "description": self.description,
            "parameters": self.input_schema,
            "strict": False
        }


# ======================================
# TOOL REGISTRY
# ======================================

class ToolRegistry:

    def __init__(self):

        self.tools: dict[str, RegisteredTool] = {}


    async def discover(self, server_name, client):
        """Discover tools exposed by an MCP server."""

        result = await client.list_tools()

        for tool in result.tools:

            qualified_name = (
                f"{server_name}__{tool.name}"
            )

            if qualified_name in self.tools:
                raise ValueError(
                    f"Duplicate tool: {qualified_name}"
                )

            schema = deepcopy(tool.input_schema)

            # Reject unexpected top-level arguments.
            schema.setdefault(
                "additionalProperties", False
            )

            self.tools[qualified_name] = RegisteredTool(
                name=qualified_name,
                original_name=tool.name,
                server_name=server_name,
                description=tool.description or "",
                input_schema=schema,
                client=client
            )


    def get_tool_definitions(self) -> list[dict]:
        """Return all discovered tools in LLM-compatible format."""

        return [
            tool.to_openai_tool()
            for tool in self.tools.values()
        ]


    async def execute(
        self,
        tool_name: str,
        arguments: dict
    ) -> dict:
        """Validate and execute a registered MCP tool."""

        tool = self.tools.get(tool_name)

        if tool is None:

            return {
                "ok": False,
                "error": f"Unknown tool: {tool_name}"
            }

        # Validate arguments before contacting the server.
        try:

            validate(
                instance=arguments,
                schema=tool.input_schema
            )

        except ValidationError as error:

            return {
                "ok": False,
                "error": (
                    f"Invalid arguments: {error.message}"
                )
            }

        # Execute the requested MCP tool.
        try:

            result = await asyncio.wait_for(
                tool.client.call_tool(
                    tool.original_name,
                    arguments
                ),
                timeout=TOOL_TIMEOUT_SECONDS
            )

            serialized_result = {
                "ok": not result.is_error,
                "structured_content": result.structured_content,
                "content": [
                    block.model_dump(
                        mode="json",
                        exclude_none=True
                    )
                    for block in result.content
                ]
            }

            # Prevent unexpectedly large tool outputs.
            if len(json.dumps(serialized_result)) > MAX_RESULT_CHARACTERS:

                return {
                    "ok": False,
                    "error": (
                        "Tool result exceeds the size limit. "
                        "Use a more specific request."
                    )
                }

            return serialized_result

        except TimeoutError:

            return {
                "ok": False,
                "error": (
                    f"Tool execution timed out: {tool_name}"
                )
            }

        except Exception:

            logger.exception(
                "MCP tool execution failed: %s",
                tool_name
            )

            return {
                "ok": False,
                "error": (
                    "Tool execution failed unexpectedly."
                )
            }


# ======================================
# MCP CONNECTION MANAGEMENT
# ======================================

@asynccontextmanager
async def connect_tool_registry():
    """Connect to available MCP servers and discover tools."""

    registry = ToolRegistry()

    async with AsyncExitStack() as stack:

        for server_name, relative_path in SERVER_PATHS.items():

            server = StdioServerParameters(
                command=sys.executable,
                args=[
                    str(PROJECT_ROOT / relative_path)
                ]
            )

            client = await stack.enter_async_context(
                Client(server)
            )

            await registry.discover(
                server_name,
                client
            )

        yield registry
