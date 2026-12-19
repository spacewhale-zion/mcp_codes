import json
import subprocess
import sys
from pathlib import Path


class JsonRpcClient:
    """A small JSON-RPC client that communicates with server.py over stdio."""

    def __init__(self):
        server_path = Path(__file__).with_name("server.py")
        self.process = subprocess.Popen(
            [sys.executable, str(server_path)],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=None,
            text=True,
            bufsize=1,
        )
        self.next_id = 1
        self.closed = False

    def call(self, method, params=None):
        if self.closed:
            raise RuntimeError("Client is closed")

        request_id = self.next_id
        self.next_id += 1

        request = {
            "jsonrpc": "2.0",
            "method": method,
            "id": request_id,
        }
        if params is not None:
            request["params"] = params

        self._send(request)
        response_line = self.process.stdout.readline()
        if not response_line:
            raise RuntimeError("Server disconnected before sending a response")

        response = json.loads(response_line)
        if response.get("id") != request_id:
            raise RuntimeError(
                f"Response ID mismatch: expected {request_id}, "
                f"received {response.get('id')!r}"
            )
        if "error" in response:
            error = response["error"]
            raise RuntimeError(
                f"JSON-RPC error {error.get('code')}: {error.get('message')}"
            )
        if "result" not in response:
            raise RuntimeError("Invalid JSON-RPC response: missing result")

        return response["result"]

    def notify(self, method, params=None):
        if self.closed:
            raise RuntimeError("Client is closed")

        request = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            request["params"] = params
        self._send(request)

    def _send(self, request):
        if self.process.poll() is not None:
            raise RuntimeError("Server process has exited")
        self.process.stdin.write(json.dumps(request) + "\n")
        self.process.stdin.flush()

    def close(self):
        if self.closed:
            return

        self.closed = True
        if self.process.stdin and not self.process.stdin.closed:
            self.process.stdin.close()
        try:
            self.process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.terminate()
            self.process.wait()
        if self.process.stdout and not self.process.stdout.closed:
            self.process.stdout.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()


if __name__ == "__main__":
    with JsonRpcClient() as client:
        result = client.call("add", {"a": 10, "b": 20})
        print(result)
