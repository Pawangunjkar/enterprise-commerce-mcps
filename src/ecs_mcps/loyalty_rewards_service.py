"""MCP server for loyalty-rewards-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('loyalty-rewards-service', client, 'Loyalty points ledger, campaigns, and point redemption')


@mcp.tool(name='get_loyalty', description='Look up customer loyalty point balance, tier, and active campaign multiplier.', annotations=tool_annotations('read', True))
async def get_loyalty(customerId: Annotated[str, Field(description='Customer identifier.', examples=['00000000-0000-0000-0000-000000000001'])], festivalMultiplier: Annotated[str | None, Field(description='Lab-only multiplier override.')] = None) -> Any:
    """Look up customer loyalty point balance, tier, and active campaign multiplier."""
    validate_money(festivalMultiplier, 'festivalMultiplier')
    route = client.path('/api/v1/loyalty/{customerId}', customerId=customerId)
    return await invoke_tool(client, tool_name='get_loyalty', kind='read', method='GET', route=route, params={'festivalMultiplier': festivalMultiplier})


@mcp.tool(name='redeem_loyalty', description='Spend loyalty points of a customer on an order.', annotations=tool_annotations('danger', True))
async def redeem_loyalty(customerId: Annotated[str, Field(description='Customer identifier.', examples=['00000000-0000-0000-0000-000000000001'])], points: Annotated[int, Field(description='Positive loyalty points to redeem.', examples=[100])], orderId: Annotated[str | None, Field(description='Order UUID receiving the redemption discount.', examples=['00000000-0000-0000-0000-000000000001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Spend loyalty points of a customer on an order."""
    route = client.path('/api/v1/loyalty/{customerId}/redeem', customerId=customerId)
    return await invoke_tool(client, tool_name='redeem_loyalty', kind='danger', method='POST', route=route, json={'points': points, 'orderId': orderId}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
