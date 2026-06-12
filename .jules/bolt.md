## 2026-05-21 - Consolidated Skill Parsing
**Learning:** `SKILL.md` files were being read and parsed twice during system prompt construction—once for compatibility/description and once for activation conditions. Halving I/O and using `CSafeLoader` yielded a ~54% speedup in system prompt assembly.
**Action:** Consolidate multiple reads/parses of the same file into a single internal representation, and use `CSafeLoader` for all bulk YAML parsing.
