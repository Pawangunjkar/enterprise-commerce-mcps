"""MCP server for invoice-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('invoice-service', client, 'GST tax invoice issuance and OpenPDF rendering')


@mcp.tool(name='issue_invoice', description='Issue the GST invoice of an order (SERVICE role; dispatch_order does this itself).', annotations=tool_annotations('danger', True))
async def issue_invoice(orderId: Annotated[str, Field(description='Order UUID.', examples=['00000000-0000-0000-0000-000000000001'])], orderNumber: Annotated[str | None, Field(description='Human order number.', examples=['ECS-2026-0001'])] = None, sellerGstin: Annotated[str | None, Field(description='15-char seller GSTIN.', examples=['27ABCDE1234F1Z0'])] = None, buyerGstin: Annotated[str | None, Field(description='Optional 15-char buyer B2B GSTIN.')] = None, placeOfSupply: Annotated[str | None, Field(description='2-letter state code of supply.', examples=['MH'])] = None, taxable: Annotated[str | None, Field(description='Total taxable INR amount for single-line invoice.', examples=['1000.00'])] = None, slab: Annotated[int | None, Field(description='GST slab percentage.', examples=[18])] = None, originState: Annotated[str | None, Field(description='Seller 2-letter state code.', examples=['HR'])] = None, destState: Annotated[str | None, Field(description='Buyer 2-letter state code.', examples=['MH'])] = None, hsn: Annotated[str | None, Field(description='HSN code for a single-line invoice.', examples=['8517'])] = None, lines: Annotated[list[dict[str, Any]] | None, Field(description='Lines as {sku, hsn, qty, unitGross, slab}.')] = None, customerId: Annotated[str | None, Field(description='Buyer who may read the invoice.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Issue the GST invoice of an order (SERVICE role; dispatch_order does this itself)."""
    validate_money(taxable, 'taxable')
    route = '/api/v1/invoices'
    return await invoke_tool(client, tool_name='issue_invoice', kind='danger', method='POST', route=route, json={'orderId': orderId, 'orderNumber': orderNumber, 'sellerGstin': sellerGstin, 'buyerGstin': buyerGstin, 'placeOfSupply': placeOfSupply, 'taxable': taxable, 'slab': slab, 'originState': originState, 'destState': destState, 'hsn': hsn, 'lines': lines, 'customerId': customerId}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='list_invoices', description='List issued GST invoices, newest first (BILLING_ADMIN).', annotations=tool_annotations('read', True))
async def list_invoices(page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
    """List issued GST invoices, newest first (BILLING_ADMIN)."""
    route = '/api/v1/invoices'
    return await invoke_tool(client, tool_name='list_invoices', kind='read', method='GET', route=route, params={'page': page, 'size': size})


@mcp.tool(name='get_invoice', description='Fetch GST invoice view and itemized tax totals by UUID.', annotations=tool_annotations('read', True))
async def get_invoice(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Fetch GST invoice view and itemized tax totals by UUID."""
    route = client.path('/api/v1/invoices/{id}', id=id)
    return await invoke_tool(client, tool_name='get_invoice', kind='read', method='GET', route=route)


@mcp.tool(name='get_invoice_pdf', description='Check that the PDF of an invoice can be produced; returns its type and size, not the file.', annotations=tool_annotations('read', True))
async def get_invoice_pdf(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Check that the PDF of an invoice can be produced; returns its type and size, not the file."""
    route = client.path('/api/v1/invoices/{id}/pdf', id=id)
    return await invoke_tool(client, tool_name='get_invoice_pdf', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
