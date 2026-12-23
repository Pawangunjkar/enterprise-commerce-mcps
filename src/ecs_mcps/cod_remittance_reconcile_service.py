"""MCP server for cod-remittance-reconcile-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('cod-remittance-reconcile-service', client)


@mcp.tool(name='match_cod', description='Reconcile courier-collected COD cash against bank settlement.', annotations=tool_annotations('read', True))
async def match_cod(awb: Annotated[str, Field(description='Courier Air Waybill number.', examples=['LAB-123456'])], carrierAmount: Annotated[str, Field(description='COD amount reported collected by courier in INR.', examples=['2499.00'])], bankAmount: Annotated[str, Field(description='Bank settlement amount in INR.', examples=['2499.00'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Reconcile courier-collected COD cash against bank settlement."""
    validate_money(carrierAmount, 'carrierAmount')
    validate_money(bankAmount, 'bankAmount')
    route = '/api/v1/cod/match'
    return await invoke_tool(client, tool_name='match_cod', kind='read', method='POST', route=route, json={'awb': awb, 'carrierAmount': carrierAmount, 'bankAmount': bankAmount}, idempotency_key=idempotency_key)


@mcp.tool(name='list_unmatched_cod', description='List COD reconciliations with mismatched carrier vs bank settlement amounts.', annotations=tool_annotations('read', True))
async def list_unmatched_cod() -> Any:
    """List COD reconciliations with mismatched carrier vs bank settlement amounts."""
    route = '/api/v1/cod/unmatched'
    return await invoke_tool(client, tool_name='list_unmatched_cod', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
