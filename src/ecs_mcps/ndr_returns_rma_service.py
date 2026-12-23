"""MCP server for ndr-returns-rma-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('ndr-returns-rma-service', client, 'NDR delivery reattempt/RTO actions and Returns RMA workflow')


@mcp.tool(name='ndr_action', description='Record an NDR resolution such as REATTEMPT or RTO (requires approval).', annotations=tool_annotations('danger', False))
async def ndr_action(awb: Annotated[str, Field(description='Shipment Air Waybill.', examples=['LAB-123456'])], action: Annotated[str, Field(description='REATTEMPT, CHANGE_ADDRESS, CHANGE_PHONE or RTO (RTO needs OMS_ADMIN and a reason).', examples=['REATTEMPT'])], reason: Annotated[str | None, Field(description='Reason note (required for RTO).', examples=['Customer unreachable'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Record an NDR resolution such as REATTEMPT or RTO (requires approval)."""
    route = client.path('/api/v1/ndr/{awb}/action', awb=awb)
    return await invoke_tool(client, tool_name='ndr_action', kind='danger', method='POST', route=route, params={'action': action, 'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='create_return_rma', description='Ask to return a delivered order line. Delivery date and refund come from the order, not from this call.', annotations=tool_annotations('write', False))
async def create_return_rma(orderId: Annotated[str, Field(description='Delivered order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], sku: Annotated[str, Field(description='Returned SKU.', examples=['SKU-PHONE-001'])], reason: Annotated[str, Field(description='Return reason description.', examples=['Defective screen'])], refundAmountInr: Annotated[str | None, Field(description='Staff only: agree a smaller refund. The suite works out the amount that was paid.')] = None, qty: Annotated[int | None, Field(description='Quantity returned.', examples=[1])] = None, imei: Annotated[str | None, Field(description='Optional 15-digit device IMEI.', examples=['356938035643809'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Ask to return a delivered order line. Delivery date and refund come from the order, not from this call."""
    validate_money(refundAmountInr, 'refundAmountInr')
    route = '/api/v1/ndr/returns'
    return await invoke_tool(client, tool_name='create_return_rma', kind='write', method='POST', route=route, json={'orderId': orderId, 'sku': sku, 'reason': reason, 'refundAmountInr': refundAmountInr, 'qty': qty, 'imei': imei}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='update_return_status', description='Advance Return RMA status; QC_PASSED triggers payment refund and ATP restock (requires approval).', annotations=tool_annotations('danger', False))
async def update_return_status(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], status: Annotated[str, Field(description='APPROVED, REJECTED, PICKUP_SCHEDULED, RECEIVED, QC_PASSED, QC_FAILED or REFUNDED.', examples=['QC_PASSED'])], qcNotes: Annotated[str | None, Field(description='Warehouse QC inspection notes.', examples=['Verified intact'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Advance Return RMA status; QC_PASSED triggers payment refund and ATP restock (requires approval)."""
    route = client.path('/api/v1/ndr/returns/{id}/status', id=id)
    return await invoke_tool(client, tool_name='update_return_status', kind='danger', method='POST', route=route, json={'status': status, 'qcNotes': qcNotes}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
