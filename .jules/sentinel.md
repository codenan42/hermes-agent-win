# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-15 - [Unified Path Access Control]
**Vulnerability:** Previous security checks only blocked **writing** to sensitive paths, leaving files like SSH keys, credentials, and system configs vulnerable to **read, search, and exfiltration** via file readers, search tools, vision analysis, and audio transcription.
**Learning:** Security must be applied consistently across all I/O boundaries. An agent doesn't need to "write" a secret to steal it; being able to "see" or "hear" its contents is enough for exploitation.
**Prevention:** Use a centralized  utility with normalization () and a fail-closed policy. Integrate this check into all tools that accept file paths as input.

## 2025-05-15 - [Unified Path Access Control]
**Vulnerability:** Previous security checks only blocked **writing** to sensitive paths, leaving files like SSH keys, credentials, and system configs vulnerable to **read, search, and exfiltration** via file readers, search tools, vision analysis, and audio transcription.
**Learning:** Security must be applied consistently across all I/O boundaries. An agent doesn't need to "write" a secret to steal it; being able to "see" or "hear" its contents is enough for exploitation.
**Prevention:** Use a centralized `is_path_denied` utility with normalization (`realpath`) and a fail-closed policy. Integrate this check into all tools that accept file paths as input.
