## 2026-05-22 - Consolidate redundant config I/O
**Learning:** In the gateway messaging loop, configuration values are accessed across many disparate methods (model resolution, reasoning, display settings, etc.). Each of these was independently reading and parsing `config.yaml` using the pure-Python `SafeLoader`, leading to 10+ redundant I/O operations per message.
**Action:** Centralize config access via a cached helper that uses mtime-based invalidation and `CSafeLoader`. Ensure the cache key includes the file path to support unit tests that monkeypatch the home directory.
