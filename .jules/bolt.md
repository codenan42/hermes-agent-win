## 2026-05-22 - Skill Indexing Optimization
**Learning:** Batch parsing of 90+ YAML frontmatter blocks in `SKILL.md` files was a bottleneck for system prompt assembly. Consolidating I/O (reading each file only once) and switching to `yaml.CSafeLoader` yielded a ~7x speedup in YAML parsing.
**Action:** Always prefer `CSafeLoader` (with `SafeLoader` fallback) when parsing multiple small YAML files in a loop. Consolidate helper functions to reuse already-parsed data instead of re-reading from disk.
