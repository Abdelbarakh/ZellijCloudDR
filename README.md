<p align="center"><img src="public/logo.svg" width="72" alt="ZellijCloudDR"></p>
<h1 align="center">ZellijCloudDR — Disaster Recovery & Business Continuity</h1>
<p align="center">Verifiable local backups, recovery point coverage, isolated restoration and recovery objectives.</p>

[![Engineering quality](https://github.com/Abdelbarakh/ZellijCloudDR/actions/workflows/ci.yml/badge.svg)](https://github.com/Abdelbarakh/ZellijCloudDR/actions/workflows/ci.yml) [![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE) [![React](https://img.shields.io/badge/React-Vite-149eca)](package.json)

[Open web workspace](https://abdelbarakh.github.io/ZellijCloudDR/) · [Zellij Studio](https://abdelbarakh.github.io/) · [Case study](docs/CASE_STUDY.md) · [Architecture](docs/ARCHITECTURE.md) · [Runbook](docs/RUNBOOK.md) · [Security](SECURITY.md)

## Quick start

| Web (desktop / mobile) | Local CLI (Windows / Linux / macOS) |
|---|---|
| Import files, create verified backup, download a snapshot, restore files | Python 3.12+; SQLite standard library, no cloud credentials |

```bash
npm ci
npm test
npm run build
npm run dev
python -m unittest discover -s tests -p "test_*.py" -v
python app/dr.py drill drill-output
```

The drill folder must not exist. Source databases are read-only during backup; restore requires a new file path. The default CLI is SQLite; the GitHub Actions integration runs a disposable PostgreSQL container with actual pg_dump, an encrypted Restic repository, Restic restore, and pg_restore to a separate database. See CI results for verification. The local browser never connects to these containers.

## Architecture

```mermaid
flowchart LR
  A[Local primary files] --> B[SHA-256 inventory]
  B --> C[Manifest + snapshot bytes]
  C --> D[Downloadable recovery point]
  D --> E[Verify and restore]
  E --> F[Separate secondary workspace]
  F --> G[Recovery report / byte download]
```

```mermaid
flowchart LR
  P[SQLite primary read-only] --> Q[SQLite online backup]
  Q --> H[Integrity and SHA-256]
  H --> S[New restored SQLite file]
  S --> R[Measured isolated drill report]
```

## CI/CD and quality

```mermaid
flowchart LR
  A[Commit] --> B[Node and Python tests]
  A --> C[Disposable PostgreSQL + Restic]
  B --> D[Vite build]
  D --> E[Chromium smoke]
  E --> F[Artifact]
  F --> G[Studio Pages deployment]
```

## Screenshots

![Recovery workspace](assets/dashboard-light.png)

[Dark](assets/dashboard-dark.png) · [Mobile](assets/dashboard-mobile.png). All captures use fictional input and actual browser-local backup/restore operations.

## Scope and limits

Browser backups contain original file bytes (base64, **not encrypted**) and SHA-256 metadata. Hashes detect corruption, not malicious tampering by someone able to rewrite hashes. Files stay in session memory; export backups to durable separate storage. Auto backup is session-only, not a background service, maximum twelve retained snapshots. Up to twelve source files, 2 MiB each. Browser failover means selecting recovered bytes in its separate secondary workspace; no real cloud routing or continuous replication. RTO measures validation and restoration time, RPO is recovery-point age at drill start, not inferred transactions lost. SQLite drill preserves the source and deliberately writes a synthetic row after backup. PostgreSQL/Restic integration is an isolated CI lab, not a deployed service. MinIO, Velero, live cloud failover, native packages and continuous database replication are not implemented. Navigation supports 11 locales / Arabic RTL; domain labels remain English.

Apache-2.0; see [third-party notices](THIRD_PARTY_NOTICES.md).
