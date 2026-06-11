# Bolt's Performance Journal

## 2025-05-15 - Redundant I/O and YAML parsing in skill indexing
**Learning:** The `build_skills_system_prompt` function was reading and parsing every `SKILL.md` file twice (once for compatibility/description and once for conditional rules). Additionally, using the pure-Python `yaml.safe_load` on many small files was a significant bottleneck.
**Action:** Consolidate file I/O by passing already-parsed frontmatter to downstream filter functions. Use `yaml.CSafeLoader` (falling back to `SafeLoader`) for a ~7x speedup in YAML parsing.
