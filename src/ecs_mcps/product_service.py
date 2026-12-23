"""MCP server for product-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('product-service', client, 'SKU master catalog and product lifecycle management')


@mcp.tool(name='list_products', description='List catalog products with optional SKU, status, brand, category, and effective-date filters.', annotations=tool_annotations('read', True))
async def list_products(sku: Annotated[str | None, Field(description='Filter by exact SKU code.', examples=['SKU-PHONE-001'])] = None, status: Annotated[str | None, Field(description='Filter by lifecycle status (DRAFT, STAGED, ACTIVE, RETIRED).', examples=['ACTIVE'])] = None, brand: Annotated[str | None, Field(description='Filter by brand name.', examples=['SoundLab'])] = None, category: Annotated[str | None, Field(description='Filter by category path prefix.', examples=['electronics/audio'])] = None, asOf: Annotated[str | None, Field(description='ISO-8601 effective timestamp filter.', examples=['2026-06-01T00:00:00Z'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None, sort: Annotated[str | None, Field(description='Sort field (updatedAt or name).', examples=['updatedAt'])] = None) -> Any:
    """List catalog products with optional SKU, status, brand, category, and effective-date filters."""
    route = '/api/v1/products'
    return await invoke_tool(client, tool_name='list_products', kind='read', method='GET', route=route, params={'sku': sku, 'status': status, 'brand': brand, 'category': category, 'asOf': asOf, 'page': page, 'size': size, 'sort': sort})


@mcp.tool(name='get_product', description='Fetch a single catalog product DTO by UUID.', annotations=tool_annotations('read', True))
async def get_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Fetch a single catalog product DTO by UUID."""
    route = client.path('/api/v1/products/{id}', id=id)
    return await invoke_tool(client, tool_name='get_product', kind='read', method='GET', route=route)


@mcp.tool(name='create_product', description='Create or update a catalog product in DRAFT or STAGED state.', annotations=tool_annotations('write', False))
async def create_product(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], name: Annotated[str, Field(description='Human-readable product title.', examples=['Wireless Noise-Canceling Headphones'])], hsnCode: Annotated[str | None, Field(description='4, 6, or 8 digit HSN tax code.', examples=['85183000'])] = None, brand: Annotated[str | None, Field(description='Product brand.', examples=['SoundLab'])] = None, categoryPath: Annotated[str | None, Field(description='Category path in taxonomy.', examples=['electronics/audio'])] = None, listPriceInr: Annotated[str | None, Field(description='List price in INR decimal string.', examples=['4999.00'])] = None, gstSlab: Annotated[int | None, Field(description='GST tax slab percentage (0, 5, 12, 18, 28).', examples=[18])] = None, publish: Annotated[bool | None, Field(description='Stage product for scheduled activation if true.', examples=[False])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Create or update a catalog product in DRAFT or STAGED state."""
    validate_money(listPriceInr, 'listPriceInr')
    route = '/api/v1/products'
    return await invoke_tool(client, tool_name='create_product', kind='write', method='POST', route=route, json={'sku': sku, 'name': name, 'hsnCode': hsnCode, 'brand': brand, 'categoryPath': categoryPath, 'listPriceInr': listPriceInr, 'gstSlab': gstSlab, 'publish': publish}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='activate_product', description='Activate a DRAFT or STAGED product immediately (requires approval).', annotations=tool_annotations('danger', True))
async def activate_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Activate a DRAFT or STAGED product immediately (requires approval)."""
    route = client.path('/api/v1/products/{id}/activate', id=id)
    return await invoke_tool(client, tool_name='activate_product', kind='danger', method='PUT', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='retire_product', description='Retire a catalog product from active selling (requires approval).', annotations=tool_annotations('danger', True))
async def retire_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Retire a catalog product from active selling (requires approval)."""
    route = client.path('/api/v1/products/{id}/retire', id=id)
    return await invoke_tool(client, tool_name='retire_product', kind='danger', method='PUT', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='stage_product', description='Move a product into STAGED status awaiting activation.', annotations=tool_annotations('write', True))
async def stage_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Move a product into STAGED status awaiting activation."""
    route = client.path('/api/v1/products/{id}/stage', id=id)
    return await invoke_tool(client, tool_name='stage_product', kind='write', method='PUT', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='relist_product', description='Relist a retired product back into DRAFT state.', annotations=tool_annotations('write', True))
async def relist_product(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Relist a retired product back into DRAFT state."""
    route = client.path('/api/v1/products/{id}/relist', id=id)
    return await invoke_tool(client, tool_name='relist_product', kind='write', method='PUT', route=route, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
