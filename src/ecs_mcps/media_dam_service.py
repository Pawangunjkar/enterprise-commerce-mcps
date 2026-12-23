"""MCP server for media-dam-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('media-dam-service', client)


@mcp.tool(name='health', description='Check media DAM service health status.', annotations=tool_annotations('read', True))
async def health() -> Any:
    """Check media DAM service health status."""
    route = '/actuator/health'
    return await invoke_tool(client, tool_name='health', kind='read', method='GET', route=route)


@mcp.tool(name='get_media_asset', description='Fetch uploaded media asset dimensions, MIME type, and pre-signed URLs.', annotations=tool_annotations('read', True))
async def get_media_asset(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Fetch uploaded media asset dimensions, MIME type, and pre-signed URLs."""
    route = client.path('/api/v1/catalog/media/{id}', id=id)
    return await invoke_tool(client, tool_name='get_media_asset', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
