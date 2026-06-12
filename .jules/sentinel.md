# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2026-05-20 - [Unified Path Access Control]
**Vulnerability:** Security checks were inconsistently applied across different tools (read vs write) and did not account for path resolution techniques (symlinks, `../`), potentially allowing sensitive data exfiltration or unauthorized file deletion.
**Learning:** A "write-only" deny list is insufficient for an agent with broad tool access. Reading configuration files (like `config.yaml`) can be as dangerous as reading secrets if it enables secondary attacks like RCE.
**Prevention:** Implement a centralized, robust path validation function (`is_path_denied`) that uses `os.path.realpath` and a fail-closed policy. Apply this check consistently across all file-touching tools (read, search, patch, vision, transcription) before any existence checks.
