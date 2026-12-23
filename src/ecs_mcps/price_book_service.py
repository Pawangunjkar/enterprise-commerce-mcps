"""MCP server for price-book-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('price-book-service', client, 'SKU base price book lookup and updates')


@mcp.tool(name='get_price_book', description='Look up active MRP and effective price book entry for a SKU.', annotations=tool_annotations('read', True))
async def get_price_book(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])], channel: Annotated[str | None, Field(description='Sales channel (D2C, B2B).', examples=['D2C'])] = None) -> Any:
    """Look up active MRP and effective price book entry for a SKU."""
    route = client.path('/api/v1/price-books/{sku}', sku=sku)
    return await invoke_tool(client, tool_name='get_price_book', kind='read', method='GET', route=route, params={'channel': channel})


@mcp.tool(name='upsert_price_book', description='Create or update a SKU price book entry for a sales channel.', annotations=tool_annotations('write', True))
async def upsert_price_book(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])], mrp: Annotated[str, Field(description='Maximum retail price in INR decimal string.', examples=['19999.00'])], price: Annotated[str, Field(description='Selling price in INR decimal string.', examples=['17999.00'])], channel: Annotated[str | None, Field(description='Sales channel (D2C, B2B).', examples=['D2C'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Create or update a SKU price book entry for a sales channel."""
    validate_money(mrp, 'mrp')
    validate_money(price, 'price')
    route = client.path('/api/v1/price-books/{sku}', sku=sku)
    return await invoke_tool(client, tool_name='upsert_price_book', kind='write', method='PUT', route=route, json={'mrp': mrp, 'price': price, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
