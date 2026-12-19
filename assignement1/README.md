# JSON-RPC Calculator

A small calculator example that demonstrates JSON-RPC 2.0 over standard input and output. The server supports `add`, `subtract`, `multiply`, and `divide`, and handles request validation, notifications, batches, and JSON-RPC errors.

`client.py` starts `server.py` as a subprocess, sends an `add` request, and prints the result.

## Run

From this folder, run:

```bash
python client.py
```

The client launches the server automatically. To use the server directly, run `python server.py` and send newline-delimited JSON-RPC messages to its standard input.
