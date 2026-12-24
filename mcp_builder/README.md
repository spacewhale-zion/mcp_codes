# MCP Builder

`mcp_builder` is a small, self-contained Python learning project for building and handling JSON-RPC requests in an MCP-style client/server exchange. It demonstrates request construction, legacy initialization, a modern metadata-based request path, a calculator tool server, discovery caching, and line-delimited stdio transport. It is an educational example rather than a production MCP SDK.

## Files

- `protocol.py` defines protocol version constants, `RequestBuilder`, JSON-RPC error construction, and validation helpers.
- `client.py` contains a client with modern-version retry and discovery caching, plus a `Stdio` transport that launches `server.py`.
- `server.py` implements a calculator server with `add`, `subtract`, `multiply`, and `divide` tools.
- `cache.py` stores discovery results according to their TTL and public/private scope.
- `simulation.py` compares requests sent to sticky and randomly selected legacy servers with modern stateless requests.
- `test_server.py` contains pytest coverage for the builder, server, client, cache, simulation, and stdio path.

## Requirements

Python 3.9 or later is recommended. The runtime modules use only the Python standard library. Install pytest to run the test suite:

```bash
python -m pip install pytest
```

Run commands from this directory so the modules' local imports resolve:

```bash
cd mcp_codes/mcp_builder
```

## Run the client/server demo

```bash
python client.py
```

The client launches `server.py` over stdio, demonstrates a modern request with an unsupported protocol version and retry, fetches discovery information, then demonstrates legacy initialization and a tool call.

You can also run the server directly. It reads one JSON-RPC message per input line and writes responses to standard output:

```bash
python server.py
```

## Build requests directly

```python
from protocol import RequestBuilder

builder = RequestBuilder()
request = builder.modern(
    "tools/call",
    {"name": "add", "arguments": {"a": 10, "b": 20}},
)
print(request)
```

`builder.legacy(method, params=None)` builds a JSON-RPC request. Pass `notification=True` to omit its ID. `builder.initialize()` builds the legacy initialization request, and `builder.initialized()` builds the corresponding notification. `builder.modern(method, params=None, version=None)` adds this project's protocol version, client information, and capabilities under `_meta`; the optional `version` overrides the builder's default for that request.

## Run tests and simulation

```bash
python -m pytest -q
python simulation.py
```

The simulation is illustrative: the legacy servers track initialization state, while the modern example accepts metadata with each request. Its results demonstrate the effect of routing stateful requests to different server instances.
