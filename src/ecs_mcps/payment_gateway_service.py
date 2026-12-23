"""MCP server for payment-gateway-service."""

from __future__ import annotations

import os
from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('payment-gateway-service', client, 'Payment authorization, capture, refund, BharatQR, and lab simulation')


@mcp.tool(name='create_bharat_qr', description='Generate a dynamic UPI BharatQR URI and intents for an existing order.', annotations=tool_annotations('write', False))
async def create_bharat_qr(orderId: Annotated[str, Field(description='Order UUID for which BharatQR is generated.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Generate a dynamic UPI BharatQR URI and intents for an existing order."""
    route = '/api/v1/payments/upi/bharat-qr'
    return await invoke_tool(client, tool_name='create_bharat_qr', kind='write', method='POST', route=route, json={'orderId': orderId}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='payment_status', description='Check current authorization/capture/refund status for a payment transaction.', annotations=tool_annotations('read', True))
async def payment_status(txnId: Annotated[str, Field(description='Payment transaction UUID or reference.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Check current authorization/capture/refund status for a payment transaction."""
    route = client.path('/api/v1/payments/{txnId}/status', txnId=txnId)
    return await invoke_tool(client, tool_name='payment_status', kind='read', method='GET', route=route)


@mcp.tool(name='list_payments', description='List payments with captured and refunded amounts (BILLING_ADMIN).', annotations=tool_annotations('read', True))
async def list_payments(orderId: Annotated[str | None, Field(description='Only payments of this order.', examples=['00000000-0000-0000-0000-000000000001'])] = None, status: Annotated[str | None, Field(description='CREATED, PENDING, AUTHORIZED, CAPTURED, FAILED, CANCELLED, REFUNDED or PARTIALLY_REFUNDED.', examples=['CAPTURED'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
    """List payments with captured and refunded amounts (BILLING_ADMIN)."""
    route = '/api/v1/payments'
    return await invoke_tool(client, tool_name='list_payments', kind='read', method='GET', route=route, params={'orderId': orderId, 'status': status, 'page': page, 'size': size})


@mcp.tool(name='authorize_payment', description="Hold an amount on the buyer's payment method (SERVICE role; place_order does this itself).", annotations=tool_annotations('danger', True))
async def authorize_payment(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], amount: Annotated[str, Field(description='Authorization amount in INR decimal string.', examples=['1999.00'])], mode: Annotated[str | None, Field(description='Payment mode (UPI, CARD, NETBANKING).', examples=['UPI'])] = None, customerId: Annotated[str | None, Field(description='Buyer the payment belongs to.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Hold an amount on the buyer's payment method (SERVICE role; place_order does this itself)."""
    validate_money(amount, 'amount')
    route = '/api/v1/payments/authorize'
    return await invoke_tool(client, tool_name='authorize_payment', kind='danger', method='POST', route=route, json={'orderId': orderId, 'amount': amount, 'mode': mode, 'customerId': customerId}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='capture_payment', description='Capture funds on an authorized payment transaction (requires approval).', annotations=tool_annotations('danger', True))
async def capture_payment(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], amount: Annotated[str | None, Field(description='Optional capture INR amount (defaults to authorized total).', examples=['1999.00'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Capture funds on an authorized payment transaction (requires approval)."""
    validate_money(amount, 'amount')
    route = client.path('/api/v1/payments/{id}/capture', id=id)
    return await invoke_tool(client, tool_name='capture_payment', kind='danger', method='POST', route=route, json={'amount': amount}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='void_payment', description='Void an authorized un-captured payment (requires approval).', annotations=tool_annotations('danger', True))
async def void_payment(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Void an authorized un-captured payment (requires approval)."""
    route = client.path('/api/v1/payments/{id}/void', id=id)
    return await invoke_tool(client, tool_name='void_payment', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='refund_payment', description='Issue a full or partial refund on a captured payment (requires approval).', annotations=tool_annotations('danger', False))
async def refund_payment(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], amount: Annotated[str, Field(description='Refund INR decimal amount (required).', examples=['1999.00'])], reason: Annotated[str | None, Field(description='Refund reason note.', examples=['Order returned'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Issue a full or partial refund on a captured payment (requires approval)."""
    validate_money(amount, 'amount')
    route = client.path('/api/v1/payments/{id}/refund', id=id)
    return await invoke_tool(client, tool_name='refund_payment', kind='danger', method='POST', route=route, json={'amount': amount, 'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)


if os.environ.get("ECS_MCP_LAB") == "1":
    @mcp.tool(name='simulate_success', description='Simulate payment capture in lab mode only (only with ECS_MCP_LAB=1; requires approval).', annotations=tool_annotations('danger', True))
    async def simulate_success(txnId: Annotated[str, Field(description='Payment transaction ID or reference.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
        """Simulate payment capture in lab mode only (only with ECS_MCP_LAB=1; requires approval)."""
        route = client.path('/api/v1/payments/{txnId}/simulate-success', txnId=txnId)
        return await invoke_tool(client, tool_name='simulate_success', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
