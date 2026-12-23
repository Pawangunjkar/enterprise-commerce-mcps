"""MCP server for billing-admin-portal."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('billing-admin-portal', client)


@mcp.tool(name='compute_gst', description='Compute GST tax breakdown from Billing Admin Portal.', annotations=tool_annotations('read', True))
async def compute_gst(taxable: Annotated[str | None, Field(description='Taxable amount in INR decimal string.', examples=['1000.00'])] = None, inclusiveAmount: Annotated[str | None, Field(description='Tax-inclusive gross INR string.')] = None, slab: Annotated[int | None, Field(description='GST slab percentage.', examples=[18])] = None, originState: Annotated[str | None, Field(description='Seller 2-letter state code.', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='Buyer 2-letter state code.', examples=['MH'])] = None, hsn: Annotated[str | None, Field(description='Optional HSN code.', examples=['8517'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Compute GST tax breakdown from Billing Admin Portal."""
    validate_money(taxable, 'taxable')
    validate_money(inclusiveAmount, 'inclusiveAmount')
    route = '/api/v1/gst/compute'
    return await invoke_tool(client, tool_name='compute_gst', kind='read', method='POST', route=route, json={'taxable': taxable, 'inclusiveAmount': inclusiveAmount, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn}, idempotency_key=idempotency_key)


@mcp.tool(name='compute_tcs_194o', description='Compute Section 194-O tax withholding from Billing Admin Portal.', annotations=tool_annotations('read', True))
async def compute_tcs_194o(payload: Annotated[dict[str, Any], Field(description='JSON body with grossAmount decimal string.', examples=[{'grossAmount': '10000.00'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Compute Section 194-O tax withholding from Billing Admin Portal."""
    route = '/api/v1/tcs/194o'
    return await invoke_tool(client, tool_name='compute_tcs_194o', kind='read', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='post_journal', description='Post an accounting journal entry from Billing Admin Portal (dangerous; requires approval).', annotations=tool_annotations('danger', True))
async def post_journal(payload: Annotated[dict[str, Any], Field(description='Balanced double-entry journal JSON.', examples=[{'refType': 'INVOICE', 'refId': 'INV-1', 'entries': []}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Post an accounting journal entry from Billing Admin Portal (dangerous; requires approval)."""
    route = '/api/v1/ledger/journals'
    return await invoke_tool(client, tool_name='post_journal', kind='danger', method='POST', route=route, json=payload, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
