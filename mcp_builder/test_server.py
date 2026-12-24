import pytest

from cache import DiscoveryCache
from client import Client, Stdio
from protocol import CAPS, LEGACY, MODERN, VERSION, RequestBuilder
from server import Server, State
from simulation import simulate


@pytest.mark.parametrize("key", [VERSION, CAPS])
def test_missing_metadata(key):
    req = RequestBuilder().modern("ping")
    del req["params"]["_meta"][key]
    assert Server().handle(req)["error"]["code"] == -32602


@pytest.mark.parametrize("caps", [[], {"sampling": True}, {"elicitation": {"url": False}}])
def test_bad_capabilities(caps):
    req = RequestBuilder(capabilities=caps).modern("ping")
    assert Server().handle(req)["error"]["code"] == -32602


def test_unsupported_version_and_retry():
    server = Server()
    builder = RequestBuilder(version="2099-01-01")
    response = server.handle(builder.modern("ping"))
    assert response["error"]["code"] == -32022
    assert response["error"]["data"]["supported"] == [MODERN, LEGACY]
    client = Client(server.handle, builder)
    assert "result" in client.modern_request("ping")
    assert builder.version == MODERN


def test_no_common_version():
    client = Client(
        Server().handle,
        RequestBuilder(version="2099-01-01"),
        modern_versions=("2099-01-01",),
    )
    with pytest.raises(RuntimeError):
        client.modern_request("ping")


def test_legacy_state_machine():
    server, builder = Server("legacy"), RequestBuilder()
    assert server.handle(builder.legacy("tools/list"))["error"]["code"] == -32000
    assert server.handle(builder.initialized()) is None
    assert server.state == State.NEW
    assert server.handle(builder.initialize())["result"]["protocolVersion"] == LEGACY
    assert server.state == State.WAITING_INITIALIZED
    assert server.handle(builder.legacy("tools/list"))["error"]["code"] == -32000
    assert server.handle(builder.initialized()) is None
    assert server.state == State.READY
    assert "result" in server.handle(builder.legacy("tools/list"))
    assert "error" in server.handle(builder.initialize())


def test_unknown_method():
    assert Server().handle(RequestBuilder().modern("unknown"))["error"]["code"] == -32601


@pytest.mark.parametrize("args", [{"a": 1}, {"a": "1", "b": 2}, {"a": True, "b": 2}])
def test_invalid_arguments(args):
    response = Server().handle(
        RequestBuilder().modern("tools/call", {"name": "add", "arguments": args})
    )
    assert response["result"]["isError"] is True


def test_unknown_tool():
    response = Server().handle(RequestBuilder().modern("tools/call", {"name": "nope"}))
    assert response["error"]["code"] == -32602


def test_division_zero():
    req = RequestBuilder().modern(
        "tools/call", {"name": "divide", "arguments": {"a": 2, "b": 0}}
    )
    assert Server().handle(req)["result"]["isError"]


def test_cache_scopes_ttl():
    now = [0]
    cache = DiscoveryCache(lambda: now[0])
    cache.put("server", "v", "alice", {"ttlMs": 1000, "cacheScope": "private"})
    assert cache.get("server", "v", "alice")
    assert cache.get("server", "v", "bob") is None
    cache.put("server", "v2", "alice", {"ttlMs": 1000, "cacheScope": "public"})
    assert cache.get("server", "v2", "bob")
    assert cache.get("other-server", "v2", "bob") is None
    now[0] = 1
    assert cache.get("server", "v", "alice") is None
    assert cache.get("server", "v2", "bob") is None


def test_discovery():
    client = Client(Server().handle)
    assert client.discover("local", "alice")["supportedVersions"] == [MODERN, LEGACY]


def test_simulation():
    result = simulate()
    assert result["modern_random"] == result["legacy_sticky"] == 300
    assert 0 < result["legacy_random"] < 300


def test_real_stdio():
    with Stdio() as transport:
        client = Client(transport.send)
        response = client.modern_request(
            "tools/call", {"name": "add", "arguments": {"a": 10, "b": 20}}
        )
        assert response["result"]["content"][0]["text"] == "30"
    with Stdio() as transport:
        client = Client(transport.send)
        assert client.initialize_legacy() == LEGACY
        assert "result" in transport.send(
            client.builder.legacy("tools/list")
        )
