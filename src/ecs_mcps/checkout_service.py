"""MCP server for checkout-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('checkout-service', client, 'Checkout intent validation and COD ceiling checks')


@mcp.tool(name='create_checkout_intent', description='Create a checkout intent after validating pincode and COD rules against cart totals.', annotations=tool_annotations('write', False))
async def create_checkout_intent(cartId: Annotated[str, Field(description='Shopping cart identifier.', examples=['cart-1001'])], pincode: Annotated[str, Field(description='6-digit Indian postal pincode.', examples=['560001'])], paymentMode: Annotated[str, Field(description='Payment mode (UPI, CARD, NETBANKING, COD).', examples=['UPI'])], gstin: Annotated[str | None, Field(description='Optional buyer B2B 15-character GSTIN.', examples=['27ABCDE1234F1Z0'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Create a checkout intent after validating pincode and COD rules against cart totals."""
    route = '/api/v1/checkout/intent'
    return await invoke_tool(client, tool_name='create_checkout_intent', kind='write', method='POST', route=route, json={'cartId': cartId, 'pincode': pincode, 'paymentMode': paymentMode, 'gstin': gstin}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_checkout_intent', description='Retrieve an active checkout intent from Redis.', annotations=tool_annotations('read', True))
async def get_checkout_intent(checkoutId: Annotated[str, Field(description='Checkout intent UUID.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Retrieve an active checkout intent from Redis."""
    route = client.path('/api/v1/checkout/{checkoutId}', checkoutId=checkoutId)
    return await invoke_tool(client, tool_name='get_checkout_intent', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
