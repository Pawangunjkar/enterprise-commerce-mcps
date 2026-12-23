"""MCP server for dynamic-schema-engine."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('dynamic-schema-engine', client, 'JSON Schema Draft-07 category attribute management and validation')


@mcp.tool(name='validate_schema', description='Validate product attributes against a stored category JSON Schema.', annotations=tool_annotations('read', True))
async def validate_schema(instance: Annotated[dict[str, Any], Field(description='Attribute JSON document to validate.', examples=[{'ramGb': 16}])], categoryPath: Annotated[str | None, Field(description='Stored category path whose schema applies.', examples=['electronics/laptop'])] = None, schema: Annotated[dict[str, Any] | None, Field(description='Lab-only inline JSON Schema.')] = None, idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None) -> Any:
    """Validate product attributes against a stored category JSON Schema."""
    route = '/api/v1/catalog/schema/validate'
    return await invoke_tool(client, tool_name='validate_schema', kind='read', method='POST', route=route, json={'instance': instance, 'categoryPath': categoryPath, 'schema': schema}, idempotency_key=idempotency_key)


@mcp.tool(name='list_schema_categories', description='Fetch the registered JSON Schema for a catalog category path.', annotations=tool_annotations('read', True))
async def list_schema_categories(categoryPath: Annotated[str, Field(description='Category taxonomy path to fetch schema for.', examples=['electronics/laptop'])]) -> Any:
    """Fetch the registered JSON Schema for a catalog category path."""
    route = '/api/v1/catalog/schema/categories'
    return await invoke_tool(client, tool_name='list_schema_categories', kind='read', method='GET', route=route, params={'categoryPath': categoryPath})


@mcp.tool(name='upsert_schema_category', description='Register or update a JSON Schema for a catalog category path.', annotations=tool_annotations('write', False))
async def upsert_schema_category(categoryPath: Annotated[str, Field(description='Category path identifier.', examples=['electronics/laptop'])], schema: Annotated[dict[str, Any], Field(description='JSON Schema Draft-07 object.', examples=[{'type': 'object'}])], idempotency_key: Annotated[str | None, Field(description='Optional Idempotency-Key for safe retries.')] = None, confirm: Annotated[bool, Field(description='Leave false to get a preview. Set true only after the user approved that preview.')] = False) -> Any:
    """Register or update a JSON Schema for a catalog category path."""
    route = '/api/v1/catalog/schema/categories'
    return await invoke_tool(client, tool_name='upsert_schema_category', kind='write', method='POST', route=route, json={'categoryPath': categoryPath, 'schema': schema}, idempotency_key=idempotency_key, confirm=confirm)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
