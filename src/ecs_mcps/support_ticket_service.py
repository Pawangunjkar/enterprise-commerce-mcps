"""MCP server for support-ticket-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('support-ticket-service', client, 'Customer support tickets with SLA prioritization')


@mcp.tool(name='create_ticket', description='Open a customer support ticket with automatic SLA deadline calculation.', annotations=tool_annotations('write', False))
async def create_ticket(subject: Annotated[str, Field(description='Short summary.', examples=['Order delayed'])], description: Annotated[str | None, Field(description='What happened.', examples=['Expected on Monday'])] = None, orderId: Annotated[str | None, Field(description='Order UUID; its value helps to set the priority.', examples=['00000000-0000-0000-0000-000000000001'])] = None, customerId: Annotated[str | None, Field(description='Staff only: the customer the ticket is for.')] = None, priority: Annotated[str | None, Field(description='Suggested priority; the suite decides.', examples=['P2'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Open a customer support ticket with automatic SLA deadline calculation."""
    route = '/api/v1/tickets'
    return await invoke_tool(client, tool_name='create_ticket', kind='write', method='POST', route=route, json={'subject': subject, 'description': description, 'orderId': orderId, 'customerId': customerId, 'priority': priority}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='list_tickets', description='List support tickets optionally filtered by customer.', annotations=tool_annotations('read', True))
async def list_tickets(customerId: Annotated[str | None, Field(description='Filter by customer UUID or identifier.')] = None) -> Any:
    """List support tickets optionally filtered by customer."""
    route = '/api/v1/tickets'
    return await invoke_tool(client, tool_name='list_tickets', kind='read', method='GET', route=route, params={'customerId': customerId})


@mcp.tool(name='get_ticket', description='Fetch details and SLA status for a support ticket by UUID.', annotations=tool_annotations('read', True))
async def get_ticket(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Fetch details and SLA status for a support ticket by UUID."""
    route = client.path('/api/v1/tickets/{id}', id=id)
    return await invoke_tool(client, tool_name='get_ticket', kind='read', method='GET', route=route)


@mcp.tool(name='update_ticket_status', description='Update the status of an existing support ticket.', annotations=tool_annotations('write', True))
async def update_ticket_status(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], status: Annotated[str, Field(description='OPEN, IN_PROGRESS, RESOLVED or CLOSED.', examples=['RESOLVED'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Update the status of an existing support ticket."""
    route = client.path('/api/v1/tickets/{id}/status', id=id)
    return await invoke_tool(client, tool_name='update_ticket_status', kind='write', method='PATCH', route=route, json={'status': status}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
