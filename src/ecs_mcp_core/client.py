"""Shared async HTTP client, path escaping, and PII redaction for Enterprise Commerce MCPs.

Owner: Pawan Gunjkar <pawangunjkar@gmail.com>
"""

from __future__ import annotations

import asyncio
import hashlib
import json as json_lib
import os
import re
import uuid
from typing import Any
from urllib.parse import quote

import httpx

_PAN_RE = re.compile(r"\b([A-Z]{5}\d{4}[A-Z])\b")
_GSTIN_RE = re.compile(r"\b(\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z])\b")
_MOBILE_RE = re.compile(r"(?<!\d)([6-9]\d{9})(?!\d)")
_OTP_KEYS = frozenset(
    {
        "otp",
        "otpcode",
        "otp_code",
        "verificationcode",
        "verification_code",
        "pickupcode",
        "pickup_code",
    }
)
_SECRET_KEYS = frozenset(
    {
        "password",
        "passwd",
        "secret",
        "token",
        "bearer",
        "access_token",
        "accesstoken",
        "refresh_token",
        "refreshtoken",
        "api_key",
        "apikey",
        "client_secret",
    }
)
_AADHAAR_KEYS = frozenset({"aadhaar", "aadhaar_number", "aadhaarnumber"})


class EcsHttpError(RuntimeError):
    """Sanitized HTTP error raised when the suite returns a non-2xx/3xx status."""

    def __init__(self, status: int, code: str, title: str) -> None:
        short_title = (title or "Request failed").strip()[:300]
        super().__init__(f"HTTP {status} {code}: {short_title}" if code else f"HTTP {status}: {short_title}")
        self.status = status
        self.code = code
        self.title = short_title


def path(template: str, **values: Any) -> str:
    """Safely encode and substitute URL path parameters, rejecting traversal or query injection."""
    encoded: dict[str, str] = {}
    for key, val in values.items():
        if val is None:
            raise ValueError(f"Path parameter '{key}' must not be empty")
        raw = str(val)
        if not raw.strip() or "/" in raw or ".." in raw or "?" in raw or "#" in raw:
            raise ValueError(f"Unsafe path parameter '{key}': {raw!r}")
        encoded[key] = quote(raw, safe="")
    return template.format(**encoded)


def _mask_string(text: str) -> str:
    text = _GSTIN_RE.sub(lambda m: m.group(1)[:3] + ("*" * 9) + m.group(1)[-3:], text)
    text = _PAN_RE.sub(lambda m: m.group(1)[:3] + "****" + m.group(1)[-3:], text)
    text = _MOBILE_RE.sub(lambda m: m.group(1)[:2] + "******" + m.group(1)[-2:], text)
    return text


def redact(value: Any) -> Any:
    """Mask OTP/secret keys always, and PAN/GSTIN/Aadhaar/mobile PII unless ECS_MCP_UNMASK=1."""
    unmask_pii = os.environ.get("ECS_MCP_UNMASK") == "1"
    if isinstance(value, str):
        return value if unmask_pii else _mask_string(value)
    if isinstance(value, list):
        return [redact(item) for item in value]
    if isinstance(value, dict):
        masked: dict[Any, Any] = {}
        for k, v in value.items():
            kl = k.lower() if isinstance(k, str) else ""
            if kl in (_OTP_KEYS | _SECRET_KEYS) and v is not None:
                masked[k] = "******"
            elif not unmask_pii and kl in _AADHAAR_KEYS and isinstance(v, str) and len(v.strip()) >= 4:
                digits = re.sub(r"\D", "", v)
                masked[k] = f"XXXXXXXX{digits[-4:]}" if len(digits) >= 4 else "******"
            else:
                masked[k] = redact(v)
        return masked
    return value


def _clean(params: dict[str, Any] | None) -> dict[str, Any] | None:
    if not params:
        return None
    cleaned = {k: v for k, v in params.items() if v is not None and v != ""}
    return cleaned or None


def _derive_idempotency_key(tool_name: str, route: str, params: dict[str, Any] | None, body: Any) -> str:
    canonical = json_lib.dumps(
        {"route": route, "params": params or {}, "body": body},
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:24]
    return f"{tool_name}:{digest}"


