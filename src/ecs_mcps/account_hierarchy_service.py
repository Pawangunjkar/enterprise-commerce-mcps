"""MCP server for account-hierarchy-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('account-hierarchy-service', client, 'B2B organizational account hierarchy tree')


@mcp.tool(name='account_tree', description='Return the hierarchical B2B buyer account tree.', annotations=tool_annotations('read', True))
async def account_tree(root: Annotated[str | None, Field(description='Optional root B2B account UUID.', examples=['00000000-0000-0000-0000-000000000001'])] = None) -> Any:
    """Return the hierarchical B2B buyer account tree."""
    route = '/api/v1/accounts/tree'
    return await invoke_tool(client, tool_name='account_tree', kind='read', method='GET', route=route, params={'root': root})


@mcp.tool(name='create_account', description='Create a B2B organization node in the account hierarchy.', annotations=tool_annotations('write', False))
async def create_account(name: Annotated[str, Field(description='B2B legal entity name.', examples=['Example Retail'])], parentId: Annotated[str | None, Field(description='Optional parent B2B account UUID.')] = None, gstin: Annotated[str | None, Field(description='Optional 15-character GSTIN.', examples=['27ABCDE1234F1Z0'])] = None, accountTier: Annotated[str | None, Field(description='Account tier, for example STANDARD or GOLD.', examples=['GOLD'])] = None, creditLimitInr: Annotated[str | None, Field(description='Approved credit limit in INR decimal string.', examples=['500000.00'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Create a B2B organization node in the account hierarchy."""
    validate_money(creditLimitInr, 'creditLimitInr')
    route = '/api/v1/accounts'
    return await invoke_tool(client, tool_name='create_account', kind='write', method='POST', route=route, json={'name': name, 'parentId': parentId, 'gstin': gstin, 'accountTier': accountTier, 'creditLimitInr': creditLimitInr}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
