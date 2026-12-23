"""MCP server for ecommerce-storefront-portal."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('ecommerce-storefront-portal', client, 'Buyer storefront journeys via the API gateway')


@mcp.tool(name='search_store', description='Search public storefront catalog products via the API gateway.', annotations=tool_annotations('read', True))
async def search_store(q: Annotated[str | None, Field(description='Storefront search query text.', examples=['phone'])] = None, brand: Annotated[str | None, Field(description='Optional brand filter.')] = None, start: Annotated[int | None, Field(description='Pagination offset.', examples=[0])] = None, rows: Annotated[int | None, Field(description='Page size (1..100).', examples=[20])] = None) -> Any:
    """Search public storefront catalog products via the API gateway."""
    route = '/api/v1/search/products'
    return await invoke_tool(client, tool_name='search_store', kind='read', method='GET', route=route, params={'q': q, 'brand': brand, 'start': start, 'rows': rows})


@mcp.tool(name='check_edd', description='Check delivery serviceability and EDD for a buyer pincode.', annotations=tool_annotations('read', True))
async def check_edd(pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], origin: Annotated[str | None, Field(description='Optional origin warehouse pincode.', examples=['110001'])] = None) -> Any:
    """Check delivery serviceability and EDD for a buyer pincode."""
    route = client.path('/api/v1/pincodes/{pincode}/serviceability', pincode=pincode)
    return await invoke_tool(client, tool_name='check_edd', kind='read', method='GET', route=route, params={'origin': origin})


@mcp.tool(name='create_upi_qr', description='Generate a dynamic UPI BharatQR payment prompt for a storefront order.', annotations=tool_annotations('write', False))
async def create_upi_qr(orderId: Annotated[str, Field(description='Order UUID to generate BharatQR for.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Generate a dynamic UPI BharatQR payment prompt for a storefront order."""
    route = '/api/v1/payments/upi/bharat-qr'
    return await invoke_tool(client, tool_name='create_upi_qr', kind='write', method='POST', route=route, json={'orderId': orderId}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
