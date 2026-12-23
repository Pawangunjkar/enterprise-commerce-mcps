"""MCP server for crm-admin-portal."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('crm-admin-portal', client)


@mcp.tool(name='otp_start', description='Start customer mobile OTP verification from CRM Admin Portal.', annotations=tool_annotations('write', False))
async def otp_start(mobile: Annotated[str, Field(description='10-digit Indian mobile number.', examples=['9000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Start customer mobile OTP verification from CRM Admin Portal."""
    route = '/api/v1/customers/otp/start'
    return await invoke_tool(client, tool_name='otp_start', kind='write', method='POST', route=route, json={'mobile': mobile}, idempotency_key=idempotency_key)


@mcp.tool(name='create_ticket', description='Open a customer support ticket from CRM Admin Portal.', annotations=tool_annotations('write', False))
async def create_ticket(payload: Annotated[dict[str, Any], Field(description='Support ticket JSON payload.', examples=[{'subject': 'Delivery query'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Open a customer support ticket from CRM Admin Portal."""
    route = '/api/v1/tickets'
    return await invoke_tool(client, tool_name='create_ticket', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='account_tree', description='Inspect the B2B account hierarchy tree from CRM Admin Portal.', annotations=tool_annotations('read', True))
async def account_tree(root: Annotated[str | None, Field(description='Optional root B2B account UUID.')] = None) -> Any:
    """Inspect the B2B account hierarchy tree from CRM Admin Portal."""
    route = '/api/v1/accounts/tree'
    return await invoke_tool(client, tool_name='account_tree', kind='read', method='GET', route=route, params={'root': root})


@mcp.tool(name='record_consent', description='Record DPDP data-principal consent from CRM Admin Portal.', annotations=tool_annotations('write', False))
async def record_consent(payload: Annotated[dict[str, Any], Field(description='DPDP consent JSON payload.', examples=[{'purpose': 'MARKETING_WHATSAPP'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Record DPDP data-principal consent from CRM Admin Portal."""
    route = '/api/v1/dpdp/consent'
    return await invoke_tool(client, tool_name='record_consent', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
