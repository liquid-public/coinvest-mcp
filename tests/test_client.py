import json

import httpx
import respx

from coinvest_mcp.client import CoinvestClient
from coinvest_mcp.config import Config


def _cfg() -> Config:
    return Config(base_url="https://coinvest.test", token="tok", read_only=False, timeout=10.0)


@respx.mock
async def test_dispatch_write_attaches_idempotency_key_and_auth():
    route = respx.post("https://coinvest.test/api/mcp/dispatch").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    client = CoinvestClient(_cfg())
    await client.dispatch("execute_order", {"market": "BTC-USD"}, is_write=True)
    await client.aclose()

    request = route.calls.last.request
    body = json.loads(request.content)
    assert body["name"] == "execute_order"
    assert body["params"] == {"market": "BTC-USD"}
    assert body.get("idempotency_key")
    assert request.headers["authorization"] == "McpToken tok"


@respx.mock
async def test_dispatch_read_has_no_idempotency_key():
    route = respx.post("https://coinvest.test/api/mcp/dispatch").mock(
        return_value=httpx.Response(200, json={"ok": True})
    )
    client = CoinvestClient(_cfg())
    await client.dispatch("get_portfolio", {}, is_write=False)
    await client.aclose()

    body = json.loads(route.calls.last.request.content)
    assert "idempotency_key" not in body


@respx.mock
async def test_list_tools_unwraps_envelope():
    respx.get("https://coinvest.test/api/mcp/tools").mock(
        return_value=httpx.Response(
            200, json={"tools": [{"name": "get_portfolio", "capability": "READ"}]}
        )
    )
    client = CoinvestClient(_cfg())
    tools = await client.list_tools()
    await client.aclose()
    assert tools == [{"name": "get_portfolio", "capability": "READ"}]


@respx.mock
async def test_error_status_raises():
    respx.get("https://coinvest.test/api/mcp/guide").mock(
        return_value=httpx.Response(403, text="forbidden")
    )
    client = CoinvestClient(_cfg())
    try:
        raised = False
        try:
            await client.get_guide()
        except Exception as exc:  # noqa: BLE001
            raised = True
            assert "403" in str(exc)
        assert raised
    finally:
        await client.aclose()
