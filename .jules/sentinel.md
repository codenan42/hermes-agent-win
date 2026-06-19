# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-15 - [Unified Path Access Control]
**Vulnerability:** Sensitive files like SSH keys and environment variables were protected against writes but remained readable and searchable, allowing for secret exfiltration. Additionally, critical configuration files like `config.yaml` were unprotected, risking arbitrary command execution.
**Learning:** Security controls must be applied holistically across all access types (Read/Write/Delete/Move) and integrated into all tools that process local paths (File tools, Vision, Transcription). Relying only on write-denial is insufficient for data protection.
**Prevention:** Use a centralized `is_path_denied` security utility that implements a "fail-closed" policy. Integrate this check into every tool before any disk I/O or path-based processing occurs.
