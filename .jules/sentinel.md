# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-15 - [Command Injection in Path Expansion]
**Vulnerability:** The `_expand_path` method was vulnerable to command injection because it passed a user-controlled path string directly into an `echo` command for shell expansion.
**Learning:** Even with username validation, passing a full path to the shell is dangerous if any part of it remains unescaped. An attacker could append shell commands like `$(whoami)` to a valid tilde-path.
**Prevention:** Only expand the specific, validated portion of the string that requires shell expansion (e.g., `~username`) and treat the remainder of the input as a literal string. Avoid executing shell commands on arbitrary user input whenever possible.

## 2025-05-15 - [Unified Path Access Control]
**Vulnerability:** Restricting only write operations left sensitive credentials (e.g., .env, SSH keys, shadow file) exposed to read and search tools, which could lead to data exfiltration.
**Learning:** Security must be applied consistently across all access vectors. A "write-only" block list is insufficient when an agent has tools to read and exfiltrate data.
**Prevention:** Implement a centralized `is_path_denied` function that is used by all file-related tools (read, write, search, patch). Use absolute path resolution (`realpath`) to prevent bypasses via symlinks or relative paths.
