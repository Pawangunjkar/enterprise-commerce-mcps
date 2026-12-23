"""MCP server for atp-inventory-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('atp-inventory-service', client, 'Available-to-promise Postgres stock locking, commit, and release')


@mcp.tool(name='lock_stock', description='Reserve stock directly. Not needed before place_order, which reserves its own stock.', annotations=tool_annotations('write', False))
async def lock_stock(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int, Field(description='Quantity to reserve (1..99).', examples=[1])], orderId: Annotated[str | None, Field(description='Order UUID associated with the reservation.', examples=['00000000-0000-0000-0000-000000000001'])] = None, warehouse: Annotated[str | None, Field(description='Warehouse code.', examples=['NDC-HR'])] = None, holdMinutes: Annotated[int | None, Field(description='How long to hold the stock; default 15 minutes.', examples=[15])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Reserve stock directly. Not needed before place_order, which reserves its own stock."""
    route = '/api/v1/inventory/lock'
    return await invoke_tool(client, tool_name='lock_stock', kind='write', method='POST', route=route, json={'sku': sku, 'qty': qty, 'orderId': orderId, 'warehouse': warehouse, 'holdMinutes': holdMinutes}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='unlock_stock', description='Release an existing inventory reservation back to available stock.', annotations=tool_annotations('write', True))
async def unlock_stock(reservationId: Annotated[str | None, Field(description='Reservation to release.', examples=['00000000-0000-0000-0000-000000000001'])] = None, orderId: Annotated[str | None, Field(description='Release everything this order still holds.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Release an existing inventory reservation back to available stock."""
    route = '/api/v1/inventory/unlock'
    return await invoke_tool(client, tool_name='unlock_stock', kind='write', method='POST', route=route, json={'reservationId': reservationId, 'orderId': orderId}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='commit_stock', description='Take reserved stock out for good. dispatch_order does this itself.', annotations=tool_annotations('danger', True))
async def commit_stock(orderId: Annotated[str | None, Field(description='Commit every reservation of this order.', examples=['00000000-0000-0000-0000-000000000001'])] = None, reservationId: Annotated[str | None, Field(description='Commit one reservation.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Take reserved stock out for good. dispatch_order does this itself."""
    route = '/api/v1/inventory/commit'
    return await invoke_tool(client, tool_name='commit_stock', kind='danger', method='POST', route=route, json={'orderId': orderId, 'reservationId': reservationId}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_stock', description='Check how many units of a SKU can still be promised.', annotations=tool_annotations('read', True))
async def get_stock(sku: Annotated[str, Field(description='Catalog SKU code.', examples=['SKU-PHONE-001'])], warehouse: Annotated[str | None, Field(description='Warehouse code; default is the main warehouse.', examples=['NDC-HR'])] = None) -> Any:
    """Check how many units of a SKU can still be promised."""
    route = client.path('/api/v1/inventory/stock/{sku}', sku=sku)
    return await invoke_tool(client, tool_name='get_stock', kind='read', method='GET', route=route, params={'warehouse': warehouse})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
