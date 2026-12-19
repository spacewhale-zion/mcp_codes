# MCP Request Builder

Currently in to-do. Its not completed yet.

`protocol.py` contains reusable helpers for constructing JSON-RPC messages and validating MCP-style metadata. `RequestBuilder` creates requests, notifications, initialization messages, and modern requests with protocol version, client information, and capabilities in `_meta`. The module also includes error construction and validation for client info, capabilities, and metadata.

## Use

Import the helpers from this folder in another Python script:

```python
from protocol import RequestBuilder, validate_metadata

builder = RequestBuilder()
request = builder.legacy("tools/list")
```

This folder currently provides a module rather than a standalone command-line program.
