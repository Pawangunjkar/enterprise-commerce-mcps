"""MCP server for search-solr-indexer."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('search-solr-indexer', client, 'Product search with filters, and name autocomplete')


@mcp.tool(name='search_products', description='Search indexed products with optional brand, attribute, and price filters.', annotations=tool_annotations('read', True))
async def search_products(q: Annotated[str | None, Field(description='Search keywords or Solr query text.', examples=['wireless earbuds'])] = None, brand: Annotated[str | None, Field(description='Filter by brand name.', examples=['SoundLab'])] = None, ram: Annotated[int | None, Field(description='Filter by RAM size in GB.', examples=[8])] = None, color: Annotated[str | None, Field(description='Filter by product color.', examples=['Black'])] = None, minPrice: Annotated[str | None, Field(description='Minimum price in INR decimal string.', examples=['1000.00'])] = None, maxPrice: Annotated[str | None, Field(description='Maximum price in INR decimal string.', examples=['50000.00'])] = None, start: Annotated[int | None, Field(description='Zero-based result offset.', examples=[0])] = None, rows: Annotated[int | None, Field(description='Maximum search hits to return (1..100).', examples=[20])] = None) -> Any:
    """Search indexed products with optional brand, attribute, and price filters."""
    validate_money(minPrice, 'minPrice')
    validate_money(maxPrice, 'maxPrice')
    route = '/api/v1/search/products'
    return await invoke_tool(client, tool_name='search_products', kind='read', method='GET', route=route, params={'q': q, 'brand': brand, 'ram': ram, 'color': color, 'minPrice': minPrice, 'maxPrice': maxPrice, 'start': start, 'rows': rows})


@mcp.tool(name='autocomplete', description='Suggest product names that start with the given text.', annotations=tool_annotations('read', True))
async def autocomplete(q: Annotated[str, Field(description='Search prefix (at least 2 characters).', examples=['mob'])]) -> Any:
    """Suggest product names that start with the given text."""
    route = '/api/v1/search/autocomplete'
    return await invoke_tool(client, tool_name='autocomplete', kind='read', method='GET', route=route, params={'q': q})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
