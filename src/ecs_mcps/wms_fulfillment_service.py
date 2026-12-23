"""MCP server for wms-fulfillment-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('wms-fulfillment-service', client, 'Warehouse pick, pack, ship, and cancel wave workflows')


@mcp.tool(name='create_wave', description='Release a warehouse pick wave. place_order already creates one for its order.', annotations=tool_annotations('write', False))
async def create_wave(orderId: Annotated[str, Field(description='Order UUID the wave ships.', examples=['00000000-0000-0000-0000-000000000001'])], lines: Annotated[list[dict[str, Any]], Field(description='Pick lines as {sku, bin, qty}.', examples=[[{'sku': 'SKU-PHONE-001', 'bin': 'A-01', 'qty': 1}]])], warehouse: Annotated[str | None, Field(description='Warehouse code.', examples=['NDC-HR'])] = None, originPincode: Annotated[str | None, Field(description='Warehouse pincode.', examples=['122001'])] = None, destinationPincode: Annotated[str | None, Field(description='Delivery pincode.', examples=['560001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Release a warehouse pick wave. place_order already creates one for its order."""
    route = '/api/v1/wms/waves'
    return await invoke_tool(client, tool_name='create_wave', kind='write', method='POST', route=route, json={'orderId': orderId, 'lines': lines, 'warehouse': warehouse, 'originPincode': originPincode, 'destinationPincode': destinationPincode}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='list_waves_for_order', description='List the pick waves of an order and their status.', annotations=tool_annotations('read', True))
async def list_waves_for_order(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """List the pick waves of an order and their status."""
    route = '/api/v1/wms/waves'
    return await invoke_tool(client, tool_name='list_waves_for_order', kind='read', method='GET', route=route, params={'orderId': orderId})


@mcp.tool(name='pick_wave', description='Mark a released WMS wave as PICKED.', annotations=tool_annotations('write', True))
async def pick_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Mark a released WMS wave as PICKED."""
    route = client.path('/api/v1/wms/waves/{waveId}/pick', waveId=waveId)
    return await invoke_tool(client, tool_name='pick_wave', kind='write', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='pack_wave', description='Mark a picked WMS wave as PACKED.', annotations=tool_annotations('write', True))
async def pack_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Mark a picked WMS wave as PACKED."""
    route = client.path('/api/v1/wms/waves/{waveId}/pack', waveId=waveId)
    return await invoke_tool(client, tool_name='pack_wave', kind='write', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='ship_wave', description='Mark a packed WMS wave as SHIPPED. Payment capture starts from create_waybill or dispatch_order, not from here.', annotations=tool_annotations('write', True))
async def ship_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], carrier: Annotated[str | None, Field(description='Carrier code.', examples=['LAB'])] = None, awb: Annotated[str | None, Field(description='AWB number from create_waybill.', examples=['LAB-123456'])] = None, originPincode: Annotated[str | None, Field(description='Warehouse pincode.', examples=['122001'])] = None, destinationPincode: Annotated[str | None, Field(description='Delivery pincode.', examples=['560001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Mark a packed WMS wave as SHIPPED. Payment capture starts from create_waybill or dispatch_order, not from here."""
    route = client.path('/api/v1/wms/waves/{waveId}/ship', waveId=waveId)
    return await invoke_tool(client, tool_name='ship_wave', kind='write', method='POST', route=route, json={'carrier': carrier, 'awb': awb, 'originPincode': originPincode, 'destinationPincode': destinationPincode}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='cancel_wave', description='Cancel an unshipped WMS wave.', annotations=tool_annotations('write', True))
async def cancel_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Cancel an unshipped WMS wave."""
    route = client.path('/api/v1/wms/waves/{waveId}/cancel', waveId=waveId)
    return await invoke_tool(client, tool_name='cancel_wave', kind='write', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
