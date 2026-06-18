## 2024-05-22 - Optimized Skill Prompt Generation

**Learning:** Pure-Python `yaml.SafeLoader` is a major bottleneck when iterating over many small files (like 91+ `SKILL.md` files). Redundant I/O and parsing of the same file within a loop significantly increases system prompt assembly latency.

**Action:** Prefer `yaml.CSafeLoader` when available and consolidate I/O so each file is read and parsed only once per assembly cycle.
