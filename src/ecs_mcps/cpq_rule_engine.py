"""MCP server for cpq-rule-engine."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('cpq-rule-engine', client, 'Configure-price-quote compatibility rules and evaluation')


@mcp.tool(name='evaluate_cpq', description='Evaluate CPQ compatibility rules for a parent SKU and selected options.', annotations=tool_annotations('read', True))
async def evaluate_cpq(parentSku: Annotated[str, Field(description='Parent configurable product SKU.', examples=['SKU-LAPTOP-1'])], selected: Annotated[list[str] | None, Field(description='Selected child option SKUs.', examples=[['RAM-32G', 'SSD-1TB']])] = None, rules: Annotated[list[dict[str, Any]] | None, Field(description='Lab-only inline compatibility rules.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Evaluate CPQ compatibility rules for a parent SKU and selected options."""
    route = '/api/v1/catalog/cpq/evaluate'
    return await invoke_tool(client, tool_name='evaluate_cpq', kind='read', method='POST', route=route, json={'parentSku': parentSku, 'selected': selected, 'rules': rules}, idempotency_key=idempotency_key)


@mcp.tool(name='upsert_cpq_rules', description='Store ALLOW or EXCLUDE compatibility rules for a parent SKU.', annotations=tool_annotations('write', False))
async def upsert_cpq_rules(parentSku: Annotated[str, Field(description='Parent configurable SKU.', examples=['SKU-LAPTOP-1'])], rules: Annotated[list[dict[str, Any]], Field(description='Compatibility rule entries (ALLOW/EXCLUDE).', examples=[[{'childSku': 'RAM-32G', 'ruleType': 'ALLOW'}]])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Store ALLOW or EXCLUDE compatibility rules for a parent SKU."""
    route = '/api/v1/catalog/cpq/rules'
    return await invoke_tool(client, tool_name='upsert_cpq_rules', kind='write', method='POST', route=route, json={'parentSku': parentSku, 'rules': rules}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_cpq_rules', description='List configured CPQ compatibility rules for a parent SKU.', annotations=tool_annotations('read', True))
async def get_cpq_rules(parentSku: Annotated[str, Field(description='Parent configurable SKU.', examples=['SKU-LAPTOP-1'])]) -> Any:
    """List configured CPQ compatibility rules for a parent SKU."""
    route = client.path('/api/v1/catalog/cpq/rules/{parentSku}', parentSku=parentSku)
    return await invoke_tool(client, tool_name='get_cpq_rules', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
