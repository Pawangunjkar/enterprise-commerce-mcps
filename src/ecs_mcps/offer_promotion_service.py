"""MCP server for offer-promotion-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('offer-promotion-service', client)


@mcp.tool(name='create_offer', description='Create a promotional offer or coupon campaign.', annotations=tool_annotations('write', False))
async def create_offer(offerCode: Annotated[str, Field(description='Unique promotional code.', examples=['SAVE10'])], discountKind: Annotated[str, Field(description='Discount type: PERCENT or FLAT.', examples=['PERCENT'])], discountValue: Annotated[str, Field(description='Discount percentage (<=90) or flat INR amount.', examples=['10.00'])], offerType: Annotated[str | None, Field(description='Offer classification (COUPON, FESTIVAL).', examples=['COUPON'])] = None, validFrom: Annotated[str | None, Field(description='ISO-8601 activation start timestamp.', examples=['2026-01-01T00:00:00Z'])] = None, validTo: Annotated[str | None, Field(description='ISO-8601 expiration timestamp.', examples=['2026-12-31T23:59:59Z'])] = None, sku: Annotated[str | None, Field(description='Optional target SKU.', examples=['SKU-PHONE-001'])] = None, categoryPath: Annotated[str | None, Field(description='Optional target category path.', examples=['electronics'])] = None, maxUses: Annotated[int | None, Field(description='Optional redemption cap.', examples=[1000])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Create a promotional offer or coupon campaign."""
    validate_money(discountValue, 'discountValue')
    route = '/api/v1/offers'
    return await invoke_tool(client, tool_name='create_offer', kind='write', method='POST', route=route, json={'offerCode': offerCode, 'discountKind': discountKind, 'discountValue': discountValue, 'offerType': offerType, 'validFrom': validFrom, 'validTo': validTo, 'sku': sku, 'categoryPath': categoryPath, 'maxUses': maxUses}, idempotency_key=idempotency_key)


@mcp.tool(name='list_offers', description='List promotional offers filtered optionally by status.', annotations=tool_annotations('read', True))
async def list_offers(status: Annotated[str | None, Field(description='Optional status filter (SCHEDULED, ACTIVE, CANCELLED).', examples=['ACTIVE'])] = None) -> Any:
    """List promotional offers filtered optionally by status."""
    route = '/api/v1/offers'
    return await invoke_tool(client, tool_name='list_offers', kind='read', method='GET', route=route, params={'status': status})


@mcp.tool(name='cancel_offer', description='Cancel an active or scheduled promotional offer.', annotations=tool_annotations('write', True))
async def cancel_offer(id: Annotated[str, Field(description='Resource UUID identifier.', examples=['00000000-0000-0000-0000-000000000001'])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Cancel an active or scheduled promotional offer."""
    route = client.path('/api/v1/offers/{id}/cancel', id=id)
    return await invoke_tool(client, tool_name='cancel_offer', kind='write', method='PUT', route=route, idempotency_key=idempotency_key)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
