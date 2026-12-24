"""Cache discovery result bodies, never JSON-RPC request IDs."""
from copy import deepcopy
from time import monotonic


class DiscoveryCache:
    def __init__(self, clock=monotonic):
        self._clock = clock
        self._entries = {}

    def put(self, server_key, variant, auth_context, result):
        ttl = result.get("ttlMs")
        scope = result.get("cacheScope")
        if type(ttl) is not int or ttl <= 0 or scope not in ("public", "private"):
            return
        if scope == "private" and auth_context is None:
            return
        owner = None if scope == "public" else auth_context
        key = (server_key, variant, scope, owner)
        self._entries[key] = (self._clock() + ttl / 1000, deepcopy(result))

    def get(self, server_key, variant, auth_context):
        candidates = []
        if auth_context is not None:
            candidates.append((server_key, variant, "private", auth_context))
        candidates.append((server_key, variant, "public", None))
        for key in candidates:
            entry = self._entries.get(key)
            if entry is None:
                continue
            expiry, result = entry
            if self._clock() < expiry:
                return deepcopy(result)
            self._entries.pop(key, None)
        return None
