"""MCP server for carrier-logistics-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations, validate_money

client = EcsClient()
mcp = create_mcp_server('carrier-logistics-service', client)


@mcp.tool(name='check_serviceability', description='Check courier serviceability, ODA surcharge, and transit estimate for a carrier.', annotations=tool_annotations('read', True))
async def check_serviceability(carrier: Annotated[str, Field(description='Carrier code (LAB, BLUEDART, DELHIVERY, SHIPROCKET).', examples=['LAB'])], originPincode: Annotated[str | None, Field(description='Origin warehouse 6-digit pincode.', examples=['110001'])] = None, destinationPincode: Annotated[str | None, Field(description='Destination 6-digit pincode.', examples=['560001'])] = None, weightKg: Annotated[str | None, Field(description='Parcel weight in kg decimal string.', examples=['1.50'])] = None, declaredValueInr: Annotated[str | None, Field(description='Declared shipment value in INR decimal string.', examples=['2500.00'])] = None, cod: Annotated[bool | None, Field(description='Whether Cash-on-Delivery is requested.', examples=[False])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Check courier serviceability, ODA surcharge, and transit estimate for a carrier."""
    validate_money(weightKg, 'weightKg')
    validate_money(declaredValueInr, 'declaredValueInr')
    route = client.path('/api/v1/logistics/{carrier}/serviceability', carrier=carrier)
    return await invoke_tool(client, tool_name='check_serviceability', kind='read', method='POST', route=route, json={'originPincode': originPincode, 'destinationPincode': destinationPincode, 'weightKg': weightKg, 'declaredValueInr': declaredValueInr, 'cod': cod}, idempotency_key=idempotency_key)


@mcp.tool(name='create_waybill', description='Generate an AWB waybill, shipping label PDF, and emit shipment-created (dangerous; requires approval).', annotations=tool_annotations('danger', True))
async def create_waybill(carrier: Annotated[str, Field(description='Carrier code (LAB, BLUEDART, DELHIVERY, SHIPROCKET).', examples=['LAB'])], orderId: Annotated[str | None, Field(description='Order UUID for shipment creation.', examples=['00000000-0000-0000-0000-000000000001'])] = None, consigneeName: Annotated[str | None, Field(description='Recipient full name.', examples=['Asha Rao'])] = None, consigneeMobile: Annotated[str | None, Field(description='Recipient 10-digit Indian mobile.', examples=['9000000001'])] = None, destinationPincode: Annotated[str | None, Field(description='Destination 6-digit pincode.', examples=['560001'])] = None, destinationAddress: Annotated[str | None, Field(description='Delivery street address.', examples=['12 MG Road, Bengaluru'])] = None, weightKg: Annotated[str | None, Field(description='Parcel weight in kg decimal string.', examples=['1.20'])] = None, collectableInr: Annotated[str | None, Field(description='COD collectable INR amount.', examples=['0.00'])] = None, cod: Annotated[bool | None, Field(description='Cash-on-Delivery flag.', examples=[False])] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Must be true after explicit user approval to execute.')] = False) -> Any:
    """Generate an AWB waybill, shipping label PDF, and emit shipment-created (dangerous; requires approval)."""
    validate_money(weightKg, 'weightKg')
    validate_money(collectableInr, 'collectableInr')
    route = client.path('/api/v1/logistics/{carrier}/waybills', carrier=carrier)
    return await invoke_tool(client, tool_name='create_waybill', kind='danger', method='POST', route=route, json={'orderId': orderId, 'consigneeName': consigneeName, 'consigneeMobile': consigneeMobile, 'destinationPincode': destinationPincode, 'destinationAddress': destinationAddress, 'weightKg': weightKg, 'collectableInr': collectableInr, 'cod': cod}, idempotency_key=idempotency_key, confirm=confirm)


@mcp.tool(name='get_shipment', description='Fetch shipment status and timeline events by AWB.', annotations=tool_annotations('read', True))
async def get_shipment(awb: Annotated[str, Field(description='Carrier Air Waybill number.', examples=['LAB-123456'])]) -> Any:
    """Fetch shipment status and timeline events by AWB."""
    route = client.path('/api/v1/logistics/shipments/{awb}', awb=awb)
    return await invoke_tool(client, tool_name='get_shipment', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
