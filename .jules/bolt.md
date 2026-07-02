## 2025-02-14 - Optimized Skill Loading and YAML Parsing
**Learning:** Pure-Python YAML parsing in `tools/skills_tool.py` and redundant file I/O in `agent/prompt_builder.py` (reading `SKILL.md` twice for description and conditions) created significant latency during system prompt assembly. Using `CSafeLoader` and consolidating I/O into a single pass reduced latency by ~59%.
**Action:** Always prefer `CSafeLoader` for high-volume YAML parsing and consolidate file reads when extracting multiple pieces of metadata from the same source.
