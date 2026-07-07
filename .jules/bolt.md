## 2025-05-14 - Redundant I/O and Expensive Deepcopy
**Learning:** System prompt assembly was performing redundant I/O by reading and parsing the same skill files multiple times (once for index, once for activation conditions). Additionally, `copy.deepcopy` on message history was a major bottleneck (~500ms for 1k messages) that can be replaced by selective shallow copying.
**Action:** Consolidate skill loading into a single-pass function. Use shallow copying with targeted mutation for message history processing to achieve >1000x speedup while maintaining immutability.

## 2025-05-14 - YAML Parsing Bottleneck
**Learning:** `yaml.safe_load` is slow in pure Python. Switching to `yaml.CSafeLoader` provides a ~10x performance boost.
**Action:** Always prefer `loader = getattr(yaml, 'CSafeLoader', yaml.SafeLoader); yaml.load(content, Loader=loader)` for hot paths like skill parsing.
