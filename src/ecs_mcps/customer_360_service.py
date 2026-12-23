"""MCP server for customer-360-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('customer-360-service', client, 'Customer mobile OTP, encrypted KYC profile, and PII lookup')


@mcp.tool(name='otp_start', description='Generate and send a 6-digit login/verification OTP (rate limited).', annotations=tool_annotations('write', False))
async def otp_start(mobile: Annotated[str, Field(description='10-digit Indian mobile number.', examples=['9000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Generate and send a 6-digit login/verification OTP (rate limited)."""
    route = '/api/v1/customers/otp/start'
    return await invoke_tool(client, tool_name='otp_start', kind='write', method='POST', route=route, json={'mobile': mobile}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='otp_verify', description='Verify a mobile OTP challenge and create or fetch customer identity.', annotations=tool_annotations('write', False))
async def otp_verify(mobile: Annotated[str, Field(description='10-digit Indian mobile number.', examples=['9000000001'])], otp: Annotated[str, Field(description='6-digit OTP code supplied by the customer.', examples=['000000'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Verify a mobile OTP challenge and create or fetch customer identity."""
    route = '/api/v1/customers/otp/verify'
    return await invoke_tool(client, tool_name='otp_verify', kind='write', method='POST', route=route, json={'mobile': mobile, 'otp': otp}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='upsert_profile', description='Update customer KYC profile including PAN and GSTIN (requires approval).', annotations=tool_annotations('danger', True))
async def upsert_profile(mobile: Annotated[str, Field(description='Customer UUID or 10-digit mobile identifier.', examples=['9000000001'])], pan: Annotated[str | None, Field(description='10-character Indian PAN.', examples=['ABCDE1234F'])] = None, gstin: Annotated[str | None, Field(description='15-character Indian GSTIN matching PAN.', examples=['27ABCDE1234F1Z0'])] = None, name: Annotated[str | None, Field(description='Customer full name.', examples=['Asha Rao'])] = None, email: Annotated[str | None, Field(description='Customer email address.', examples=['asha@example.com'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Update customer KYC profile including PAN and GSTIN (requires approval)."""
    route = client.path('/api/v1/customers/{mobile}', mobile=mobile)
    return await invoke_tool(client, tool_name='upsert_profile', kind='danger', method='PUT', route=route, json={'pan': pan, 'gstin': gstin, 'name': name, 'email': email}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_profile', description='Fetch the masked profile of a customer. Prefer customer_id; mobile is deprecated because it ends up in access logs.', annotations=tool_annotations('read', True))
async def get_profile(customer_id: Annotated[str | None, Field(description='Preferred customer UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])] = None, mobile: Annotated[str | None, Field(description='Deprecated alias for customer_id (10-digit mobile).', examples=['9000000001'])] = None) -> Any:
    """Fetch the masked profile of a customer. Prefer customer_id; mobile is deprecated because it ends up in access logs."""
    target = customer_id if customer_id is not None else mobile
    if target is None or not str(target).strip():
        raise ValueError("Missing required 'customer_id' argument")
    route = client.path("/api/v1/customers/{mobile}", mobile=target)
    return await invoke_tool(client, tool_name='get_profile', kind='read', method='GET', route=route, json={'customer_id': customer_id})


@mcp.tool(name='get_my_profile', description="Fetch the authenticated caller's own masked customer profile.", annotations=tool_annotations('read', True))
async def get_my_profile() -> Any:
    """Fetch the authenticated caller's own masked customer profile."""
    route = '/api/v1/customers/me'
    return await invoke_tool(client, tool_name='get_my_profile', kind='read', method='GET', route=route)


@mcp.tool(name='get_tax_ids', description='Show masked tax ids, or with reveal=true and a reason the full ones (CRM_ADMIN; written to the audit trail).', annotations=tool_annotations('danger', False))
async def get_tax_ids(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], reveal: Annotated[bool | None, Field(description='Reveal unmasked PAN/GSTIN (CRM_ADMIN with audit reason).', examples=[False])] = None, reason: Annotated[str | None, Field(description='Audit reason for the action.', examples=['Customer request'])] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Show masked tax ids, or with reveal=true and a reason the full ones (CRM_ADMIN; written to the audit trail)."""
    route = client.path('/api/v1/customers/{id}/tax-ids', id=id)
    return await invoke_tool(client, tool_name='get_tax_ids', kind='danger', method='GET', route=route, params={'reveal': reveal, 'reason': reason}, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
