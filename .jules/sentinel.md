# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-15 - [Command Injection via Shell Path Expansion]
**Vulnerability:** The `ShellFileOperations._expand_path` method was vulnerable to command injection by passing unsanitized user-provided paths directly to a shell command (`echo {path}`) for `~username` expansion.
**Learning:** Even when validating a portion of the input (e.g., the username), passing the entire string to a shell for expansion is dangerous if the remainder of the string contains shell metacharacters like `$(...)` or backticks.
**Prevention:** Isolate the specific component that requires shell expansion (e.g., just the `~username` prefix), expand it separately, and then recombine it with the remainder of the input treated as a literal string. Always avoid passing user-controlled strings directly into shell command templates.
