"""MCP server for bopis-pickup-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('bopis-pickup-service', client)


@mcp.tool(name='reserve_pickup', description='Reserve inventory at a BOPIS pickup hub and generate a hashed pickup code.', annotations=tool_annotations('write', False))
async def reserve_pickup(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], hub: Annotated[str, Field(description='Pickup hub code.', examples=['HUB-BLR-01'])], sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], qty: Annotated[int, Field(description='Quantity to hold at hub.', examples=[1])], recipientPhone: Annotated[str | None, Field(description='Optional pickup notification phone.', examples=['9000000001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Reserve inventory at a BOPIS pickup hub and generate a hashed pickup code."""
    route = '/api/v1/bopis/reservations'
    return await invoke_tool(client, tool_name='reserve_pickup', kind='write', method='POST', route=route, json={'orderId': orderId, 'hub': hub, 'sku': sku, 'qty': qty, 'recipientPhone': recipientPhone}, idempotency_key=idempotency_key)


@mcp.tool(name='mark_pickup_ready', description='Mark a BOPIS reservation as READY_FOR_PICKUP with a 3-day expiry window.', annotations=tool_annotations('write', True))
async def mark_pickup_ready(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Mark a BOPIS reservation as READY_FOR_PICKUP with a 3-day expiry window."""
    route = client.path('/api/v1/bopis/reservations/{id}/ready', id=id)
    return await invoke_tool(client, tool_name='mark_pickup_ready', kind='write', method='POST', route=route, idempotency_key=idempotency_key)


@mcp.tool(name='collect_pickup', description='Verify the customer pickup code and complete BOPIS order collection.', annotations=tool_annotations('write', False))
async def collect_pickup(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], code: Annotated[str, Field(description='6-digit customer pickup verification code.', examples=['123456'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Verify the customer pickup code and complete BOPIS order collection."""
    route = client.path('/api/v1/bopis/reservations/{id}/collect', id=id)
    return await invoke_tool(client, tool_name='collect_pickup', kind='write', method='POST', route=route, params={'code': code}, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
