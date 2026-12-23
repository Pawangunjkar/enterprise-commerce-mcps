"""MCP server for tcs-tds-compliance-engine."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('tcs-tds-compliance-engine', client, 'Section 194-O TDS and GST Section 52 TCS tax computations')


@mcp.tool(name='compute_tcs_194o', description='Deprecated alias of compute_tds_194o.', annotations=tool_annotations('read', True))
async def compute_tcs_194o(gmv: Annotated[str, Field(description='Gross sales value of the seller in INR.', examples=['10000.00'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Deprecated alias of compute_tds_194o."""
    validate_money(gmv, 'gmv')
    route = '/api/v1/tcs/194o'
    return await invoke_tool(client, tool_name='compute_tcs_194o', kind='read', method='POST', route=route, json={'gmv': gmv}, idempotency_key=idempotency_key)


@mcp.tool(name='compute_tds_194o', description='Calculate income-tax TDS under section 194-O at the configured rate.', annotations=tool_annotations('read', True))
async def compute_tds_194o(gmv: Annotated[str, Field(description='Gross sales value of the seller in INR.', examples=['10000.00'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Calculate income-tax TDS under section 194-O at the configured rate."""
    validate_money(gmv, 'gmv')
    route = '/api/v1/tds/194o'
    return await invoke_tool(client, tool_name='compute_tds_194o', kind='read', method='POST', route=route, json={'gmv': gmv}, idempotency_key=idempotency_key)


@mcp.tool(name='compute_gst_tcs_section52', description='Calculate GST TCS under section 52 at the configured rate, split CGST/SGST or IGST.', annotations=tool_annotations('read', True))
async def compute_gst_tcs_section52(netTaxableValue: Annotated[str, Field(description='Net taxable supplies in INR.', examples=['10000.00'])], originState: Annotated[str | None, Field(description='2-letter seller state code.', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='2-letter buyer state code.', examples=['MH'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Calculate GST TCS under section 52 at the configured rate, split CGST/SGST or IGST."""
    validate_money(netTaxableValue, 'netTaxableValue')
    route = '/api/v1/tcs/gst-section52'
    return await invoke_tool(client, tool_name='compute_gst_tcs_section52', kind='read', method='POST', route=route, json={'netTaxableValue': netTaxableValue, 'originState': originState, 'destState': destState}, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
