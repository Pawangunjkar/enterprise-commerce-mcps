"""MCP server for ondc-seller-gateway."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('ondc-seller-gateway', client, 'ONDC Beckn seller protocol endpoints')


@mcp.tool(name='beckn_search', description='Send a signed Beckn search; the catalogue arrives at bap_uri as on_search.', annotations=tool_annotations('write', False))
async def beckn_search(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'search'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Send a signed Beckn search; the catalogue arrives at bap_uri as on_search."""
    body = payload
    route = '/ondc/search'
    return await invoke_tool(client, tool_name='beckn_search', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)


@mcp.tool(name='beckn_select', description='Ask for a quote for the given items; the answer arrives as on_select.', annotations=tool_annotations('write', False))
async def beckn_select(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'select'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Ask for a quote for the given items; the answer arrives as on_select."""
    body = payload
    route = '/ondc/select'
    return await invoke_tool(client, tool_name='beckn_select', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)


@mcp.tool(name='beckn_init', description='Ask for a final quote with delivery details; the answer arrives as on_init.', annotations=tool_annotations('write', False))
async def beckn_init(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'init'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Ask for a final quote with delivery details; the answer arrives as on_init."""
    body = payload
    route = '/ondc/init'
    return await invoke_tool(client, tool_name='beckn_init', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)


@mcp.tool(name='beckn_confirm', description='Place a real order for an ONDC buyer, cash on delivery only (requires approval).', annotations=tool_annotations('danger', True))
async def beckn_confirm(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'confirm'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Place a real order for an ONDC buyer, cash on delivery only (requires approval)."""
    body = payload
    route = '/ondc/confirm'
    return await invoke_tool(client, tool_name='beckn_confirm', kind='danger', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)


@mcp.tool(name='beckn_status', description='Ask for the state of an ONDC order; the answer arrives as on_status.', annotations=tool_annotations('write', True))
async def beckn_status(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'status'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Ask for the state of an ONDC order; the answer arrives as on_status."""
    body = payload
    route = '/ondc/status'
    return await invoke_tool(client, tool_name='beckn_status', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)


@mcp.tool(name='beckn_track', description='Ask for the courier tracking of an ONDC order; the answer arrives as on_track.', annotations=tool_annotations('write', True))
async def beckn_track(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'track'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Ask for the courier tracking of an ONDC order; the answer arrives as on_track."""
    body = payload
    route = '/ondc/track'
    return await invoke_tool(client, tool_name='beckn_track', kind='write', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)


@mcp.tool(name='beckn_cancel', description='Cancel an ONDC order that has not been dispatched (requires approval).', annotations=tool_annotations('danger', True))
async def beckn_cancel(payload: Annotated[dict[str, Any], Field(description='Beckn request with context (bap_id, bap_uri, bpp_id, transaction_id, ...) and message.', examples=[{'context': {'domain': 'ONDC:RET10', 'action': 'cancel'}, 'message': {}}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Cancel an ONDC order that has not been dispatched (requires approval)."""
    body = payload
    route = '/ondc/cancel'
    return await invoke_tool(client, tool_name='beckn_cancel', kind='danger', method='POST', route=route, json=body, idempotency_key=idempotency_key, confirm=confirm, beckn_signed=True)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
