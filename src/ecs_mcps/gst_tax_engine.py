"""MCP server for gst-tax-engine."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('gst-tax-engine', client, 'Indian GST CGST/SGST vs IGST calculation and e-way bill checks')


@mcp.tool(name='compute_gst', description='Compute CGST/SGST or IGST tax split from taxable or inclusive INR amount.', annotations=tool_annotations('read', True))
async def compute_gst(taxable: Annotated[str | None, Field(description='Tax-exclusive taxable amount in INR decimal string.', examples=['1000.00'])] = None, inclusiveAmount: Annotated[str | None, Field(description='Tax-inclusive amount in INR decimal string.')] = None, slab: Annotated[int | None, Field(description='GST slab percentage (0, 5, 12, 18, 28).', examples=[18])] = None, originState: Annotated[str | None, Field(description='2-letter seller state code (e.g. HR, KA, TS).', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='2-letter buyer state code (e.g. MH, DL).', examples=['MH'])] = None, hsn: Annotated[str | None, Field(description='Optional HSN code used to derive slab.', examples=['8517'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Compute CGST/SGST or IGST tax split from taxable or inclusive INR amount."""
    validate_money(taxable, 'taxable')
    validate_money(inclusiveAmount, 'inclusiveAmount')
    route = '/api/v1/gst/compute'
    return await invoke_tool(client, tool_name='compute_gst', kind='read', method='POST', route=route, json={'taxable': taxable, 'inclusiveAmount': inclusiveAmount, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn}, idempotency_key=idempotency_key)


@mcp.tool(name='split_inclusive_gst', description='Back-calculate taxable value and GST components from a tax-inclusive gross total.', annotations=tool_annotations('read', True))
async def split_inclusive_gst(inclusiveAmount: Annotated[str | None, Field(description='Tax-inclusive gross INR amount.', examples=['1180.00'])] = None, slab: Annotated[int | None, Field(description='GST slab percentage.', examples=[18])] = None, originState: Annotated[str | None, Field(description='2-letter origin state code.', examples=['KA'])] = None, destState: Annotated[str | None, Field(description='2-letter destination state code.', examples=['KA'])] = None, hsn: Annotated[str | None, Field(description='Optional HSN code.', examples=['8517'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Back-calculate taxable value and GST components from a tax-inclusive gross total."""
    validate_money(inclusiveAmount, 'inclusiveAmount')
    route = '/api/v1/gst/split-inclusive'
    return await invoke_tool(client, tool_name='split_inclusive_gst', kind='read', method='POST', route=route, json={'inclusiveAmount': inclusiveAmount, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn}, idempotency_key=idempotency_key)


@mcp.tool(name='eway_bill', description='Determine whether an Indian GST e-way bill is required for the consignment.', annotations=tool_annotations('read', True))
async def eway_bill(consignmentValue: Annotated[str | None, Field(description='Tax-inclusive consignment value in INR decimal string.', examples=['55000.00'])] = None, taxable: Annotated[str | None, Field(description='Taxable value if consignmentValue omitted.')] = None, slab: Annotated[int | None, Field(description='GST slab percentage.', examples=[18])] = None, originState: Annotated[str | None, Field(description='2-letter origin state code.', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='2-letter destination state code.', examples=['MH'])] = None, hsn: Annotated[str | None, Field(description='Optional HSN code.', examples=['8517'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Determine whether an Indian GST e-way bill is required for the consignment."""
    validate_money(consignmentValue, 'consignmentValue')
    validate_money(taxable, 'taxable')
    route = '/api/v1/gst/eway-bill'
    return await invoke_tool(client, tool_name='eway_bill', kind='read', method='POST', route=route, json={'consignmentValue': consignmentValue, 'taxable': taxable, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn}, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
