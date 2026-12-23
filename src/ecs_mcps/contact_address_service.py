"""MCP server for contact-address-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('contact-address-service', client, 'Pincode address autofill lookup')


@mcp.tool(name='autofill_address', description='Resolve city, district, and state code for checkout address autofill.', annotations=tool_annotations('read', True))
async def autofill_address(pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])]) -> Any:
    """Resolve city, district, and state code for checkout address autofill."""
    route = '/api/v1/addresses/autofill'
    return await invoke_tool(client, tool_name='autofill_address', kind='read', method='GET', route=route, params={'pincode': pincode})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
