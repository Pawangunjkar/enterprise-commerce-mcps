"""MCP server for atp-inventory-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('atp-inventory-service', client)


@mcp.tool(name='lock_stock', description='Reserve available-to-promise inventory for an order with a 15-minute TTL.', annotations=tool_annotations('write', False))
async def lock_stock(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], orderId: Annotated[str | None, Field(description='Order UUID associated with the reservation.', examples=['00000000-0000-0000-0000-000000000001'])] = None, qty: Annotated[int | None, Field(description='Quantity to reserve (1..99).', examples=[1])] = None, warehouse: Annotated[str | None, Field(description='Warehouse code (e.g. DEL-FC-01).', examples=['DEL-FC-01'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Reserve available-to-promise inventory for an order with a 15-minute TTL."""
    route = '/api/v1/inventory/lock'
    return await invoke_tool(client, tool_name='lock_stock', kind='write', method='POST', route=route, json={'sku': sku, 'orderId': orderId, 'qty': qty, 'warehouse': warehouse}, idempotency_key=idempotency_key)


@mcp.tool(name='unlock_stock', description='Release an existing inventory reservation back to available stock.', annotations=tool_annotations('write', True))
async def unlock_stock(payload: Annotated[dict[str, Any], Field(description='Unlock request containing reservationId or orderId/sku.', examples=[{'reservationId': '00000000-0000-0000-0000-000000000001'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Release an existing inventory reservation back to available stock."""
    route = '/api/v1/inventory/unlock'
    return await invoke_tool(client, tool_name='unlock_stock', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='commit_stock', description='Permanently deduct reserved inventory on order dispatch.', annotations=tool_annotations('write', True))
async def commit_stock(payload: Annotated[dict[str, Any], Field(description='Commit request containing orderId or reservationId.', examples=[{'orderId': '00000000-0000-0000-0000-000000000001'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Permanently deduct reserved inventory on order dispatch."""
    route = '/api/v1/inventory/commit'
    return await invoke_tool(client, tool_name='commit_stock', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='get_stock', description='Check available, reserved, and total on-hand stock for a SKU.', annotations=tool_annotations('read', True))
async def get_stock(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])], warehouse: Annotated[str | None, Field(description='Optional warehouse filter.', examples=['DEL-FC-01'])] = None) -> Any:
    """Check available, reserved, and total on-hand stock for a SKU."""
    route = client.path('/api/v1/inventory/stock/{sku}', sku=sku)
    return await invoke_tool(client, tool_name='get_stock', kind='read', method='GET', route=route, params={'warehouse': warehouse})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
