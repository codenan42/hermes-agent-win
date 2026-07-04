# Bolt's Performance Journal

## 2025-05-14 - Redundant I/O in Skill Indexing
**Learning:** The `build_skills_system_prompt` function was previously reading and parsing every `SKILL.md` file twice—once to check platform compatibility and extract descriptions, and again to extract conditional activation rules. This resulted in O(2N) file I/O and O(2N) YAML parsing operations, where N is the number of skills.
**Action:** Consolidate multiple metadata extraction passes into a single `_load_skill_data` function that performs one read and one parse per file, returning all required metadata at once.

## 2025-05-14 - YAML Parsing Bottlenecks
**Learning:** Pure-Python `yaml.SafeLoader` is significantly slower than the C-based `yaml.CSafeLoader`. Benchmarks showed that `CSafeLoader` can be ~7x faster (0.16s vs 1.14s for 1000 small frontmatter parses).
**Action:** Always prefer `yaml.CSafeLoader` with a safe fallback to `yaml.SafeLoader` for any performance-critical YAML parsing, such as during system prompt construction or large-scale metadata indexing.
