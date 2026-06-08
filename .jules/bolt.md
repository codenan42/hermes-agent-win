# Bolt's Journal

## 2026-05-20 - Skill Prompt Assembly I/O and Parsing
**Learning:** The `build_skills_system_prompt` function was redundantly reading each `SKILL.md` file from disk and parsing its YAML frontmatter twice. Additionally, the pure-Python `yaml.SafeLoader` is an order of magnitude slower than `yaml.CSafeLoader`.
**Action:** Consolidate I/O and parsing into a single pass per file, and prefer `CSafeLoader` where available. This yields a ~3x speedup on systems with many skills (e.g. 91 files).
