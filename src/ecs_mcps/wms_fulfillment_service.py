"""MCP server for wms-fulfillment-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('wms-fulfillment-service', client)


@mcp.tool(name='create_wave', description='Release a new warehouse pick wave for a confirmed order.', annotations=tool_annotations('write', False))
async def create_wave(payload: Annotated[dict[str, Any], Field(description='Wave creation JSON with orderId, warehouse, and items.', examples=[{'orderId': '00000000-0000-0000-0000-000000000001'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Release a new warehouse pick wave for a confirmed order."""
    route = '/api/v1/wms/waves'
    return await invoke_tool(client, tool_name='create_wave', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='pick_wave', description='Mark a released WMS wave as PICKED.', annotations=tool_annotations('write', True))
async def pick_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Mark a released WMS wave as PICKED."""
    route = client.path('/api/v1/wms/waves/{waveId}/pick', waveId=waveId)
    return await invoke_tool(client, tool_name='pick_wave', kind='write', method='POST', route=route, idempotency_key=idempotency_key)


@mcp.tool(name='pack_wave', description='Mark a picked WMS wave as PACKED.', annotations=tool_annotations('write', True))
async def pack_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Mark a picked WMS wave as PACKED."""
    route = client.path('/api/v1/wms/waves/{waveId}/pack', waveId=waveId)
    return await invoke_tool(client, tool_name='pack_wave', kind='write', method='POST', route=route, idempotency_key=idempotency_key)


@mcp.tool(name='ship_wave', description='Mark a packed WMS wave as SHIPPED and emit oms.wms-wave-shipped.', annotations=tool_annotations('write', True))
async def ship_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], awb: Annotated[str | None, Field(description='Optional carrier AWB tracking number.', examples=['LAB-123456'])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Mark a packed WMS wave as SHIPPED and emit oms.wms-wave-shipped."""
    route = client.path('/api/v1/wms/waves/{waveId}/ship', waveId=waveId)
    return await invoke_tool(client, tool_name='ship_wave', kind='write', method='POST', route=route, params={'awb': awb}, idempotency_key=idempotency_key)


@mcp.tool(name='cancel_wave', description='Cancel an unshipped WMS wave.', annotations=tool_annotations('write', True))
async def cancel_wave(waveId: Annotated[str, Field(description='WMS wave UUID.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Cancel an unshipped WMS wave."""
    route = client.path('/api/v1/wms/waves/{waveId}/cancel', waveId=waveId)
    return await invoke_tool(client, tool_name='cancel_wave', kind='write', method='POST', route=route, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
