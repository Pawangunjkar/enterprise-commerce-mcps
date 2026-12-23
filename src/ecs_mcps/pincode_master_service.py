"""MCP server for pincode-master-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('pincode-master-service', client, 'Indian pincode master, ODA detection, and EDD calculation')


@mcp.tool(name='get_pincode', description='Look up city, district, state code, and COD/ODA metadata for an Indian pincode.', annotations=tool_annotations('read', True))
async def get_pincode(pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])]) -> Any:
    """Look up city, district, state code, and COD/ODA metadata for an Indian pincode."""
    route = client.path('/api/v1/pincodes/{pincode}', pincode=pincode)
    return await invoke_tool(client, tool_name='get_pincode', kind='read', method='GET', route=route)


@mcp.tool(name='serviceability', description='Check delivery serviceability, ODA flag, and estimated delivery days between origin and destination.', annotations=tool_annotations('read', True))
async def serviceability(pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], origin: Annotated[str | None, Field(description='Origin warehouse 6-digit pincode.', examples=['110001'])] = None) -> Any:
    """Check delivery serviceability, ODA flag, and estimated delivery days between origin and destination."""
    route = client.path('/api/v1/pincodes/{pincode}/serviceability', pincode=pincode)
    return await invoke_tool(client, tool_name='serviceability', kind='read', method='GET', route=route, params={'origin': origin})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
