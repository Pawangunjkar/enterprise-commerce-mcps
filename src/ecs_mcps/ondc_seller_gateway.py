"""MCP server for ondc-seller-gateway."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('ondc-seller-gateway', client)


@mcp.tool(name='beckn_search', description='Process an ONDC Beckn search request and trigger async on_search.', annotations=tool_annotations('write', False))
async def beckn_search(payload: Annotated[dict[str, Any], Field(description='Signed Beckn search request payload.', examples=[{'context': {}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Process an ONDC Beckn search request and trigger async on_search."""
    route = '/ondc/search'
    return await invoke_tool(client, tool_name='beckn_search', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='beckn_select', description='Process an ONDC Beckn select quote request.', annotations=tool_annotations('write', False))
async def beckn_select(payload: Annotated[dict[str, Any], Field(description='Signed Beckn select request payload.', examples=[{'context': {}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Process an ONDC Beckn select quote request."""
    route = '/ondc/select'
    return await invoke_tool(client, tool_name='beckn_select', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='beckn_init', description='Initialize an ONDC order settlement draft via Beckn init.', annotations=tool_annotations('write', False))
async def beckn_init(payload: Annotated[dict[str, Any], Field(description='Signed Beckn init request payload.', examples=[{'context': {}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Initialize an ONDC order settlement draft via Beckn init."""
    route = '/ondc/init'
    return await invoke_tool(client, tool_name='beckn_init', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='beckn_confirm', description='Confirm and create a live ONDC commerce order (dangerous; requires approval).', annotations=tool_annotations('danger', True))
async def beckn_confirm(payload: Annotated[dict[str, Any], Field(description='Signed Beckn confirm request payload.', examples=[{'context': {}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Confirm and create a live ONDC commerce order (dangerous; requires approval)."""
    route = '/ondc/confirm'
    return await invoke_tool(client, tool_name='beckn_confirm', kind='danger', method='POST', route=route, json=payload, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='beckn_status', description='Request live ONDC order status via Beckn status.', annotations=tool_annotations('write', True))
async def beckn_status(payload: Annotated[dict[str, Any], Field(description='Signed Beckn status request payload.', examples=[{'context': {}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Request live ONDC order status via Beckn status."""
    route = '/ondc/status'
    return await invoke_tool(client, tool_name='beckn_status', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='beckn_track', description='Request ONDC shipment tracking details via Beckn track.', annotations=tool_annotations('write', True))
async def beckn_track(payload: Annotated[dict[str, Any], Field(description='Signed Beckn track request payload.', examples=[{'context': {}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Request ONDC shipment tracking details via Beckn track."""
    route = '/ondc/track'
    return await invoke_tool(client, tool_name='beckn_track', kind='write', method='POST', route=route, json=payload, idempotency_key=idempotency_key)


@mcp.tool(name='beckn_cancel', description='Cancel a confirmed ONDC order via Beckn cancel (dangerous; requires approval).', annotations=tool_annotations('danger', True))
async def beckn_cancel(payload: Annotated[dict[str, Any], Field(description='Signed Beckn cancel request payload.', examples=[{'context': {}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Cancel a confirmed ONDC order via Beckn cancel (dangerous; requires approval)."""
    route = '/ondc/cancel'
    return await invoke_tool(client, tool_name='beckn_cancel', kind='danger', method='POST', route=route, json=payload, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
