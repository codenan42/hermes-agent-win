# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-15 - [Unified Path Access Control]
**Vulnerability:** The application used a "write-only" deny list for sensitive files. While this prevented modification, it allowed tools like `read_file`, `vision_analyze`, and `transcribe_audio` to read sensitive data (SSH keys, credentials, etc.) via their local path handling.
**Learning:** Security controls must be centralized and comprehensive. Protecting only one type of operation (write) creates a false sense of security when the same paths are exposed to other operations (read, search).
**Prevention:** Implement a unified access control system that checks all file-related operations against a centralized deny list. Use path resolution (`realpath`) and a "fail-closed" policy to handle edge cases and path traversal attempts.
