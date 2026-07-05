## 2025-05-14 - Optimized Skill Loading and YAML Parsing
**Learning:** Pure-Python YAML parsing and redundant I/O during skill indexing are significant bottlenecks during system prompt assembly. `CSafeLoader` provides a ~11x speedup over `SafeLoader`.
**Action:** Use `yaml.CSafeLoader` for heavy YAML parsing tasks and consolidate I/O by reading and parsing files once when multiple pieces of metadata are needed.
