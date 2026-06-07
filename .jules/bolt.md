## 2026-05-20 - Consolidated Skill Parsing and Fast YAML
**Learning:** The prompt assembly phase was reading and parsing each SKILL.md file multiple times (once for index metadata and once for activation conditions). In a repository with 90+ skills, this I/O redundancy and the slow pure-Python YAML SafeLoader created a ~165ms bottleneck in every agent turn.
**Action:** Consolidate multiple file reads into a single `_load_skill_data` call and use `yaml.CSafeLoader` to reduce system prompt assembly latency by ~70% (from ~165ms to ~50ms).
