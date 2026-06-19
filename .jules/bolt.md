## 2024-05-15 - Redundant I/O and Pure-Python YAML Parsing in Skill Indexing
**Learning:** The skill indexing system was reading each `SKILL.md` file twice (once for compatibility/description and once for activation conditions) and using the default `yaml.SafeLoader`, which is significantly slower than the C-based `CSafeLoader`. In a repository with 90+ skills, this added measurable latency to every agent turn.
**Action:** Consolidate file I/O into a single pass and globally prioritize `yaml.CSafeLoader` for frontmatter parsing.
