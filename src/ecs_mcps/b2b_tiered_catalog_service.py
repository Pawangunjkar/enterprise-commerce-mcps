"""MCP server for b2b-tiered-catalog-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('b2b-tiered-catalog-service', client)


@mcp.tool(name='b2b_quote', description='Compute volume-tiered unit price and MOQ eligibility for a B2B SKU.', annotations=tool_annotations('read', True))
async def b2b_quote(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int | None, Field(description='Requested order quantity.', examples=[25])] = None, accountId: Annotated[str | None, Field(description='Optional B2B account UUID.', examples=['00000000-0000-0000-0000-000000000010'])] = None, moq: Annotated[int | None, Field(description='Lab-only override MOQ.')] = None, tiers: Annotated[list[dict[str, Any]] | None, Field(description='Lab-only tier overrides.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Compute volume-tiered unit price and MOQ eligibility for a B2B SKU."""
    route = '/api/v1/catalog/b2b/quote'
    return await invoke_tool(client, tool_name='b2b_quote', kind='read', method='POST', route=route, json={'sku': sku, 'qty': qty, 'accountId': accountId, 'moq': moq, 'tiers': tiers}, idempotency_key=idempotency_key)


@mcp.tool(name='get_b2b_tiers', description='List configured B2B quantity discount tiers for a SKU.', annotations=tool_annotations('read', True))
async def get_b2b_tiers(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])]) -> Any:
    """List configured B2B quantity discount tiers for a SKU."""
    route = '/api/v1/catalog/b2b/tiers'
    return await invoke_tool(client, tool_name='get_b2b_tiers', kind='read', method='GET', route=route, params={'sku': sku})


@mcp.tool(name='upsert_b2b_tiers', description='Create or update B2B volume pricing tiers for a SKU.', annotations=tool_annotations('write', False))
async def upsert_b2b_tiers(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], tiers: Annotated[list[dict[str, Any]], Field(description='Tier definitions with minQty and price.', examples=[[{'minQty': 10, 'unitPriceInr': '899.00'}]])], moq: Annotated[int | None, Field(description='Minimum order quantity.', examples=[10])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Create or update B2B volume pricing tiers for a SKU."""
    route = '/api/v1/catalog/b2b/tiers'
    return await invoke_tool(client, tool_name='upsert_b2b_tiers', kind='write', method='POST', route=route, json={'sku': sku, 'tiers': tiers, 'moq': moq}, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
