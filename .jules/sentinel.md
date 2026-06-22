# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-15 - [Unified Path Access Control]
**Vulnerability:** Sensitive paths (SSH keys, AWS credentials, config files) were only protected from write operations, allowing information disclosure via read, search, and vision analysis tools.
**Learning:** Security controls must be centralized and applied consistently across all data access vectors. A 'write-only' deny list is insufficient when the agent has powerful read and analysis capabilities.
**Prevention:** Use a unified `is_path_denied` function that is integrated into all tools capable of accessing the local filesystem. Always resolve paths (realpath) and expand home directories (expanduser) before checking against a deny list to prevent bypasses.
