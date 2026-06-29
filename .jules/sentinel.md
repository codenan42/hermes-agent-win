# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-15 - [Unified Path Access Control]
**Vulnerability:** Sensitive files like SSH keys, AWS credentials, and agent configuration were protected against "write" operations, but remained vulnerable to "read", "search", "move", and "delete" operations via various tools.
**Learning:** Security must be applied across all I/O vectors. Protecting only one operation (like write) creates a false sense of security while leaving data exposed to exfiltration through other tools (vision, transcription, search).
**Prevention:** Use a unified access control function (`is_path_denied`) across ALL filesystem-touching tools. Implement a "fail-closed" pattern where any resolution error results in access denial.
