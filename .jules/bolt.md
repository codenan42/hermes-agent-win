# Bolt's Performance Journal ⚡

## 2026-05-22 - [Skill Indexing Optimization]
**Learning:** The system prompt assembly was reading and parsing every `SKILL.md` file twice—once for metadata and once for activation conditions. Additionally, the pure-Python `yaml.safe_load` is a major bottleneck when dealing with ~100 skill files.
**Action:** Consolidate I/O so each file is read/parsed once, and use `yaml.CSafeLoader` where available. This yields a ~4-5x speedup in indexing time.
