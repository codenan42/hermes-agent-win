# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-06-06 - [Unified Path Access Control]
**Vulnerability:** Security checks were inconsistently applied across file-related tools, protecting writes to sensitive files but allowing them to be read, searched, or manipulated via vision and patch tools.
**Learning:** A "fail-closed" centralized access control function is more robust than tool-specific checks. Integrating it at the core `FileOperations` level ensures consistent enforcement across all higher-level tools (read, search, patch, vision).
**Prevention:** Always implement a single source of truth for path access policies and integrate it into all tools that interact with the filesystem, including those that use local files indirectly (like vision or patch tools).
