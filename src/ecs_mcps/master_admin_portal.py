"""MCP server for master-admin-portal."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('master-admin-portal', client, 'Super-admin DLQ and audit portal via gateway')


@mcp.tool(name='list_dlq', description='List Kafka dead-letter queue entries from the super-admin console.', annotations=tool_annotations('read', True))
async def list_dlq(status: Annotated[str | None, Field(description='Filter DLQ status.', examples=['OPEN'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
    """List Kafka dead-letter queue entries from the super-admin console."""
    route = '/api/v1/dlq'
    return await invoke_tool(client, tool_name='list_dlq', kind='read', method='GET', route=route, params={'status': status, 'page': page, 'size': size})


@mcp.tool(name='replay_dlq', description='Replay a dead-letter Kafka record from the super-admin console (requires approval).', annotations=tool_annotations('danger', True))
async def replay_dlq(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Replay a dead-letter Kafka record from the super-admin console (requires approval)."""
    route = client.path('/api/v1/dlq/{id}/replay', id=id)
    return await invoke_tool(client, tool_name='replay_dlq', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='list_audit', description='List MCA audit trail entries from the super-admin console.', annotations=tool_annotations('read', True))
async def list_audit(resourceType: Annotated[str | None, Field(description='Filter by audited resource type.', examples=['ORDER'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
    """List MCA audit trail entries from the super-admin console."""
    route = '/api/v1/audit'
    return await invoke_tool(client, tool_name='list_audit', kind='read', method='GET', route=route, params={'resourceType': resourceType, 'page': page, 'size': size})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
