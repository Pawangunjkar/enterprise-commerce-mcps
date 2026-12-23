"""MCP server for kafka-dlq-manager."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('kafka-dlq-manager', client, 'Dead-letter queue inspection, replay, and discard operations')


@mcp.tool(name='list_dlq', description='List captured Kafka dead-letter records for inspection and triage.', annotations=tool_annotations('read', True))
async def list_dlq(topic: Annotated[str | None, Field(description='Filter by original Kafka topic name.', examples=['oms.order-placed'])] = None, status: Annotated[str | None, Field(description='Filter by DLQ status (OPEN, REPLAYED, DISCARDED, REPLAY_FAILED).', examples=['OPEN'])] = None, from_: Annotated[str | None, Field(description='ISO-8601 start timestamp filter.', examples=['2026-01-01T00:00:00Z'])] = None, to: Annotated[str | None, Field(description='ISO-8601 end timestamp filter.', examples=['2026-12-31T23:59:59Z'])] = None, page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
    """List captured Kafka dead-letter records for inspection and triage."""
    route = '/api/v1/dlq'
    return await invoke_tool(client, tool_name='list_dlq', kind='read', method='GET', route=route, params={'topic': topic, 'status': status, 'from': from_, 'to': to, 'page': page, 'size': size})


@mcp.tool(name='replay', description='Replay a dead-letter Kafka record back to its original topic (requires approval).', annotations=tool_annotations('danger', True))
async def replay(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Replay a dead-letter Kafka record back to its original topic (requires approval)."""
    route = client.path('/api/v1/dlq/{id}/replay', id=id)
    return await invoke_tool(client, tool_name='replay', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='replay_dlq_batch', description='Replay a batch of dead-letter Kafka records (requires approval).', annotations=tool_annotations('danger', False))
async def replay_dlq_batch(ids: Annotated[list[str], Field(description='List of DLQ UUIDs to replay (max 100).', examples=[['00000000-0000-0000-0000-000000000001']])], topic: Annotated[str | None, Field(description='Optional topic filter to verify matched records.', examples=['oms.order-placed'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Replay a batch of dead-letter Kafka records (requires approval)."""
    route = '/api/v1/dlq/replay-batch'
    return await invoke_tool(client, tool_name='replay_dlq_batch', kind='danger', method='POST', route=route, json={'ids': ids, 'topic': topic}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='discard_dlq', description='Permanently mark a dead-letter Kafka record as discarded (requires approval).', annotations=tool_annotations('danger', False))
async def discard_dlq(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], reason: Annotated[str, Field(description='Non-blank operational reason for discarding the DLQ record.', examples=['Duplicate test message'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Permanently mark a dead-letter Kafka record as discarded (requires approval)."""
    route = client.path('/api/v1/dlq/{id}/discard', id=id)
    return await invoke_tool(client, tool_name='discard_dlq', kind='danger', method='POST', route=route, json={'reason': reason}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
