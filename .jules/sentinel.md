# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2026-06-16 - [Unified Path Access Control]
**Vulnerability:** File-handling tools (read, search, move, delete) lacked consistent security checks, only implementing write-denial. This allowed potentially reading sensitive credentials or searching through system files.
**Learning:** Security must be centralized and applied consistently across all entry points that interact with the filesystem. Relying on per-tool logic leads to gaps.
**Prevention:** Use a centralized `is_path_denied` check that resolves paths (realpath + expanduser) and implements a fail-closed policy. Integrate this check into all file-related operations (read, write, search, patch, move, delete).
