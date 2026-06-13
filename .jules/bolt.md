## 2026-05-21 - Optimized Skill Parsing in build_skills_system_prompt
**Learning:** `build_skills_system_prompt` was performing redundant I/O and YAML parsing by calling `_parse_skill_file` and `_read_skill_conditions` separately for each skill. Additionally, using the pure-Python `yaml.safe_load` was a major bottleneck for bulk parsing 90+ skills.
**Action:** Consolidate parsing into a single pass and use `yaml.CSafeLoader` when available. This reduced prompt assembly time from ~312ms to ~48ms (~85% reduction).
