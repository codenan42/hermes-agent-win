# Bolt's Performance Journal ⚡

## 2025-05-15 - Consolidate Skill I/O and use CSafeLoader
**Learning:** Reading and parsing the same `SKILL.md` files multiple times during system prompt assembly is a significant bottleneck when the number of skills grows (e.g., 90+ skills). `yaml.CSafeLoader` provides a massive speedup over the pure-Python `SafeLoader`.
**Action:** Consolidate skill metadata loading into a single-pass I/O operation and prefer `CSafeLoader`.
