"""MCP server for crm-admin-portal."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('crm-admin-portal', client, 'CRM operations portal tools via gateway')


@mcp.tool(name='otp_start', description='Start customer mobile OTP verification from CRM Admin Portal.', annotations=tool_annotations('write', False))
async def otp_start(mobile: Annotated[str, Field(description='10-digit Indian mobile number.', examples=['9000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Start customer mobile OTP verification from CRM Admin Portal."""
    route = '/api/v1/customers/otp/start'
    return await invoke_tool(client, tool_name='otp_start', kind='write', method='POST', route=route, json={'mobile': mobile}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='create_ticket', description='Open a customer support ticket from CRM Admin Portal.', annotations=tool_annotations('write', False))
async def create_ticket(subject: Annotated[str, Field(description='Short summary.', examples=['Order delayed'])], description: Annotated[str | None, Field(description='What happened.', examples=['Expected on Monday'])] = None, orderId: Annotated[str | None, Field(description='Order UUID; its value helps to set the priority.', examples=['00000000-0000-0000-0000-000000000001'])] = None, customerId: Annotated[str | None, Field(description='Staff only: the customer the ticket is for.')] = None, priority: Annotated[str | None, Field(description='Suggested priority; the suite decides.', examples=['P2'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Open a customer support ticket from CRM Admin Portal."""
    route = '/api/v1/tickets'
    return await invoke_tool(client, tool_name='create_ticket', kind='write', method='POST', route=route, json={'subject': subject, 'description': description, 'orderId': orderId, 'customerId': customerId, 'priority': priority}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='account_tree', description='Inspect the B2B account hierarchy tree from CRM Admin Portal.', annotations=tool_annotations('read', True))
async def account_tree(root: Annotated[str | None, Field(description='Optional root B2B account UUID.')] = None) -> Any:
    """Inspect the B2B account hierarchy tree from CRM Admin Portal."""
    route = '/api/v1/accounts/tree'
    return await invoke_tool(client, tool_name='account_tree', kind='read', method='GET', route=route, params={'root': root})


@mcp.tool(name='record_consent', description='Record DPDP data-principal consent from CRM Admin Portal.', annotations=tool_annotations('write', False))
async def record_consent(purpose: Annotated[str, Field(description='ORDER_FULFILMENT, MARKETING_SMS, MARKETING_WHATSAPP or ANALYTICS.', examples=['MARKETING_WHATSAPP'])], principalId: Annotated[str | None, Field(description='Customer UUID (CRM_ADMIN); default is the caller.')] = None, noticeVersion: Annotated[str | None, Field(description='Version of the privacy notice shown.', examples=['v1.0'])] = None, channel: Annotated[str | None, Field(description='Where consent was given.', examples=['WEB'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Record DPDP data-principal consent from CRM Admin Portal."""
    route = '/api/v1/dpdp/consent'
    return await invoke_tool(client, tool_name='record_consent', kind='write', method='POST', route=route, json={'purpose': purpose, 'principalId': principalId, 'noticeVersion': noticeVersion, 'channel': channel}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
