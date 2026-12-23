"""MCP server for catalog-consumer-service."""

from __future__ import annotations

from typing import Any

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('catalog-consumer-service', client, 'OMS local catalog SKU replica health checks')


@mcp.tool(name='health', description='Check the API gateway; catalog consumer replica has no public endpoint of its own to probe.', annotations=tool_annotations('read', True))
async def health() -> Any:
    """Check the API gateway; catalog consumer replica has no public endpoint of its own to probe."""
    route = '/healthz'
    return await invoke_tool(client, tool_name='health', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
