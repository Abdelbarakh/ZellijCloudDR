# Architecture and engineering decisions

## Browser

Local file input → bounded validation → bytes and SHA-256 → canonical snapshot manifest → explicit export. Snapshot import verifies the schema, each digest, duplicate names and manifest digest before accepting. A recovery drill verifies and reconstructs bytes in a separate workspace; failback returns to the intact source. No network calls, no credentials. Source contents and snapshots are not stored in localStorage. Only theme and language persist.

## CLI

SQLite online backup uses a read-only source and exclusive destination creation. Verify SHA-256, byte count and SQLite integrity_check before recovery. Restore copies to a new file and re-verifies. The synthetic drill creates its own directory, takes a snapshot, writes a post-snapshot transaction, restores a separate database and compares actual recovered rows. Measured restore time is local validation/copy/integrity-check duration; RPO is snapshot age at failure marker. No production service traffic or automatic deletion.

## PostgreSQL integration

CI creates a disposable PostgreSQL container and databases, runs pg_dump, backs up the dump to an encrypted local Restic repository, checks the repository and restores the dump before running pg_restore. The source retains three rows and restored database contains the two captured rows. Docker and Restic are CI dependencies; no hosting or live replication. Credentials are ephemeral fixtures. MinIO and Velero are not implemented.

## Architecture flow

```mermaid
flowchart LR
 A[Primary lab DB] --> B[pg_dump]
 B --> C[Restic encrypted repository]
 C --> D[Restic check and restore]
 D --> E[pg_restore secondary DB]
 E --> F[Compare source and recovered row counts]
```
