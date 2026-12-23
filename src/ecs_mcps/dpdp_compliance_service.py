"""MCP server for dpdp-compliance-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('dpdp-compliance-service', client)


@mcp.tool(name='record_consent', description='Record granted data-principal DPDP consent for a processing purpose.', annotations=tool_annotations('write', False))
async def record_consent(payload: Annotated[dict[str, Any], Field(description='Consent JSON with purpose (ORDER_FULFILMENT, MARKETING_SMS, MARKETING_WHATSAPP, ANALYTICS).', examples=[{'purpose': 'MARKETING_WHATSAPP'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Record granted data-principal DPDP consent for a processing purpose."""
    route = '/api/v1/dpdp/consent'
    return await invoke_tool(client, tool_name='record_consent', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='list_consents', description='List recorded DPDP consents for a data principal.', annotations=tool_annotations('read', True))
async def list_consents(principalId: Annotated[str | None, Field(description='Optional customer UUID (CRM_ADMIN).')] = None) -> Any:
    """List recorded DPDP consents for a data principal."""
    route = '/api/v1/dpdp/consent'
    return await invoke_tool(client, tool_name='list_consents', kind='read', method='GET', route=route, params={'principalId': principalId})


@mcp.tool(name='withdraw_consent', description='Withdraw DPDP consent for a processing purpose (dangerous; requires approval).', annotations=tool_annotations('danger', True))
async def withdraw_consent(purpose: Annotated[str, Field(description='Purpose code to withdraw.', examples=['MARKETING_WHATSAPP'])], principalId: Annotated[str | None, Field(description='Optional customer UUID (CRM_ADMIN).')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Withdraw DPDP consent for a processing purpose (dangerous; requires approval)."""
    route = client.path('/api/v1/dpdp/consent/{purpose}', purpose=purpose)
    return await invoke_tool(client, tool_name='withdraw_consent', kind='danger', method='DELETE', route=route, params={'principalId': principalId}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='create_dpdp_request', description='Submit a formal DPDP Act data-principal request (ACCESS, CORRECTION, ERASURE).', annotations=tool_annotations('write', False))
async def create_dpdp_request(requestType: Annotated[str, Field(description='Request type: ACCESS, CORRECTION, or ERASURE.', examples=['ACCESS'])], details: Annotated[str | None, Field(description='Request details.', examples=['Export my stored order records'])] = None, reason: Annotated[str | None, Field(description='Supporting reason.', examples=['DPDP rights request'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Submit a formal DPDP Act data-principal request (ACCESS, CORRECTION, ERASURE)."""
    route = '/api/v1/dpdp/requests'
    return await invoke_tool(client, tool_name='create_dpdp_request', kind='write', method='POST', route=route, json={'requestType': requestType, 'details': details, 'reason': reason}, idempotency_key=idempotency_key)


@mcp.tool(name='list_dpdp_requests', description='List all submitted DPDP Act data-principal requests.', annotations=tool_annotations('read', True))
async def list_dpdp_requests() -> Any:
    """List all submitted DPDP Act data-principal requests."""
    route = '/api/v1/dpdp/requests'
    return await invoke_tool(client, tool_name='list_dpdp_requests', kind='read', method='GET', route=route)


@mcp.tool(name='anonymize_customer', description='Permanently withdraw consents and anonymize customer PII (dangerous; requires approval).', annotations=tool_annotations('danger', False))
async def anonymize_customer(customerId: Annotated[str, Field(description='Customer identifier or UUID to anonymize.', examples=['00000000-0000-0000-0000-000000000001'])], reason: Annotated[str, Field(description='Mandatory legal/audit reason for erasure.', examples=['DPDP erasure request #42'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Permanently withdraw consents and anonymize customer PII (dangerous; requires approval)."""
    route = client.path('/api/v1/dpdp/anonymize/{customerId}', customerId=customerId)
    return await invoke_tool(client, tool_name='anonymize_customer', kind='danger', method='POST', route=route, params={'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
