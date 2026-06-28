# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-22 - [Unified Path Access Control]
**Vulnerability:** The AI agent could read sensitive system and credential files (e.g., ~/.ssh/id_rsa, ~/.hermes/config.yaml) or search within protected directories, even though a write-protection mechanism existed.
**Learning:** Security checks were localized and only applied to write operations. A unified, cross-cutting access control system is necessary to prevent data exfiltration and unauthorized discovery.
**Prevention:** Centralize path-based security checks and apply them to all file-system interaction points (read, write, search, move, delete). Ensure robust path resolution (os.path.realpath) and directory prefix matching to prevent bypasses.
