# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2026-05-22 - [Unified Path Access Control]
**Vulnerability:** Access control was only enforced for write operations, leaving sensitive files (SSH keys, config files) exposed to read, search, delete, and move operations via multiple tools (read_file, search_files, patch_parser, vision_analyze, transcribe_audio).
**Learning:** Security checks must be centralized and applied consistently across all tools that touch the filesystem. Ad-hoc per-tool checks are prone to omissions as the tool ecosystem grows.
**Prevention:** Implement a unified `is_path_denied` check in a core module (`tools/file_operations.py`) and mandate its use in all filesystem-interacting tools. Use robust path resolution (`realpath`, `expanduser`) and fail-closed logic.
