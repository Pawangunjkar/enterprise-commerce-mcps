"""MCP server for variant-matrix-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('variant-matrix-service', client, 'SKU attribute variant explosion and materialization')


@mcp.tool(name='explode_variants', description='Work out all variant SKUs of a base SKU and store them as a draft matrix (no products are created).', annotations=tool_annotations('write', True))
async def explode_variants(baseSku: Annotated[str, Field(description='Parent base SKU prefix.', examples=['SKU-TEE'])], axes: Annotated[list[dict[str, Any]], Field(description='Attribute axes list of {name, values}.', examples=[[{'name': 'color', 'values': ['Black', 'Blue']}]])], basePrice: Annotated[str | None, Field(description='Optional base price in INR decimal string.', examples=['999.00'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Work out all variant SKUs of a base SKU and store them as a draft matrix (no products are created)."""
    validate_money(basePrice, 'basePrice')
    route = '/api/v1/catalog/variants/explode'
    return await invoke_tool(client, tool_name='explode_variants', kind='write', method='POST', route=route, json={'baseSku': baseSku, 'axes': axes, 'basePrice': basePrice}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='materialize_variants', description='Persist and publish generated variant SKUs under a base SKU.', annotations=tool_annotations('write', False))
async def materialize_variants(baseSku: Annotated[str, Field(description='Parent base SKU prefix.', examples=['SKU-TEE'])], baseName: Annotated[str | None, Field(description='Base product title.', examples=['Classic Cotton Tee'])] = None, hsnCode: Annotated[str | None, Field(description='HSN tax code.', examples=['6109'])] = None, brand: Annotated[str | None, Field(description='Brand name.', examples=['Nova'])] = None, categoryPath: Annotated[str | None, Field(description='Category taxonomy path.', examples=['apparel/tshirts'])] = None, gstSlab: Annotated[int | None, Field(description='GST percentage slab (e.g. 5, 12, 18).', examples=[12])] = None, matrix: Annotated[dict[str, Any] | None, Field(description='Variant matrix Request object with axes and basePrice.', examples=[{'axes': [{'name': 'color', 'values': ['Black']}]}])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Persist and publish generated variant SKUs under a base SKU."""
    route = client.path('/api/v1/catalog/variants/{baseSku}/materialize', baseSku=baseSku)
    return await invoke_tool(client, tool_name='materialize_variants', kind='write', method='POST', route=route, json={'baseName': baseName, 'hsnCode': hsnCode, 'brand': brand, 'categoryPath': categoryPath, 'gstSlab': gstSlab, 'matrix': matrix}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
