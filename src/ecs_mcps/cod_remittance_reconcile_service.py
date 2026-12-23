"""MCP server for cod-remittance-reconcile-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('cod-remittance-reconcile-service', client, 'Cash-on-Delivery carrier remittance matching')


@mcp.tool(name='match_cod', description='Compare the cash a courier collected with the bank credit, and store the result.', annotations=tool_annotations('write', False))
async def match_cod(awb: Annotated[str, Field(description='Courier Air Waybill number.', examples=['LAB-123456'])], carrierAmount: Annotated[str, Field(description='COD amount reported collected by courier in INR.', examples=['2499.00'])], bankAmount: Annotated[str, Field(description='Bank settlement amount in INR.', examples=['2499.00'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Compare the cash a courier collected with the bank credit, and store the result."""
    validate_money(carrierAmount, 'carrierAmount')
    validate_money(bankAmount, 'bankAmount')
    route = '/api/v1/cod/match'
    return await invoke_tool(client, tool_name='match_cod', kind='write', method='POST', route=route, json={'awb': awb, 'carrierAmount': carrierAmount, 'bankAmount': bankAmount}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='list_unmatched_cod', description='List COD reconciliations with mismatched carrier vs bank settlement amounts.', annotations=tool_annotations('read', True))
async def list_unmatched_cod() -> Any:
    """List COD reconciliations with mismatched carrier vs bank settlement amounts."""
    route = '/api/v1/cod/unmatched'
    return await invoke_tool(client, tool_name='list_unmatched_cod', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
