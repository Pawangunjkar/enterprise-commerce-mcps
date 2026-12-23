"""End-to-end tests for ecs_mcp_core and all generated Enterprise Commerce MCP servers."""

from __future__ import annotations

import importlib
import json
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import httpx
import pytest
import respx
from mcp import ClientSession
from mcp.server.lowlevel.server import NotificationOptions
from mcp.server.mcpserver.exceptions import ToolError
from mcp.server.models import InitializationOptions
from mcp.shared.memory import create_client_server_memory_streams

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import generate_mcps
import sync_from_openapi

from ecs_mcp_core import EcsClient, path, redact, validate_money


@asynccontextmanager
async def _in_memory_session(server: Any):
    async with create_client_server_memory_streams() as (client_streams, server_streams):
        c_read, c_write = client_streams
        s_read, s_write = server_streams
        low = server._lowlevel_server
        init_opts = InitializationOptions(
            server_name=server.name,
            server_version="2.0.0",
            capabilities=low.get_capabilities(NotificationOptions(), {}),
        )
        import anyio

        async with anyio.create_task_group() as tg:
            tg.start_soon(low.run, s_read, s_write, init_opts)
            async with ClientSession(c_read, c_write) as session:
                await session.initialize()
                yield session
            tg.cancel_scope.cancel()


