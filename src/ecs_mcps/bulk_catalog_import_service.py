"""MCP server for bulk-catalog-import-service."""

from __future__ import annotations

from typing import Annotated, Any

from pydantic import Field

from ecs_mcp_core import EcsClient, create_mcp_server, invoke_tool, tool_annotations

client = EcsClient()
mcp = create_mcp_server('bulk-catalog-import-service', client, 'Bulk catalog CSV import job inspection and health checks')


@mcp.tool(name='health', description='Check the API gateway; bulk catalog import has no public endpoint of its own to probe.', annotations=tool_annotations('read', True))
async def health() -> Any:
    """Check the API gateway; bulk catalog import has no public endpoint of its own to probe."""
    route = '/healthz'
    return await invoke_tool(client, tool_name='health', kind='read', method='GET', route=route)


@mcp.tool(name='get_import_job', description='Inspect status, processed row counts, and validation errors for a bulk import job.', annotations=tool_annotations('read', True))
async def get_import_job(jobId: Annotated[str, Field(description='Bulk import job UUID.', examples=['00000000-0000-0000-0000-000000000001'])]) -> Any:
    """Inspect status, processed row counts, and validation errors for a bulk import job."""
    route = client.path('/api/v1/catalog/imports/{jobId}', jobId=jobId)
    return await invoke_tool(client, tool_name='get_import_job', kind='read', method='GET', route=route)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
