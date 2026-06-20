# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-20 - [Unified Path Access Control]
**Vulnerability:** Access control was only enforced for write operations, allowing information leakage through read, search, vision analysis, and audio transcription tools.
**Learning:** Security controls must be centralized and applied consistently across all tools that interact with the filesystem. A "Unified Path Access Control" (UPAC) system is more robust than per-tool ad-hoc checks.
**Prevention:** Integrate the `is_path_denied` check into every tool that accepts a file path, ensuring both existence checks and actual operations happen after validation. Use 'fail-closed' logic for path resolution.
