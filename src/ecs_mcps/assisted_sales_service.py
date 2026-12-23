"""MCP server for assisted-sales-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('assisted-sales-service', client)


@mcp.tool(name='create_paylink', description='Create a hashed single-use payment link for an assisted sale (dangerous; requires approval).', annotations=tool_annotations('danger', False))
async def create_paylink(orderId: Annotated[str, Field(description='Existing order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], mobile: Annotated[str | None, Field(description='Optional buyer 10-digit mobile.', examples=['9000000001'])] = None, channel: Annotated[str | None, Field(description='Dispatch channel (WHATSAPP, SMS).', examples=['WHATSAPP'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Create a hashed single-use payment link for an assisted sale (dangerous; requires approval)."""
    route = '/api/v1/assisted-sales/paylinks'
    return await invoke_tool(client, tool_name='create_paylink', kind='danger', method='POST', route=route, json={'orderId': orderId, 'mobile': mobile, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_paylink', description='Redeem and inspect a single-use paylink summary and BharatQR payload.', annotations=tool_annotations('read', True))
async def get_paylink(token: Annotated[str, Field(description='Single-use paylink token.', examples=['tok-sample-1'])]) -> Any:
    """Redeem and inspect a single-use paylink summary and BharatQR payload."""
    route = client.path('/api/v1/assisted-sales/paylinks/{token}', token=token)
    return await invoke_tool(client, tool_name='get_paylink', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
