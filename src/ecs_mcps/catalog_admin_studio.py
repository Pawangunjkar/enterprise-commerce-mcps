"""MCP server for catalog-admin-studio."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('catalog-admin-studio', client, 'Catalog studio operator tools via gateway')


@mcp.tool(name='list_products', description='Browse catalog products in Catalog Admin Studio.', annotations=tool_annotations('read', True))
async def list_products(page: Annotated[int | None, Field(description='Zero-based page index.', examples=[0])] = None, size: Annotated[int | None, Field(description='Number of records per page.', examples=[20])] = None) -> Any:
    """Browse catalog products in Catalog Admin Studio."""
    route = '/api/v1/products'
    return await invoke_tool(client, tool_name='list_products', kind='read', method='GET', route=route, params={'page': page, 'size': size})


@mcp.tool(name='ingest_imei', description='Register an electronics IMEI/serial from Catalog Admin Studio.', annotations=tool_annotations('write', False))
async def ingest_imei(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], imei1: Annotated[str, Field(description='Primary 15-digit IMEI.', examples=['356938035643809'])], imei2: Annotated[str | None, Field(description='Optional dual-SIM IMEI.')] = None, serial: Annotated[str | None, Field(description='Optional device serial.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Register an electronics IMEI/serial from Catalog Admin Studio."""
    route = '/api/v1/imei/ingest'
    return await invoke_tool(client, tool_name='ingest_imei', kind='write', method='POST', route=route, json={'sku': sku, 'imei1': imei1, 'imei2': imei2, 'serial': serial}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='time_travel', description='Preview active catalog and offers at a point in time.', annotations=tool_annotations('read', True))
async def time_travel(asOf: Annotated[str, Field(description='ISO-8601 timestamp to preview.', examples=['2026-06-15T12:00:00Z'])]) -> Any:
    """Preview active catalog and offers at a point in time."""
    route = '/api/v1/catalog/time-travel'
    return await invoke_tool(client, tool_name='time_travel', kind='read', method='GET', route=route, params={'asOf': asOf})


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
