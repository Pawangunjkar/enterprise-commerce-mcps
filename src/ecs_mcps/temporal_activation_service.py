"""MCP server for temporal-activation-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('temporal-activation-service', client, 'Time-travel catalog and offer preview')


@mcp.tool(name='time_travel', description='Preview active products, offers, and Solr filter state at a target timestamp.', annotations=tool_annotations('read', True))
async def time_travel(asOf: Annotated[str, Field(description='ISO-8601 point-in-time timestamp.', examples=['2026-06-15T12:00:00Z'])]) -> Any:
    """Preview active products, offers, and Solr filter state at a target timestamp."""
    route = '/api/v1/catalog/time-travel'
    return await invoke_tool(client, tool_name='time_travel', kind='read', method='GET', route=route, params={'asOf': asOf})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
