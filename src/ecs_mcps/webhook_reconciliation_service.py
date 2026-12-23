"""MCP server for webhook-reconciliation-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('webhook-reconciliation-service', client)


@mcp.tool(name='ingest_webhook', description='Forward a signed provider webhook callback to reconciliation.', annotations=tool_annotations('write', True))
async def ingest_webhook(provider: Annotated[str, Field(description='Payment provider identifier (razorpay, phonepe).', examples=['razorpay'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Forward a signed provider webhook callback to reconciliation."""
    route = client.path('/api/v1/payments/webhooks/{provider}', provider=provider)
    return await invoke_tool(client, tool_name='ingest_webhook', kind='write', method='POST', route=route, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
