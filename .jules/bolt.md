## 2025-05-14 - Redundant I/O and Pure-Python YAML Parsing in Skill Indexing
**Learning:** Building the skills system prompt was reading and parsing each `SKILL.md` file twice (once for compatibility/description and once for conditional activation). Combined with pure-Python `yaml.SafeLoader`, this created a significant bottleneck (161ms for 91 skills) in the agent's core prompt assembly loop.
**Action:** Consolidate skill metadata loading into a single-pass `_load_skill_data` function and leverage `yaml.CSafeLoader` when available. This reduced system prompt assembly time by ~70% to ~48ms.

## 2025-05-14 - Frequent Regex Matching in Pricing Lookups
**Learning:** `get_pricing` in `agent/usage_pricing.py` was performing multiple string splits, lowercase conversions, and regex/prefix matching on every call. While individually fast (~2.9µs), these lookups are repeated hundreds of times during bulk operations like session insight generation.
**Action:** Apply `@lru_cache` to `get_pricing`. This yielded a ~20x speedup for pricing lookups, reducing latency to ~0.14µs for cached hits.
