## 2024-05-22 - YAML parsing bottleneck in skill indexing
**Learning:** Pure-Python `yaml.SafeLoader` is significantly slower (8x in this codebase) than `yaml.CSafeLoader` when parsing numerous small YAML frontmatter blocks, which happens every time the agent system prompt is built.
**Action:** Use `try...except ImportError` to preferentially import and use `CSafeLoader` for YAML parsing in modules that iterate over large numbers of files, such as `skills_tool.py`.