def _parse_error(response: httpx.Response) -> EcsHttpError:
    status = response.status_code
    reason = response.reason_phrase or "Error"
    ctype = response.headers.get("content-type", "")
    if "json" in ctype or response.text.lstrip().startswith("{"):
        try:
            payload = response.json()
        except (ValueError, TypeError):
            payload = None
        if isinstance(payload, dict) and any(k in payload for k in ("title", "detail", "status")):
            title = str(payload.get("title") or reason)
            detail = payload.get("detail")
            msg = str(detail)[:300] if detail else title[:300]
            return EcsHttpError(status, title, msg)
    return EcsHttpError(status, reason, reason)


class EcsClient:
    """Async gateway client reused across requests in an MCP server process."""

    DEFAULT_BASE = "http://localhost:8080"

    def __init__(
        self,
        default_base: str | None = None,
        *,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        self._default_base = (default_base or self.DEFAULT_BASE).rstrip("/")
        self._transport = transport
        self._client: httpx.AsyncClient | None = None
        self._loop: asyncio.AbstractEventLoop | None = None

    @property
    def base_url(self) -> str:
        env_url = os.environ.get("ECS_GATEWAY_URL") or os.environ.get("ECS_SERVICE_URL")
        return (env_url or self._default_base).rstrip("/")

    @property
    def timeout(self) -> httpx.Timeout:
        read_timeout = float(os.environ.get("ECS_HTTP_TIMEOUT", "20"))
        return httpx.Timeout(read_timeout, connect=3.0)

    def path(self, template: str, **values: Any) -> str:
        return path(template, **values)

    async def _get_client(self) -> httpx.AsyncClient:
        loop = asyncio.get_running_loop()
        if self._client is not None and not self._client.is_closed and self._loop is loop:
            return self._client
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
        kwargs: dict[str, Any] = {"timeout": self.timeout}
        if self._transport is not None:
            kwargs["transport"] = self._transport
        self._client = httpx.AsyncClient(**kwargs)
        self._loop = loop
        return self._client

    async def aclose(self) -> None:
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
        self._client = None
        self._loop = None

    async def request(
        self,
        method: str,
        route: str,
        *,
        params: dict[str, Any] | None = None,
        json: Any | None = None,
        idempotency_key: str | None = None,
        tool_name: str = "ecs",
        content: str | None = None,
        extra_headers: dict[str, str] | None = None,
    ) -> Any:
        upper_method = method.upper()
        cleaned_params = _clean(params)
        url = f"{self.base_url}{route}"
        headers = {
            "Accept": "application/json",
            "X-Tenant-Id": os.environ.get("ECS_TENANT_ID", "default"),
            "X-Correlation-Id": str(uuid.uuid4()),
        }
        token = os.environ.get("ECS_BEARER_TOKEN")
        if token:
            headers["Authorization"] = f"Bearer {token}"
        if upper_method != "GET":
            headers["Idempotency-Key"] = (
                idempotency_key.strip()
                if idempotency_key and idempotency_key.strip()
                else _derive_idempotency_key(tool_name, route, cleaned_params, json if content is None else content)
            )

        payload: dict[str, Any] = {"json": json}
        if content is not None:
            # Signed bodies must arrive byte for byte.
            payload = {"content": content.encode("utf-8")}
            headers["Content-Type"] = "application/json"
        headers.update(extra_headers or {})

        client = await self._get_client()
        response = await client.request(upper_method, url, params=cleaned_params, headers=headers, **payload)
        if response.status_code >= 400:
            raise _parse_error(response)
        if not response.content:
            return {"ok": True, "status": response.status_code}
        ctype = response.headers.get("content-type", "")
        if "json" in ctype:
            return redact(response.json())
        if ctype.startswith("text/"):
            return redact({"ok": True, "status": response.status_code, "body": response.text[:2000]})
        return {"ok": True, "status": response.status_code, "contentType": ctype, "bytes": len(response.content)}

    async def get(self, route: str, **params: Any) -> Any:
        return await self.request("GET", route, params=params)

    async def post(self, route: str, json: Any | None = None, idempotency_key: str | None = None, **params: Any) -> Any:
        return await self.request("POST", route, params=params, json=json, idempotency_key=idempotency_key)

    async def put(self, route: str, json: Any | None = None, idempotency_key: str | None = None, **params: Any) -> Any:
        return await self.request("PUT", route, params=params, json=json, idempotency_key=idempotency_key)

    async def patch(self, route: str, json: Any | None = None, idempotency_key: str | None = None, **params: Any) -> Any:
        return await self.request("PATCH", route, params=params, json=json, idempotency_key=idempotency_key)

    async def delete(self, route: str, idempotency_key: str | None = None, **params: Any) -> Any:
        return await self.request("DELETE", route, params=params, idempotency_key=idempotency_key)
