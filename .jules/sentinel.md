# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-15 - [Unified Path Access Control]
**Vulnerability:** Sensitive system and credential files (e.g., /etc/shadow, ~/.ssh/id_rsa, ~/.hermes/config.yaml) were only protected from write operations, allowing the agent to read their contents or search through them.
**Learning:** Security controls must be holistic. Protecting a file from modification while leaving it readable allows for information disclosure, which can lead to privilege escalation or credential theft.
**Prevention:** Use a unified access control system that blocks all types of interactions (read, write, search, move, delete) for sensitive paths across all file-related tools.
