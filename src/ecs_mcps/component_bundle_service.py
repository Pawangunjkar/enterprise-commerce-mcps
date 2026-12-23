"""MCP server for component-bundle-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('component-bundle-service', client, 'Bill-of-materials bundle definitions and pricing')


@mcp.tool(name='price_bundle', description='Calculate combined component pricing and bundle discount without side effects.', annotations=tool_annotations('read', True))
async def price_bundle(bundleSku: Annotated[str | None, Field(description='Stored bundle SKU to price from catalog.', examples=['BND-WFH-01'])] = None, components: Annotated[list[dict[str, Any]] | None, Field(description='Lab-only component price list.')] = None, bundleDiscountPct: Annotated[str | None, Field(description='Lab-only bundle discount percentage.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Calculate combined component pricing and bundle discount without side effects."""
    validate_money(bundleDiscountPct, 'bundleDiscountPct')
    route = '/api/v1/catalog/bundles/price'
    return await invoke_tool(client, tool_name='price_bundle', kind='read', method='POST', route=route, json={'bundleSku': bundleSku, 'components': components, 'bundleDiscountPct': bundleDiscountPct}, idempotency_key=idempotency_key)


@mcp.tool(name='upsert_bundle', description='Create or replace a BOM bundle definition and discount percentage.', annotations=tool_annotations('write', False))
async def upsert_bundle(bundleSku: Annotated[str, Field(description='Bundle SKU identifier.', examples=['BND-WFH-01'])], components: Annotated[list[dict[str, Any]], Field(description='Component items with sku and qty.', examples=[[{'sku': 'SKU-MON-1', 'qty': 1}]])], bundleDiscountPct: Annotated[str | None, Field(description='Bundle discount percentage (0..90).', examples=['10.00'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Create or replace a BOM bundle definition and discount percentage."""
    validate_money(bundleDiscountPct, 'bundleDiscountPct')
    route = '/api/v1/catalog/bundles'
    return await invoke_tool(client, tool_name='upsert_bundle', kind='write', method='POST', route=route, json={'bundleSku': bundleSku, 'components': components, 'bundleDiscountPct': bundleDiscountPct}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_bundle', description='Fetch a stored bundle definition and component breakdown.', annotations=tool_annotations('read', True))
async def get_bundle(bundleSku: Annotated[str, Field(description='Bundle SKU identifier.', examples=['BND-WFH-01'])]) -> Any:
    """Fetch a stored bundle definition and component breakdown."""
    route = client.path('/api/v1/catalog/bundles/{bundleSku}', bundleSku=bundleSku)
    return await invoke_tool(client, tool_name='get_bundle', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
