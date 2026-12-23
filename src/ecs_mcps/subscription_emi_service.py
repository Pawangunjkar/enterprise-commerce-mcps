"""MCP server for subscription-emi-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('subscription-emi-service', client, 'Reducing-balance and no-cost EMI affordability quotes')


@mcp.tool(name='emi_quote', description='Calculate monthly EMI, interest, and total payable for a tenure.', annotations=tool_annotations('read', True))
async def emi_quote(principal: Annotated[str, Field(description='Loan principal in INR decimal string.', examples=['24999.00'])], months: Annotated[int, Field(description='Tenure in months (e.g. 3, 6, 9, 12).', examples=[6])], noCostOffer: Annotated[bool | None, Field(description='Whether a merchant-funded no-cost offer applies.', examples=[False])] = None) -> Any:
    """Calculate monthly EMI, interest, and total payable for a tenure."""
    validate_money(principal, 'principal')
    route = '/api/v1/emi/quote'
    return await invoke_tool(client, tool_name='emi_quote', kind='read', method='GET', route=route, params={'principal': principal, 'months': months, 'noCostOffer': noCostOffer})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
