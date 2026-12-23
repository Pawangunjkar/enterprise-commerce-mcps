"""MCP server for webhook-reconciliation-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('webhook-reconciliation-service', client, 'Signed payment gateway webhook verification and ingestion')


@mcp.tool(name='ingest_webhook', description='Deliver a provider callback again, for example one that was missed. The suite checks the signature.', annotations=tool_annotations('danger', True))
async def ingest_webhook(provider: Annotated[str, Field(description='razorpay or phonepe.', examples=['razorpay'])], rawBody: Annotated[str, Field(description='The callback body exactly as the provider sent it; the signature covers every byte.', examples=['{"event":"payment.captured"}'])], signature: Annotated[str, Field(description='Value of X-Razorpay-Signature or X-VERIFY.', examples=['3f1c...'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Deliver a provider callback again, for example one that was missed. The suite checks the signature."""
    header = 'X-VERIFY' if provider.lower() == 'phonepe' else 'X-Razorpay-Signature'
    route = client.path('/api/v1/payments/webhooks/{provider}', provider=provider)
    return await invoke_tool(client, tool_name='ingest_webhook', kind='danger', method='POST', route=route, idempotency_key=idempotency_key, confirm=confirm, content=rawBody, headers={header: signature})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
