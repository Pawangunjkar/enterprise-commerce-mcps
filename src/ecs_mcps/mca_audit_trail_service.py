"""MCP server for mca-audit-trail-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('mca-audit-trail-service', client, 'MCA tamper-evident hash-chained audit trail')


@mcp.tool(name='append_audit', description='Append an immutable hash-chained record to the MCA audit log.', annotations=tool_annotations('write', False))
async def append_audit(action: Annotated[str, Field(description='Audit action verb (e.g. UPDATE_PRICE, REPLAY).', examples=['UPDATE_PRICE'])], resourceType: Annotated[str, Field(description='Resource category name.', examples=['PRODUCT'])], resourceId: Annotated[str, Field(description='Identifier of the audited resource.', examples=['SKU-1001'])], actor: Annotated[str | None, Field(description='Optional actor hint (overridden by verified JWT outside lab).', examples=['admin-1'])] = None, payload: Annotated[dict[str, Any] | None, Field(description='Optional JSON metadata payload for the audit entry.', examples=[{'field': 'listPriceInr'}])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Append an immutable hash-chained record to the MCA audit log."""
    route = '/api/v1/audit'
    return await invoke_tool(client, tool_name='append_audit', kind='write', method='POST', route=route, json={'action': action, 'resourceType': resourceType, 'resourceId': resourceId, 'actor': actor, 'payload': payload}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='list_audit', description='Query audit trail entries with optional resource, actor, and date filters.', annotations=tool_annotations('read', True))
async def list_audit(resourceType: Annotated[str | None, Field(description='Filter by resource type.', examples=['ORDER'])] = None, resourceId: Annotated[str | None, Field(description='Filter by resource ID.', examples=['ord-1'])] = None, actor: Annotated[str | None, Field(description='Filter by actor identity.', examples=['admin-1'])] = None, from_: Annotated[str | None, Field(description='ISO-8601 start timestamp.', examples=['2026-01-01T00:00:00Z'])] = None, to: Annotated[str | None, Field(description='ISO-8601 end timestamp.', examples=['2026-12-31T23:59:59Z'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
    """Query audit trail entries with optional resource, actor, and date filters."""
    route = '/api/v1/audit'
    return await invoke_tool(client, tool_name='list_audit', kind='read', method='GET', route=route, params={'resourceType': resourceType, 'resourceId': resourceId, 'actor': actor, 'from': from_, 'to': to, 'page': page, 'size': size})


@mcp.tool(name='verify_audit_chain', description='Verify SHA-256 hash-chain integrity across the tenant audit ledger.', annotations=tool_annotations('read', True))
async def verify_audit_chain(from_: Annotated[str | None, Field(description='ISO-8601 start timestamp.', examples=['2026-01-01T00:00:00Z'])] = None, to: Annotated[str | None, Field(description='ISO-8601 end timestamp.', examples=['2026-12-31T23:59:59Z'])] = None) -> Any:
    """Verify SHA-256 hash-chain integrity across the tenant audit ledger."""
    route = '/api/v1/audit/verify'
    return await invoke_tool(client, tool_name='verify_audit_chain', kind='read', method='GET', route=route, params={'from': from_, 'to': to})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
