"""MCP server for billing-admin-portal."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('billing-admin-portal', client, 'Finance and billing portal tools via gateway')


@mcp.tool(name='compute_gst', description='Compute GST tax breakdown from Billing Admin Portal.', annotations=tool_annotations('read', True))
async def compute_gst(taxable: Annotated[str | None, Field(description='Taxable amount in INR decimal string.', examples=['1000.00'])] = None, inclusiveAmount: Annotated[str | None, Field(description='Tax-inclusive gross INR string.')] = None, slab: Annotated[int | None, Field(description='GST slab percentage.', examples=[18])] = None, originState: Annotated[str | None, Field(description='Seller 2-letter state code.', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='Buyer 2-letter state code.', examples=['MH'])] = None, hsn: Annotated[str | None, Field(description='Optional HSN code.', examples=['8517'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Compute GST tax breakdown from Billing Admin Portal."""
    validate_money(taxable, 'taxable')
    validate_money(inclusiveAmount, 'inclusiveAmount')
    route = '/api/v1/gst/compute'
    return await invoke_tool(client, tool_name='compute_gst', kind='read', method='POST', route=route, json={'taxable': taxable, 'inclusiveAmount': inclusiveAmount, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn}, idempotency_key=idempotency_key)


@mcp.tool(name='compute_tcs_194o', description='Compute Section 194-O tax withholding from Billing Admin Portal.', annotations=tool_annotations('read', True))
async def compute_tcs_194o(gmv: Annotated[str, Field(description='Gross sales value of the seller in INR.', examples=['10000.00'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Compute Section 194-O tax withholding from Billing Admin Portal."""
    validate_money(gmv, 'gmv')
    route = '/api/v1/tcs/194o'
    return await invoke_tool(client, tool_name='compute_tcs_194o', kind='read', method='POST', route=route, json={'gmv': gmv}, idempotency_key=idempotency_key)


@mcp.tool(name='post_journal', description='Post an accounting journal entry from Billing Admin Portal (requires approval).', annotations=tool_annotations('danger', True))
async def post_journal(entries: Annotated[list[dict[str, Any]], Field(description='Lines as {account, dc, amount}; dc is D or C, and debits must equal credits.', examples=[[{'account': 'BANK', 'dc': 'D', 'amount': '100.00'}, {'account': 'GATEWAY_CLEARING', 'dc': 'C', 'amount': '100.00'}]])], refType: Annotated[str | None, Field(description='Kind of source document.', examples=['MANUAL'])] = None, refId: Annotated[str | None, Field(description='Source document id.', examples=['ADJ-1'])] = None, narration: Annotated[str | None, Field(description='Why the entry is made.', examples=['Gateway settlement'])] = None, journalDate: Annotated[str | None, Field(description='Date as YYYY-MM-DD; default today.', examples=['2026-04-30'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Post an accounting journal entry from Billing Admin Portal (requires approval)."""
    route = '/api/v1/ledger/journals'
    return await invoke_tool(client, tool_name='post_journal', kind='danger', method='POST', route=route, json={'entries': entries, 'refType': refType, 'refId': refId, 'narration': narration, 'journalDate': journalDate}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
