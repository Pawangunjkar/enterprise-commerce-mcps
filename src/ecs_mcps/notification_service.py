"""MCP server for notification-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('notification-service', client, 'WhatsApp, SMS, and email customer notifications')


@mcp.tool(name='send_notification', description='Send an SMS, WhatsApp, or email notification to a recipient (requires approval).', annotations=tool_annotations('danger', False))
async def send_notification(channel: Annotated[str, Field(description='Delivery channel: SMS, WHATSAPP, or EMAIL.', examples=['SMS'])], to: Annotated[str, Field(description='Recipient mobile number or email address.', examples=['9000000001'])], template: Annotated[str, Field(description='Registered template code (e.g. ORDER_PLACED).', examples=['ORDER_PLACED'])], params: Annotated[dict[str, Any] | None, Field(description='Template placeholder substitutions.', examples=[{'orderNumber': 'ECS-1001'}])] = None, customerId: Annotated[str | None, Field(description='Customer UUID used to check DPDP marketing consent.', examples=['00000000-0000-0000-0000-000000000010'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Send an SMS, WhatsApp, or email notification to a recipient (requires approval)."""
    route = '/api/v1/notifications'
    return await invoke_tool(client, tool_name='send_notification', kind='danger', method='POST', route=route, json={'channel': channel, 'to': to, 'template': template, 'params': params, 'customerId': customerId}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_notification', description='Fetch delivery status and masked metadata for a notification message ID.', annotations=tool_annotations('read', True))
async def get_notification(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Fetch delivery status and masked metadata for a notification message ID."""
    route = client.path('/api/v1/notifications/{id}', id=id)
    return await invoke_tool(client, tool_name='get_notification', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
