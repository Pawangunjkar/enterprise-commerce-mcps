"""MCP server for general-ledger-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('general-ledger-service', client)


@mcp.tool(name='post_journal', description='Post a balanced double-entry accounting journal (dangerous; requires approval).', annotations=tool_annotations('danger', True))
async def post_journal(payload: Annotated[dict[str, Any], Field(description='Balanced double-entry journal JSON (refType, refId, entries).', examples=[{'refType': 'INVOICE', 'refId': 'INV-1', 'entries': []}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Post a balanced double-entry accounting journal (dangerous; requires approval)."""
    route = '/api/v1/ledger/journals'
    return await invoke_tool(client, tool_name='post_journal', kind='danger', method='POST', route=route, json=payload, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='list_journals', description='List posted accounting journals with optional date and reference filters.', annotations=tool_annotations('read', True))
async def list_journals(from_: Annotated[str | None, Field(description='Start date YYYY-MM-DD.', examples=['2026-01-01'])] = None, to: Annotated[str | None, Field(description='End date YYYY-MM-DD.', examples=['2026-12-31'])] = None, refType: Annotated[str | None, Field(description='Reference document type.', examples=['INVOICE'])] = None, refId: Annotated[str | None, Field(description='Reference document ID.', examples=['INV-1'])] = None) -> Any:
    """List posted accounting journals with optional date and reference filters."""
    route = '/api/v1/ledger/journals'
    return await invoke_tool(client, tool_name='list_journals', kind='read', method='GET', route=route, params={'from': from_, 'to': to, 'refType': refType, 'refId': refId})


@mcp.tool(name='trial_balance', description='Compute the double-entry ledger trial balance.', annotations=tool_annotations('read', True))
async def trial_balance(asOf: Annotated[str | None, Field(description='Balance cutoff date YYYY-MM-DD.', examples=['2026-12-31'])] = None) -> Any:
    """Compute the double-entry ledger trial balance."""
    route = '/api/v1/ledger/trial-balance'
    return await invoke_tool(client, tool_name='trial_balance', kind='read', method='GET', route=route, params={'asOf': asOf})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
