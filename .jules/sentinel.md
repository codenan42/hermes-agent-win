# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2026-06-11 - [Unified Path Access Control]
**Vulnerability:** Sensitive files (SSH keys, .env, etc.) were protected from being overwritten but remained fully readable via read_file, search, and even vision_analyze tools.
**Learning:** Security was focused only on "write" operations, creating a significant "read" gap. Any tool interacting with the filesystem must be audited for access control, not just those that modify it.
**Prevention:** Centralized security functions like is_path_denied() must be applied consistently across all I/O entry points (read, write, search, move, delete).
