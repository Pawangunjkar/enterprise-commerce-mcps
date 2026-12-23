"""MCP server for tcs-tds-compliance-engine."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('tcs-tds-compliance-engine', client)


@mcp.tool(name='compute_tcs_194o', description='Deprecated alias for Section 194-O withholding tax calculation.', annotations=tool_annotations('read', True))
async def compute_tcs_194o(payload: Annotated[dict[str, Any], Field(description='JSON body with grossAmount or taxableAmount decimal string.', examples=[{'grossAmount': '10000.00'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Deprecated alias for Section 194-O withholding tax calculation."""
    route = '/api/v1/tcs/194o'
    return await invoke_tool(client, tool_name='compute_tcs_194o', kind='read', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='compute_tds_194o', description='Calculate Section 194-O TDS withholding (0.1% / 5% without PAN).', annotations=tool_annotations('read', True))
async def compute_tds_194o(payload: Annotated[dict[str, Any], Field(description='JSON body with grossAmount and sellerPanPresent.', examples=[{'grossAmount': '10000.00'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Calculate Section 194-O TDS withholding (0.1% / 5% without PAN)."""
    route = '/api/v1/tds/194o'
    return await invoke_tool(client, tool_name='compute_tds_194o', kind='read', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='compute_gst_tcs_section52', description='Calculate GST Section 52 e-commerce operator TCS (0.5% CGST+SGST / IGST).', annotations=tool_annotations('read', True))
async def compute_gst_tcs_section52(payload: Annotated[dict[str, Any], Field(description='JSON body with netTaxableSupplies and origin/dest state.', examples=[{'netTaxableSupplies': '10000.00'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Calculate GST Section 52 e-commerce operator TCS (0.5% CGST+SGST / IGST)."""
    route = '/api/v1/tcs/gst-section52'
    return await invoke_tool(client, tool_name='compute_gst_tcs_section52', kind='read', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
