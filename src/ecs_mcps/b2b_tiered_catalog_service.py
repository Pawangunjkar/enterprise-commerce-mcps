"""MCP server for b2b-tiered-catalog-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('b2b-tiered-catalog-service', client, 'B2B volume tier pricing and MOQ quotes')


@mcp.tool(name='b2b_quote', description='Compute volume-tiered unit price and MOQ eligibility for a B2B SKU.', annotations=tool_annotations('read', True))
async def b2b_quote(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int, Field(description='Requested order quantity.', examples=[25])], accountId: Annotated[str | None, Field(description='Optional B2B account UUID.', examples=['00000000-0000-0000-0000-000000000010'])] = None, moq: Annotated[int | None, Field(description='Lab-only override MOQ.')] = None, tiers: Annotated[list[dict[str, Any]] | None, Field(description='Lab-only tier overrides.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Compute volume-tiered unit price and MOQ eligibility for a B2B SKU."""
    route = '/api/v1/catalog/b2b/quote'
    return await invoke_tool(client, tool_name='b2b_quote', kind='read', method='POST', route=route, json={'sku': sku, 'qty': qty, 'accountId': accountId, 'moq': moq, 'tiers': tiers}, idempotency_key=idempotency_key)


@mcp.tool(name='get_b2b_tiers', description='List configured B2B quantity discount tiers for a SKU.', annotations=tool_annotations('read', True))
async def get_b2b_tiers(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])]) -> Any:
    """List configured B2B quantity discount tiers for a SKU."""
    route = '/api/v1/catalog/b2b/tiers'
    return await invoke_tool(client, tool_name='get_b2b_tiers', kind='read', method='GET', route=route, params={'sku': sku})


@mcp.tool(name='upsert_b2b_tiers', description='Create or update B2B volume pricing tiers for a SKU.', annotations=tool_annotations('write', False))
async def upsert_b2b_tiers(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], moq: Annotated[int, Field(description='Minimum order quantity (at least 1).', examples=[10])], tiers: Annotated[list[dict[str, Any]], Field(description='Tiers as {minQty, unitPrice}; prices as decimal strings.', examples=[[{'minQty': 10, 'unitPrice': '899.00'}]])], accountTier: Annotated[str | None, Field(description='Account tier the prices apply to; default STANDARD.', examples=['GOLD'])] = None, validFrom: Annotated[str | None, Field(description='ISO-8601 start of validity.', examples=['2026-01-01T00:00:00Z'])] = None, validTo: Annotated[str | None, Field(description='ISO-8601 end of validity.', examples=['2026-12-31T23:59:59Z'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Create or update B2B volume pricing tiers for a SKU."""
    route = '/api/v1/catalog/b2b/tiers'
    return await invoke_tool(client, tool_name='upsert_b2b_tiers', kind='write', method='POST', route=route, json={'sku': sku, 'moq': moq, 'tiers': tiers, 'accountTier': accountTier, 'validFrom': validFrom, 'validTo': validTo}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
