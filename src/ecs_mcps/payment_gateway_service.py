"""MCP server for payment-gateway-service."""

from __future__ import annotations

import os
from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('payment-gateway-service', client)


@mcp.tool(name='create_bharat_qr', description='Generate a dynamic UPI BharatQR URI and intents for an existing order.', annotations=tool_annotations('write', False))
async def create_bharat_qr(orderId: Annotated[str, Field(description='Order UUID for which BharatQR is generated.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Generate a dynamic UPI BharatQR URI and intents for an existing order."""
    route = '/api/v1/payments/upi/bharat-qr'
    return await invoke_tool(client, tool_name='create_bharat_qr', kind='write', method='POST', route=route, json={'orderId': orderId}, idempotency_key=idempotency_key)


@mcp.tool(name='payment_status', description='Check current authorization/capture/refund status for a payment transaction.', annotations=tool_annotations('read', True))
async def payment_status(txnId: Annotated[str, Field(description='Payment transaction UUID or reference.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Check current authorization/capture/refund status for a payment transaction."""
    route = client.path('/api/v1/payments/{txnId}/status', txnId=txnId)
    return await invoke_tool(client, tool_name='payment_status', kind='read', method='GET', route=route)


@mcp.tool(name='authorize_payment', description='Authorize a payment hold against an order.', annotations=tool_annotations('write', True))
async def authorize_payment(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], amount: Annotated[str, Field(description='Authorization amount in INR decimal string.', examples=['1999.00'])], mode: Annotated[str | None, Field(description='Payment mode (UPI, CARD, NETBANKING).', examples=['UPI'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Authorize a payment hold against an order."""
    validate_money(amount, 'amount')
    route = '/api/v1/payments/authorize'
    return await invoke_tool(client, tool_name='authorize_payment', kind='write', method='POST', route=route, json={'orderId': orderId, 'amount': amount, 'mode': mode}, idempotency_key=idempotency_key)


@mcp.tool(name='capture_payment', description='Capture funds on an authorized payment transaction (dangerous; requires approval).', annotations=tool_annotations('danger', True))
async def capture_payment(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], amount: Annotated[str | None, Field(description='Optional capture INR amount (defaults to authorized total).', examples=['1999.00'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Capture funds on an authorized payment transaction (dangerous; requires approval)."""
    validate_money(amount, 'amount')
    route = client.path('/api/v1/payments/{id}/capture', id=id)
    return await invoke_tool(client, tool_name='capture_payment', kind='danger', method='POST', route=route, json={'amount': amount}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='void_payment', description='Void an authorized un-captured payment (dangerous; requires approval).', annotations=tool_annotations('danger', True))
async def void_payment(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Void an authorized un-captured payment (dangerous; requires approval)."""
    route = client.path('/api/v1/payments/{id}/void', id=id)
    return await invoke_tool(client, tool_name='void_payment', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='refund_payment', description='Issue a full or partial refund on a captured payment (dangerous; requires approval).', annotations=tool_annotations('danger', False))
async def refund_payment(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], amount: Annotated[str, Field(description='Refund INR decimal amount (required).', examples=['1999.00'])], reason: Annotated[str | None, Field(description='Refund reason note.', examples=['Order returned'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Issue a full or partial refund on a captured payment (dangerous; requires approval)."""
    validate_money(amount, 'amount')
    route = client.path('/api/v1/payments/{id}/refund', id=id)
    return await invoke_tool(client, tool_name='refund_payment', kind='danger', method='POST', route=route, json={'amount': amount, 'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)


if os.environ.get("ECS_MCP_LAB") == "1":
    @mcp.tool(name='simulate_success', description='Simulate payment capture in lab mode only (dangerous; available only when ECS_MCP_LAB=1).', annotations=tool_annotations('danger', True))
    async def simulate_success(txnId: Annotated[str, Field(description='Payment transaction ID or reference.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
        """Simulate payment capture in lab mode only (dangerous; available only when ECS_MCP_LAB=1)."""
        route = client.path('/api/v1/payments/{txnId}/simulate-success', txnId=txnId)
        return await invoke_tool(client, tool_name='simulate_success', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
