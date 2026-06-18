# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-06-18 - [Unified Path Access Control]
**Vulnerability:** Security checks only blocked *writes* to sensitive files (SSH keys, credentials), but allowed *reads*, *searches*, *deletions*, and *moves*. Additionally, specialized tools (vision, audio) lacked these checks.
**Learning:** Security policies should be centralized and unified across all access vectors. A 'deny-write' policy is insufficient if the agent can still read or delete sensitive data.
**Prevention:** Implement a central `is_path_denied` function and ensure it is called by *every* tool that accepts a local file path, regardless of the operation type.
