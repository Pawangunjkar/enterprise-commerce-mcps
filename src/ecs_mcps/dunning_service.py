"""MCP server for dunning-service."""

from __future__ import annotations

from typing import Any

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('dunning-service', client, 'Retry schedule for failed subscription payments')


@mcp.tool(name='dunning_schedule', description='Show when a failed subscription payment is retried.', annotations=tool_annotations('read', True))
async def dunning_schedule() -> Any:
    """Show when a failed subscription payment is retried."""
    route = '/api/v1/dunning/schedule'
    return await invoke_tool(client, tool_name='dunning_schedule', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
