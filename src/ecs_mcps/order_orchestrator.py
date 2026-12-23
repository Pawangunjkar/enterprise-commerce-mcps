"""MCP server for order-orchestrator."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('order-orchestrator', client, 'Distributed checkout saga, order lifecycle, and merchandising recommendations')


@mcp.tool(name='place_order', description='Place an order through the checkout saga (the suite sets prices and taxes; requires approval).', annotations=tool_annotations('danger', True))
async def place_order(cartId: Annotated[str, Field(description='Cart identifier containing line items.', examples=['cart-1001'])], pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], paymentMode: Annotated[str, Field(description='Payment mode (UPI, CARD, NETBANKING, COD).', examples=['UPI'])], lines: Annotated[list[dict[str, Any]] | None, Field(description='Optional explicit line items [{sku, qty}].', examples=[[{'sku': 'SKU-PHONE-001', 'qty': 1}]])] = None, checkoutId: Annotated[str | None, Field(description='Optional checkout intent ID.', examples=['00000000-0000-0000-0000-000000000001'])] = None, addressLine: Annotated[str | None, Field(description='Delivery address, at most 512 characters.', examples=['12 MG Road, Bengaluru'])] = None, buyerGstin: Annotated[str | None, Field(description='Buyer GSTIN for a B2B tax invoice.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Place an order through the checkout saga (the suite sets prices and taxes; requires approval)."""
    route = '/api/v1/orders'
    return await invoke_tool(client, tool_name='place_order', kind='danger', method='POST', route=route, json={'cartId': cartId, 'pincode': pincode, 'paymentMode': paymentMode, 'lines': lines, 'checkoutId': checkoutId, 'addressLine': addressLine, 'buyerGstin': buyerGstin}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='list_orders', description='List orders for the current buyer or admin view with pagination.', annotations=tool_annotations('read', True))
async def list_orders(customer: Annotated[str | None, Field(description="'me' for the caller's own orders; 'all' for the whole tenant (OMS_ADMIN only).", examples=['me'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
    """List orders for the current buyer or admin view with pagination."""
    route = '/api/v1/orders'
    return await invoke_tool(client, tool_name='list_orders', kind='read', method='GET', route=route, params={'customer': customer, 'page': page, 'size': size})


@mcp.tool(name='get_order', description='Fetch a single order view with per-line tax breakdown.', annotations=tool_annotations('read', True))
async def get_order(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Fetch a single order view with per-line tax breakdown."""
    route = client.path('/api/v1/orders/{id}', id=id)
    return await invoke_tool(client, tool_name='get_order', kind='read', method='GET', route=route)


@mcp.tool(name='dispatch_order', description='Dispatch an order: takes the stock out, captures the authorised payment and issues the invoice (requires approval).', annotations=tool_annotations('danger', True))
async def dispatch_order(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Dispatch an order: takes the stock out, captures the authorised payment and issues the invoice (requires approval)."""
    route = client.path('/api/v1/orders/{id}/dispatch', id=id)
    return await invoke_tool(client, tool_name='dispatch_order', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='cancel_order', description='Cancel an un-dispatched order and compensate stock, payment, and WMS wave (requires approval).', annotations=tool_annotations('danger', True))
async def cancel_order(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], reason: Annotated[str | None, Field(description='Optional cancellation reason.', examples=['Customer cancelled before dispatch'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Cancel an un-dispatched order and compensate stock, payment, and WMS wave (requires approval)."""
    body = {'reason': reason} if reason is not None else None
    route = client.path('/api/v1/orders/{id}/cancel', id=id)
    return await invoke_tool(client, tool_name='cancel_order', kind='danger', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_order_saga', description='Show each checkout step of an order and where it failed (OMS_ADMIN).', annotations=tool_annotations('read', True))
async def get_order_saga(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Show each checkout step of an order and where it failed (OMS_ADMIN)."""
    route = client.path('/api/v1/orders/{id}/saga', id=id)
    return await invoke_tool(client, tool_name='get_order_saga', kind='read', method='GET', route=route)


@mcp.tool(name='suggest_recommendations', description='Compute cross-sell and up-sell merchandising suggestions for cart SKUs.', annotations=tool_annotations('read', True))
async def suggest_recommendations(skus: Annotated[list[str], Field(description='SKUs currently in cart.', examples=[['SKU-PHONE-001']])], customerId: Annotated[str | None, Field(description='Optional customer identifier.', examples=['buyer-1'])] = None, limit: Annotated[int | None, Field(description='Maximum suggestions (1..12).', examples=[5])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Compute cross-sell and up-sell merchandising suggestions for cart SKUs."""
    route = '/api/v1/recommendations'
    return await invoke_tool(client, tool_name='suggest_recommendations', kind='read', method='POST', route=route, json={'skus': skus, 'customerId': customerId, 'limit': limit}, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
