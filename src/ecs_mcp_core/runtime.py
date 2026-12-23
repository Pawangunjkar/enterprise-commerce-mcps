"""Shared MCP server construction, validation, confirmation guards, and error mapping."""

from __future__ import annotations

import os
import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from ecs_mcp_core.beckn import sign_beckn
from ecs_mcp_core.client import EcsClient, EcsHttpError, redact

MONEY_RE = re.compile(r"^\d{1,10}(\.\d{1,2})?$")


INSTRUCTIONS = (
    " Tools whose readOnlyHint is false change data. Called without confirm they change nothing and return a preview: "
    "show it to the user, and call again with confirm=true only after the user approves. Money values are decimal "
    "strings in INR, such as \"1999.00\". Personal data in results is masked. If a tool answers HTTP 401 or 403, the "
    "token in ECS_BEARER_TOKEN is missing, expired or lacks the role; ask the user, do not try other tools."
)


def create_mcp_server(name: str, client: EcsClient, summary: str = "") -> MCPServer:
    """Create an MCPServer whose shared AsyncClient is closed cleanly on server shutdown."""

    @asynccontextmanager
    async def _lifespan(_server: MCPServer[Any]) -> AsyncIterator[dict[str, Any]]:
        try:
            yield {}
        finally:
            await client.aclose()

    return MCPServer(
        name,
        instructions=(summary.rstrip(".") + "." if summary else "") + INSTRUCTIONS,
        lifespan=_lifespan,
    )


def tool_annotations(kind: str, idempotent: bool) -> ToolAnnotations:
    """Build standard MCP ToolAnnotations from generator metadata."""
    if kind == "read":
        return ToolAnnotations(readOnlyHint=True, openWorldHint=False, idempotentHint=idempotent)
    if kind == "write":
        return ToolAnnotations(readOnlyHint=False, destructiveHint=False, idempotentHint=idempotent)
    if kind == "danger":
        return ToolAnnotations(readOnlyHint=False, destructiveHint=True, idempotentHint=idempotent)
    raise ValueError(f"Unknown tool kind: {kind}")


def validate_money(value: str | None, field_name: str = "amount") -> str | None:
    """Validate decimal currency strings strictly (no floats, commas, or currency symbols)."""
    if value is None:
        return None
    if not isinstance(value, str) or not MONEY_RE.match(value):
        raise ToolError(f"Invalid money amount for '{field_name}': expected 1-10 digits with optional .dd decimals")
    return value


def clean_payload(data: dict[str, Any]) -> dict[str, Any]:
    """Drop None values so optional parameters are not sent as null/empty."""
    return {k: v for k, v in data.items() if v is not None}


async def invoke_tool(
    client: EcsClient,
    *,
    tool_name: str,
    kind: str,
    method: str,
    route: str,
    params: dict[str, Any] | None = None,
    json: dict[str, Any] | None = None,
    idempotency_key: str | None = None,
    confirm: bool = False,
    content: str | None = None,
    headers: dict[str, str] | None = None,
    beckn_signed: bool = False,
) -> Any:
    """Read-only mode, preview before any change, the HTTP call, and errors as MCP errors."""
    if os.environ.get("ECS_MCP_READ_ONLY") == "1" and kind in {"write", "danger"}:
        raise ToolError(f"Tool '{tool_name}' is blocked while ECS_MCP_READ_ONLY=1")

    cleaned_params = clean_payload(params) if params is not None else None
    cleaned_json = clean_payload(json) if json is not None else None

    if kind != "read" and not confirm:
        return {
            "preview": True,
            "tool": tool_name,
            "kind": kind,
            "method": method.upper(),
            "path": route,
            "query": redact(cleaned_params or {}),
            "body": redact(cleaned_json if cleaned_json is not None else content),
            "message": "Nothing has been changed. Call again with confirm=true after the user approves.",
        }

    try:
        if beckn_signed:
            content, headers = sign_beckn(cleaned_json or {})
            cleaned_json = None
        return await client.request(
            method,
            route,
            params=cleaned_params,
            json=cleaned_json,
            idempotency_key=idempotency_key,
            tool_name=tool_name,
            content=content,
            extra_headers=headers,
        )
    except (EcsHttpError, ValueError, httpx.HTTPError) as exc:
        raise ToolError(str(exc)) from exc
