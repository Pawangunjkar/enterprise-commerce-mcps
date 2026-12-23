"""MCP server for assisted-sales-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('assisted-sales-service', client, 'Assisted-sales WhatsApp paylinks and redemption')


@mcp.tool(name='create_paylink', description='Create a hashed single-use payment link for an assisted sale (requires approval).', annotations=tool_annotations('danger', False))
async def create_paylink(orderId: Annotated[str, Field(description='Existing order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], mobile: Annotated[str | None, Field(description='Optional buyer 10-digit mobile.', examples=['9000000001'])] = None, channel: Annotated[str | None, Field(description='Dispatch channel (WHATSAPP, SMS).', examples=['WHATSAPP'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Create a hashed single-use payment link for an assisted sale (requires approval)."""
    route = '/api/v1/assisted-sales/paylinks'
    return await invoke_tool(client, tool_name='create_paylink', kind='danger', method='POST', route=route, json={'orderId': orderId, 'mobile': mobile, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_paylink', description='Open a payment link. This uses it up: the customer can no longer open it afterwards.', annotations=tool_annotations('danger', False))
async def get_paylink(token: Annotated[str, Field(description='Single-use paylink token.', examples=['tok-sample-1'])], confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Open a payment link. This uses it up: the customer can no longer open it afterwards."""
    route = client.path('/api/v1/assisted-sales/paylinks/{token}', token=token)
    return await invoke_tool(client, tool_name='get_paylink', kind='danger', method='GET', route=route, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
