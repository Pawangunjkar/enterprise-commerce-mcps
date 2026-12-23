"""MCP server for payment-gateway-plugins."""

from __future__ import annotations

from typing import Any

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('payment-gateway-plugins', client)


@mcp.tool(name='health', description='Check payment gateway plugins worker health status.', annotations=tool_annotations('read', True))
async def health() -> Any:
    """Check payment gateway plugins worker health status."""
    route = '/actuator/health'
    return await invoke_tool(client, tool_name='health', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
