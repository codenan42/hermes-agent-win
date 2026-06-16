# Bolt's Performance Journal

## 2024-05-22 - Initial Journal Entry
**Learning:** Initializing Bolt's journal to track performance optimizations and learnings in this codebase.
**Action:** Always document critical performance insights here.

## 2024-05-22 - Heavy Import Side Effects in `tools`
**Learning:** Importing any module from the `tools/` package (e.g., `from tools.skills_tool import ...`) triggers the `tools/__init__.py` which eagerly imports heavy dependencies like `firecrawl-py`, `fal-client`, and `Browserbase`, adding ~1.7s of latency.
**Action:** Use localized/lazy imports for modules within `tools/` when calling them from performance-sensitive paths like `agent/prompt_builder.py`.
