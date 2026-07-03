## 2025-05-14 - Optimized Skill Discovery I/O and Parsing
**Learning:** Redundant disk I/O and pure-Python YAML parsing are major bottlenecks in system prompt assembly. Reading `SKILL.md` files twice and using `yaml.SafeLoader` accounted for significant overhead.
**Action:** Consolidate file reads into single-pass helper functions and utilize `yaml.CSafeLoader` (via `getattr` for safety) to achieve order-of-magnitude speedups in metadata processing loops.
