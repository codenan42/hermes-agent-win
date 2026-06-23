# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2024-05-15 - [Unified Path Access Control]
**Vulnerability:** The agent's security was "fail-open" for read/search operations on sensitive files (like `config.yaml`), while only blocking writes. Access to `config.yaml` is particularly critical as it contains `quick_commands` which can execute arbitrary shell code.
**Learning:** Security controls must be unified across all I/O operations (read, write, search, delete, move). Protecting only one side (writes) leaves a significant information disclosure gap that can be escalated (e.g., reading secrets to use in other commands).
**Prevention:** Implement a centralized `is_path_denied` check and mandate its use in every tool that accesses the filesystem (File Ops, Vision, Transcription, Patching). Always "fail-closed" on path resolution errors.