def _load_modules() -> list[str]:
    names = [
        line.strip()
        for line in (ROOT / "mcp-servers.txt").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    return [n.replace("-", "_") for n in names]


def _swap_client_transport(mod: Any, base_url: str = "http://gateway.test") -> EcsClient:
    new_client = EcsClient(default_base=base_url)
    mod.client = new_client
    return new_client


def test_generator_is_deterministic() -> None:
    expected_names = "\n".join(app.title for app in generate_mcps.APPS) + "\n"
    assert (ROOT / "mcp-servers.txt").read_text(encoding="utf-8") == expected_names

    expected_scripts = (
        "\n".join(
            [f'ecs-mcp-{app.title} = "ecs_mcps.{app.module}:main"' for app in generate_mcps.APPS]
            + ['ecs-mcp-all = "ecs_mcps.all_in_one:main"']
        )
        + "\n"
    )
    assert (ROOT / "scripts.generated.toml").read_text(encoding="utf-8") == expected_scripts

    src_dir = ROOT / "src" / "ecs_mcps"
    for app in generate_mcps.APPS:
        actual = (src_dir / f"{app.module}.py").read_text(encoding="utf-8")
        assert actual == generate_mcps.render_module(app)

    assert (src_dir / "all_in_one.py").read_text(encoding="utf-8") == generate_mcps.render_all_in_one(
        generate_mcps.APPS
    )


async def test_all_54_servers_register_tools_with_descriptions_and_annotations() -> None:
    modules = _load_modules()
    assert len(modules) == 54

    for mod_name in modules:
        mod = importlib.import_module(f"ecs_mcps.{mod_name}")
        tools = await mod.mcp.list_tools()
        assert len(tools) >= 1, f"{mod_name} exposes zero tools"
        for tool in tools:
            assert tool.description and tool.description.strip(), f"{mod_name}.{tool.name} missing description"
            assert tool.annotations is not None, f"{mod_name}.{tool.name} missing annotations"
            assert tool.annotations.read_only_hint is not None


async def test_memory_transport_handshake_and_all_in_one_filtering(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ECS_MCP_APPS", "product-service,order-orchestrator")
    monkeypatch.delenv("ECS_MCP_LAB", raising=False)
    from ecs_mcps import all_in_one

    srv = all_in_one.build_server(http_client=EcsClient(default_base="http://gateway.test"))
    async with _in_memory_session(srv) as session:
        result = await session.list_tools()

    names = {t.name for t in result.tools}
    assert all(len(name) <= 60 for name in names)
    assert any(name.startswith("product_service__") for name in names)
    assert any(name.startswith("order_orchestrator__") for name in names)
    assert not any(name.startswith("payment_gateway") for name in names)


async def test_simulate_success_hidden_unless_lab_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ECS_MCP_LAB", raising=False)
    pg_mod = importlib.import_module("ecs_mcps.payment_gateway_service")
    importlib.reload(pg_mod)
    assert "simulate_success" not in {t.name for t in await pg_mod.mcp.list_tools()}

    from ecs_mcps import all_in_one

    all_default = await all_in_one.build_server(apps_filter="payment-gateway-service").list_tools()
    assert not any(t.name.endswith("simulate_success") for t in all_default)

    monkeypatch.setenv("ECS_MCP_LAB", "1")
    importlib.reload(pg_mod)
    assert "simulate_success" in {t.name for t in await pg_mod.mcp.list_tools()}

    all_lab = await all_in_one.build_server(apps_filter="payment-gateway-service").list_tools()
    assert any(t.name.endswith("simulate_success") for t in all_lab)


def test_path_rejects_traversal_and_special_chars_and_encodes_spaces() -> None:
    for bad in ("../x", "a/b", "a?b", "a#b", "", "   "):
        with pytest.raises(ValueError):
            path("/api/v1/items/{id}", id=bad)

    assert path("/api/v1/items/{sku}", sku="SKU 100") == "/api/v1/items/SKU%20100"


async def test_danger_confirm_flow_and_headers(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ECS_MCP_READ_ONLY", raising=False)
    oo_mod = importlib.import_module("ecs_mcps.order_orchestrator")
    importlib.reload(oo_mod)
    client = _swap_client_transport(oo_mod)
    oo_mod.client = client

    with respx.mock(assert_all_called=False) as mock:
        route = mock.post("http://gateway.test/api/v1/orders").mock(
            return_value=httpx.Response(201, json={"orderId": "ord-1", "status": "CREATED"})
        )
        async with _in_memory_session(oo_mod.mcp) as session:
            preview = await session.call_tool(
                "place_order",
                {"cartId": "cart-1", "pincode": "560001", "paymentMode": "UPI"},
            )
            assert not preview.is_error
            preview_payload = json.loads(preview.content[0].text)
            assert preview_payload["preview"] is True
            assert route.call_count == 0

            executed = await session.call_tool(
                "place_order",
                {"cartId": "cart-1", "pincode": "560001", "paymentMode": "UPI", "confirm": True},
            )
            assert not executed.is_error
            assert route.call_count == 1
            sent_headers = route.calls[0].request.headers
            assert sent_headers.get("Idempotency-Key")
            assert sent_headers.get("X-Correlation-Id")
    await client.aclose()


async def test_read_only_mode_blocks_writes_and_danger(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ECS_MCP_READ_ONLY", "1")
    oo_mod = importlib.import_module("ecs_mcps.order_orchestrator")
    importlib.reload(oo_mod)
    client = _swap_client_transport(oo_mod)

    pg_mod = importlib.import_module("ecs_mcps.payment_gateway_service")
    importlib.reload(pg_mod)
    pg_client = _swap_client_transport(pg_mod)

    with respx.mock(assert_all_called=False) as mock:
        o_route = mock.post("http://gateway.test/api/v1/orders").mock(return_value=httpx.Response(201, json={}))
        p_route = mock.post("http://gateway.test/api/v1/payments/authorize").mock(
            return_value=httpx.Response(200, json={})
        )
        async with _in_memory_session(oo_mod.mcp) as s1:
            res1 = await s1.call_tool(
                "place_order",
                {"cartId": "cart-1", "pincode": "560001", "paymentMode": "UPI", "confirm": True},
            )
            assert res1.is_error is True
            assert "ECS_MCP_READ_ONLY=1" in res1.content[0].text
            assert o_route.call_count == 0

        async with _in_memory_session(pg_mod.mcp) as s2:
            res2 = await s2.call_tool(
                "authorize_payment",
                {"orderId": "ord-1", "amount": "1999.00"},
            )
            assert res2.is_error is True
            assert "ECS_MCP_READ_ONLY=1" in res2.content[0].text
            assert p_route.call_count == 0

    await client.aclose()
    await pg_client.aclose()


async def test_http_422_problem_detail_surfaces_clean_mcp_error(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ECS_MCP_READ_ONLY", raising=False)
    long_detail = "GST validation failed: " + ("x" * 400)
    tax_mod = importlib.import_module("ecs_mcps.gst_tax_engine")
    importlib.reload(tax_mod)
    client = _swap_client_transport(tax_mod)

    with respx.mock(assert_all_called=True) as mock:
        mock.post("http://gateway.test/api/v1/gst/compute").mock(
            return_value=httpx.Response(
                422,
                json={
                    "type": "about:blank",
                    "title": "Unprocessable Entity",
                    "status": 422,
                    "detail": long_detail,
                    "internalStack": "secret.java:123",
                },
            )
        )
        async with _in_memory_session(tax_mod.mcp) as session:
            res = await session.call_tool("compute_gst", {"payload": {"items": []}})
            assert res.is_error is True
            msg = res.content[0].text
            assert "Unprocessable Entity" in msg
            assert "secret.java" not in msg
            assert len(msg) <= 400

    await client.aclose()


async def test_profile_alias_and_pii_masking(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ECS_MCP_UNMASK", raising=False)
    cust_mod = importlib.import_module("ecs_mcps.customer_360_service")
    importlib.reload(cust_mod)
    client = _swap_client_transport(cust_mod)

    raw_profile = {
        "customerId": "cust-1",
        "pan": "ABCDE1234F",
        "mobile": "9000000001",
        "otpCode": "123456",
    }

    with respx.mock(assert_all_called=True) as mock:
        route = mock.get("http://gateway.test/api/v1/customers/9000000001").mock(
            return_value=httpx.Response(200, json=raw_profile)
        )
        async with _in_memory_session(cust_mod.mcp) as session:
            by_cid = await session.call_tool("get_profile", {"customer_id": "9000000001"})
            assert not by_cid.is_error
            data1 = json.loads(by_cid.content[0].text)
            assert data1["pan"] == "ABC****34F"
            assert data1["mobile"] == "90******01"
            assert data1["otpCode"] == "******"

            by_mobile = await session.call_tool("get_profile", {"mobile": "9000000001"})
            assert not by_mobile.is_error
            assert route.call_count == 2

    monkeypatch.setenv("ECS_MCP_UNMASK", "1")
    unmasked = redact(raw_profile)
    assert unmasked["pan"] == "ABCDE1234F"
    assert unmasked["mobile"] == "9000000001"
    assert unmasked["otpCode"] == "******"

    await client.aclose()


async def test_schema_validation_required_args_and_money_strings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ECS_MCP_READ_ONLY", raising=False)
    assert validate_money("49999.00", "amount") == "49999.00"
    with pytest.raises(ToolError):
        validate_money("49,999", "amount")

    pg_mod = importlib.import_module("ecs_mcps.payment_gateway_service")
    importlib.reload(pg_mod)
    client = _swap_client_transport(pg_mod)

    with respx.mock(assert_all_called=False) as mock:
        route = mock.post("http://gateway.test/api/v1/payments/authorize").mock(
            return_value=httpx.Response(200, json={"status": "AUTHORIZED"})
        )
        async with _in_memory_session(pg_mod.mcp) as session:
            missing_res = await session.call_tool("authorize_payment", {"orderId": "ord-1"})
            assert missing_res.is_error is True

            bad_money = await session.call_tool(
                "authorize_payment",
                {"orderId": "ord-1", "amount": "49,999"},
            )
            assert bad_money.is_error is True
            assert route.call_count == 0

            good_money = await session.call_tool(
                "authorize_payment",
                {"orderId": "ord-1", "amount": "49999.00"},
            )
            assert not good_money.is_error
            assert route.call_count == 1
            sent_body = json.loads(route.calls[0].request.content.decode("utf-8"))
            assert sent_body["amount"] == "49999.00"

    await client.aclose()


def test_sync_from_openapi_when_suite_present() -> None:
    suite_openapi = ROOT.parent / "enterprise-commerce-suite" / "docs" / "openapi"
    if not suite_openapi.is_dir():
        pytest.skip("Sibling enterprise-commerce-suite OpenAPI directory not checked out")
    assert sync_from_openapi.check_sync(suite_openapi) == []
