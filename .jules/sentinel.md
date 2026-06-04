# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2024-05-15 - [Unified Path Access Control]
**Vulnerability:** Sensitive files like SSH keys and agent configuration could be read by the agent via tools like `read_file` or `vision_analyze`, as the previous protection only covered write operations.
**Learning:** Security controls should be unified across all access modes (read, write, delete, etc.) and applied to all tools that interact with the file system, not just the primary file operation tools.
**Prevention:** Use a centralized `is_path_denied` check that is enforced at the entry point of any tool that accepts file paths. Always resolve paths to absolute form before checking against a deny list to prevent bypasses.
