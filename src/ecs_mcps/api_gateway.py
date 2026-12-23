"""MCP server for api-gateway."""

from __future__ import annotations

from typing import Any

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('api-gateway', client, 'Platform API Gateway health and info endpoints')


@mcp.tool(name='health', description='Check whether the API gateway, Redis and Keycloak are up.', annotations=tool_annotations('read', True))
async def health() -> Any:
    """Check whether the API gateway, Redis and Keycloak are up."""
    route = '/healthz'
    return await invoke_tool(client, tool_name='health', kind='read', method='GET', route=route)


@mcp.tool(name='info', description='Deprecated alias of health; build metadata is no longer public.', annotations=tool_annotations('read', True))
async def info() -> Any:
    """Deprecated alias of health; build metadata is no longer public."""
    route = '/healthz'
    return await invoke_tool(client, tool_name='info', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
