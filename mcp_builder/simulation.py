from random import Random

from protocol import RequestBuilder
from server import Server


def simulate(n=300, seed=42):
    legacy = [Server("legacy") for _ in range(3)]
    modern = [Server("modern") for _ in range(3)]
    builder = RequestBuilder()
    legacy[0].handle(builder.initialize())
    legacy[0].handle(builder.initialized())
    rng = Random(seed)
    counts = {"legacy_random": 0, "legacy_sticky": 0, "modern_random": 0}
    for _ in range(n):
        idx = rng.randrange(3)
        args = {"name": "add", "arguments": {"a": 10, "b": 20}}
        for label, server, request in [
            ("legacy_random", legacy[idx], builder.legacy("tools/call", args)),
            ("legacy_sticky", legacy[0], builder.legacy("tools/call", args)),
            ("modern_random", modern[idx], builder.modern("tools/call", args)),
        ]:
            response = server.handle(request)
            counts[label] += int(
                "result" in response and not response["result"]["isError"]
            )
    return counts


if __name__ == "__main__":
    for label, success in simulate().items():
        print(f"{label}: {success}/300 successful")
