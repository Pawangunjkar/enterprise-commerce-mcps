"""MCP server for serial-imei-tracking-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('serial-imei-tracking-service', client, 'Luhn-validated device IMEI and serial tracking')


@mcp.tool(name='ingest_imei', description="Register an electronics unit's IMEI and serial number against a SKU.", annotations=tool_annotations('write', False))
async def ingest_imei(sku: Annotated[str, Field(description='Unique catalog SKU code.', examples=['SKU-PHONE-001'])], imei1: Annotated[str, Field(description='Primary 15-digit Luhn-valid IMEI.', examples=['356938035643809'])], imei2: Annotated[str | None, Field(description='Optional secondary dual-SIM IMEI.', examples=['356938035643817'])] = None, serial: Annotated[str | None, Field(description='Manufacturer hardware serial number.', examples=['SN-0001'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Register an electronics unit's IMEI and serial number against a SKU."""
    route = '/api/v1/imei/ingest'
    return await invoke_tool(client, tool_name='ingest_imei', kind='write', method='POST', route=route, json={'sku': sku, 'imei1': imei1, 'imei2': imei2, 'serial': serial}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_imei', description='Look up lifecycle status and order linkage for a device IMEI.', annotations=tool_annotations('read', True))
async def get_imei(imei: Annotated[str, Field(description='15-digit IMEI to look up.', examples=['356938035643809'])]) -> Any:
    """Look up lifecycle status and order linkage for a device IMEI."""
    route = client.path('/api/v1/imei/{imei}', imei=imei)
    return await invoke_tool(client, tool_name='get_imei', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
