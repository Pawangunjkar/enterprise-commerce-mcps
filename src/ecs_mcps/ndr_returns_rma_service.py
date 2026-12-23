"""MCP server for ndr-returns-rma-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('ndr-returns-rma-service', client)


@mcp.tool(name='ndr_action', description='Record an NDR resolution such as REATTEMPT or RTO (dangerous; requires approval).', annotations=tool_annotations('danger', False))
async def ndr_action(awb: Annotated[str, Field(description='Shipment Air Waybill.', examples=['LAB-123456'])], action: Annotated[str, Field(description='NDR resolution enum: REATTEMPT, RESCHEDULE, ADDRESS_UPDATED, RTO.', examples=['REATTEMPT'])], reason: Annotated[str | None, Field(description='Reason note (required for RTO).', examples=['Customer unreachable'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Record an NDR resolution such as REATTEMPT or RTO (dangerous; requires approval)."""
    route = client.path('/api/v1/ndr/{awb}/action', awb=awb)
    return await invoke_tool(client, tool_name='ndr_action', kind='danger', method='POST', route=route, params={'action': action, 'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='create_return_rma', description='Initiate a customer Return RMA request within the allowed return window.', annotations=tool_annotations('write', False))
async def create_return_rma(orderId: Annotated[str, Field(description='Delivered order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], sku: Annotated[str, Field(description='Returned SKU.', examples=['SKU-PHONE-001'])], deliveredAt: Annotated[str, Field(description='ISO-8601 delivery timestamp for return window validation.', examples=['2026-04-01T12:00:00Z'])], reason: Annotated[str, Field(description='Return reason description.', examples=['Defective screen'])], refundAmountInr: Annotated[str, Field(description='Requested refund amount in INR decimal string.', examples=['1999.00'])], qty: Annotated[int | None, Field(description='Quantity returned.', examples=[1])] = None, imei: Annotated[str | None, Field(description='Optional 15-digit device IMEI.', examples=['356938035643809'])] = None, customerId: Annotated[str | None, Field(description='Optional customer identifier.', examples=['00000000-0000-0000-0000-000000000001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Initiate a customer Return RMA request within the allowed return window."""
    validate_money(refundAmountInr, 'refundAmountInr')
    route = '/api/v1/ndr/returns'
    return await invoke_tool(client, tool_name='create_return_rma', kind='write', method='POST', route=route, json={'orderId': orderId, 'sku': sku, 'deliveredAt': deliveredAt, 'reason': reason, 'refundAmountInr': refundAmountInr, 'qty': qty, 'imei': imei, 'customerId': customerId}, idempotency_key=idempotency_key)


@mcp.tool(name='update_return_status', description='Advance Return RMA status; QC_PASSED triggers payment refund and ATP restock (dangerous; requires approval).', annotations=tool_annotations('danger', False))
async def update_return_status(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], status: Annotated[str, Field(description='Target ReturnStatus (PICKED_UP, QC_PASSED, QC_FAILED, REFUNDED).', examples=['QC_PASSED'])], qcNotes: Annotated[str | None, Field(description='Warehouse QC inspection notes.', examples=['Verified intact'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Advance Return RMA status; QC_PASSED triggers payment refund and ATP restock (dangerous; requires approval)."""
    route = client.path('/api/v1/ndr/returns/{id}/status', id=id)
    return await invoke_tool(client, tool_name='update_return_status', kind='danger', method='POST', route=route, json={'status': status, 'qcNotes': qcNotes}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
