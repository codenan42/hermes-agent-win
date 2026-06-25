# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-15 - [Unified Path Access Control]
**Vulnerability:** The path denial system only blocked write operations, allowing agents to read sensitive files like `~/.ssh/config` or `/etc/shadow`.
**Learning:** Security checks should be centralized and applied to all I/O operations (read, write, search, delete, move) rather than just modifications.
**Prevention:** Use a 'fail-closed' unified access control function and integrate it into all file-handling tool methods and parsers.

## 2025-05-15 - [Command Injection in Path Expansion]
**Vulnerability:** The `_expand_path` method passed raw path strings containing `~username` to the shell for expansion, allowing subshell execution via `~root/$(command)`.
**Learning:** Shell expansion of user-provided strings is extremely dangerous. Even with partial validation, metacharacters can bypass simple checks.
**Prevention:** Isolate the specific component needing expansion (the username) and expand it independently, then recombine with the remaining path treated as a literal.

## 2025-05-15 - [Partial Secret Leakage with Spaces]
**Vulnerability:** Environment variable redaction regex failed to capture full quoted values containing spaces, redacting only the first word and leaking the rest of the secret.
**Learning:** Regex for redacting sensitive assignments must account for various quoting styles and the full range of legal characters in those values, including spaces.
**Prevention:** Use explicit patterns for quoted vs unquoted values in redaction regexes and ensure capture groups include the entire sensitive content.
