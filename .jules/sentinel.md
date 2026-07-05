# Sentinel's Security Journal

## 2025-05-14 - [Enhanced Secret Redaction]
**Vulnerability:** Common sensitive data like Basic Auth headers, session cookies, and CSRF tokens were not being redacted from logs and tool outputs, potentially leading to credential leakage.
**Learning:** The redaction system relied on a specific list of prefixes and keys. As the application expands into more integrations (e.g., gateway messengers, web tools), the surface area for sensitive data leakage increases.
**Prevention:** Regularly audit the types of data flowing through tools and logs. Use broad patterns for standard authentication schemes (Basic, Bearer) and common sensitive identifiers (cookie, session, csrf) to ensure defense in depth.

## 2025-05-14 - [Unified Path Access Control]
**Vulnerability:** Restricting only write operations to sensitive files left them exposed to read and search tools, as well as indirect access via vision (OCR) and transcription tools, allowing potential credential exfiltration.
**Learning:** Security controls must be unified across all access vectors (read, write, delete, move, search) and all toolsets (vision, transcription) to prevent data exfiltration. Simply blocking 'write' is insufficient if the data can still be read.
**Prevention:** Implement a centralized `is_path_denied` check using `os.path.realpath` to resolve symlinks and ensure it is called by ALL tools that interact with the file system or process file paths, including multimodal tools.
