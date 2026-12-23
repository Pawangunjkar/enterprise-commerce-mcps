"""MCP server for api-gateway."""

from __future__ import annotations

from typing import Any

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('api-gateway', client)


@mcp.tool(name='health', description='Check API Gateway liveness and readiness status.', annotations=tool_annotations('read', True))
async def health() -> Any:
    """Check API Gateway liveness and readiness status."""
    route = '/actuator/health'
    return await invoke_tool(client, tool_name='health', kind='read', method='GET', route=route)


@mcp.tool(name='info', description='Fetch API Gateway build and runtime metadata.', annotations=tool_annotations('read', True))
async def info() -> Any:
    """Fetch API Gateway build and runtime metadata."""
    route = '/actuator/info'
    return await invoke_tool(client, tool_name='info', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
