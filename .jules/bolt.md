# Bolt's Performance Journal

## 2025-05-14 - Optimize skill indexing performance
**Learning:** Pure-Python YAML parsing (`SafeLoader`) is a significant bottleneck when processing many small files (like `SKILL.md` frontmatter). In this codebase, skill indexing for 100 skills took ~180ms primarily due to redundant I/O (reading the same file twice for description and conditions) and slow YAML parsing.
**Action:** Consolidate multiple reads/parses of the same file into a single internal helper. Prefer `yaml.CSafeLoader` when available for a ~6x speedup in YAML parsing.
