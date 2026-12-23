"""MCP server for dynamic-price-engine."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('dynamic-price-engine', client, 'Server-side real-time price and offer calculation')


@mcp.tool(name='calculate_price', description='Calculate effective unit and line price server-side from price book, offers, and loyalty.', annotations=tool_annotations('read', True))
async def calculate_price(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int | None, Field(description='Line quantity (1..99).', examples=[1])] = None, offerCodes: Annotated[list[str] | None, Field(description='Optional promotional coupon codes.', examples=[['SAVE10']])] = None, redeemLoyalty: Annotated[bool | None, Field(description='Whether to apply eligible loyalty discount.', examples=[False])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Calculate effective unit and line price server-side from price book, offers, and loyalty."""
    route = '/api/v1/prices/calculate'
    return await invoke_tool(client, tool_name='calculate_price', kind='read', method='POST', route=route, json={'sku': sku, 'qty': qty, 'offerCodes': offerCodes, 'redeemLoyalty': redeemLoyalty}, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
