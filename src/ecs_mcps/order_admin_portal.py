"""MCP server for order-admin-portal."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('order-admin-portal', client, 'OMS operations portal tools via gateway')


@mcp.tool(name='place_order', description='Place an order via OMS Admin Portal (requires approval).', annotations=tool_annotations('danger', True))
async def place_order(cartId: Annotated[str, Field(description='Cart identifier.', examples=['cart-1001'])], pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], paymentMode: Annotated[str, Field(description='Payment mode (UPI, CARD, NETBANKING, COD).', examples=['UPI'])], lines: Annotated[list[dict[str, Any]] | None, Field(description='Optional explicit line items [{sku, qty}].')] = None, checkoutId: Annotated[str | None, Field(description='Optional checkout intent ID.')] = None, addressLine: Annotated[str | None, Field(description='Delivery address, at most 512 characters.', examples=['12 MG Road, Bengaluru'])] = None, buyerGstin: Annotated[str | None, Field(description='Buyer GSTIN for a B2B tax invoice.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Place an order via OMS Admin Portal (requires approval)."""
    route = '/api/v1/orders'
    return await invoke_tool(client, tool_name='place_order', kind='danger', method='POST', route=route, json={'cartId': cartId, 'pincode': pincode, 'paymentMode': paymentMode, 'lines': lines, 'checkoutId': checkoutId, 'addressLine': addressLine, 'buyerGstin': buyerGstin}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='create_wave', description='Create a warehouse pick wave from the OMS console.', annotations=tool_annotations('write', False))
async def create_wave(orderId: Annotated[str, Field(description='Order UUID the wave ships.', examples=['00000000-0000-0000-0000-000000000001'])], lines: Annotated[list[dict[str, Any]], Field(description='Pick lines as {sku, bin, qty}.', examples=[[{'sku': 'SKU-PHONE-001', 'bin': 'A-01', 'qty': 1}]])], warehouse: Annotated[str | None, Field(description='Warehouse code.', examples=['NDC-HR'])] = None, originPincode: Annotated[str | None, Field(description='Warehouse pincode.', examples=['122001'])] = None, destinationPincode: Annotated[str | None, Field(description='Delivery pincode.', examples=['560001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Create a warehouse pick wave from the OMS console."""
    route = '/api/v1/wms/waves'
    return await invoke_tool(client, tool_name='create_wave', kind='write', method='POST', route=route, json={'orderId': orderId, 'lines': lines, 'warehouse': warehouse, 'originPincode': originPincode, 'destinationPincode': destinationPincode}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='ndr_action', description='Execute an NDR action on a stuck shipment (requires approval).', annotations=tool_annotations('danger', False))
async def ndr_action(awb: Annotated[str, Field(description='Shipment Air Waybill.', examples=['LAB-123456'])], action: Annotated[str, Field(description='REATTEMPT, CHANGE_ADDRESS, CHANGE_PHONE or RTO (RTO needs OMS_ADMIN and a reason).', examples=['REATTEMPT'])], reason: Annotated[str | None, Field(description='Reason note (required for RTO).')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Execute an NDR action on a stuck shipment (requires approval)."""
    route = client.path('/api/v1/ndr/{awb}/action', awb=awb)
    return await invoke_tool(client, tool_name='ndr_action', kind='danger', method='POST', route=route, params={'action': action, 'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
