# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2026-06-08 - [Unified Path Access Control]
**Vulnerability:** Access control for sensitive paths was fragmented and primarily focused on write operations. Some tools (like read_file, search, and vision_analyze) did not check for sensitive system or credential files, potentially allowing information leakage.
**Learning:** Security checks should be centralized and applied consistently across all tools that interact with the filesystem. Relying on per-tool implementations leads to gaps.
**Prevention:** Use the centralized `is_path_denied` function for all filesystem-related tools. Ensure that any new tool that takes a file path as input integrates this check before performing any I/O or existence checks.
