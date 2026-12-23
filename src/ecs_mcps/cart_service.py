"""MCP server for cart-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('cart-service', client)


@mcp.tool(name='get_cart', description='Fetch cart items with server-computed effective pricing.', annotations=tool_annotations('read', True))
async def get_cart(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])]) -> Any:
    """Fetch cart items with server-computed effective pricing."""
    route = client.path('/api/v1/carts/{cartId}', cartId=cartId)
    return await invoke_tool(client, tool_name='get_cart', kind='read', method='GET', route=route)


@mcp.tool(name='add_cart_item', description='Add a SKU line to a shopping cart (pricing is resolved server-side).', annotations=tool_annotations('write', False))
async def add_cart_item(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])], sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int | None, Field(description='Item quantity to add (1..99).', examples=[1])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Add a SKU line to a shopping cart (pricing is resolved server-side)."""
    route = client.path('/api/v1/carts/{cartId}/items', cartId=cartId)
    return await invoke_tool(client, tool_name='add_cart_item', kind='write', method='POST', route=route, json={'sku': sku, 'qty': qty}, idempotency_key=idempotency_key)


@mcp.tool(name='update_cart_item', description='Update the quantity of an existing cart line item.', annotations=tool_annotations('write', True))
async def update_cart_item(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])], sku: Annotated[str, Field(description='SKU code to update.', examples=['SKU-PHONE-001'])], qty: Annotated[int | None, Field(description='Updated quantity (1..99).', examples=[2])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Update the quantity of an existing cart line item."""
    route = client.path('/api/v1/carts/{cartId}/items/{sku}', cartId=cartId, sku=sku)
    return await invoke_tool(client, tool_name='update_cart_item', kind='write', method='PUT', route=route, json={'qty': qty}, idempotency_key=idempotency_key)


@mcp.tool(name='remove_cart_item', description='Remove a SKU line from a shopping cart.', annotations=tool_annotations('write', True))
async def remove_cart_item(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])], sku: Annotated[str, Field(description='SKU code to remove from the cart.', examples=['SKU-PHONE-001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Remove a SKU line from a shopping cart."""
    route = client.path('/api/v1/carts/{cartId}/items/{sku}', cartId=cartId, sku=sku)
    return await invoke_tool(client, tool_name='remove_cart_item', kind='write', method='DELETE', route=route, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
