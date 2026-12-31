# Security

Report vulnerabilities privately through repository security reporting; never attach private data to public issues.

- No credentials or real customer records in repository or Pages.
- Local browser session only; backup JSON is plaintext, not encrypted. SHA-256 detects corruption but cannot authenticate an attacker-controlled manifest.
- Strict file count, size, names, base64 and digest checks. No executable input.
- CLI uses read-only SQLite source and refuses existing destinations. No production delete or overwrite.
- PostgreSQL/Restic CI uses only disposable synthetic data and fixture passwords, not real secrets.
- Use encrypted off-site/immutable storage, real service-level checks and operational authorization for production recovery.
