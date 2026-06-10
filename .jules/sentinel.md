# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2026-05-20 - [Unified Path Access Control]
**Vulnerability:** Sensitive system and credential files could be read via `read_file` or `search`, and deleted or moved via the `patch` tool's V4A parser, bypassing the initial write-only protection. Additionally, the vision tool could be used to inspect local file contents.
**Learning:** Security controls implemented in only one part of the system (e.g., write protection) can often be bypassed through other tools (read, search, move, delete, vision). A central security authority is needed for all file-based operations.
**Prevention:** Implement a unified path access control utility (`is_path_denied`) and integrate it into every tool that interacts with the filesystem. Use a 'fail-closed' policy for security checks.
