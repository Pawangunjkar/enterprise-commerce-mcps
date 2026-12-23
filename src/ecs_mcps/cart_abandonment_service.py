"""MCP server for cart-abandonment-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('cart-abandonment-service', client, 'DPDP-checked abandoned cart recovery triggers')


@mcp.tool(name='mark_abandoned', description='Trigger abandoned-cart recovery outreach after verifying DPDP marketing consent.', annotations=tool_annotations('write', False))
async def mark_abandoned(cartId: Annotated[str, Field(description='Abandoned shopping cart identifier.', examples=['cart-1001'])], customerId: Annotated[str | None, Field(description='Optional customer UUID for marketing consent check.', examples=['00000000-0000-0000-0000-000000000001'])] = None, channel: Annotated[str | None, Field(description='WHATSAPP or SMS.', examples=['WHATSAPP'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Trigger abandoned-cart recovery outreach after verifying DPDP marketing consent."""
    route = '/api/v1/carts/abandonment'
    return await invoke_tool(client, tool_name='mark_abandoned', kind='write', method='POST', route=route, json={'cartId': cartId, 'customerId': customerId, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
