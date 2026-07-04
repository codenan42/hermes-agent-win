# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-14 - [Unified Path Access Control]
**Vulnerability:** Restricting only write operations leaves sensitive credentials (e.g., .env, SSH keys, shadow files) exposed to read and search tools; a unified access control system must explicitly block all access types to those paths to prevent data exfiltration.
**Learning:** Security boundaries must be consistent across all I/O operations. If a path is sensitive enough to block writes, it is almost certainly sensitive enough to block reads and searches as well.
**Prevention:** Centralize path security logic into a single `is_path_denied` function and integrate it into all tools that interact with the filesystem (read, write, search, patch, move, delete). Use robust path resolution (`realpath`) and handle directory prefixes carefully with trailing separators.
