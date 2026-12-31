# Case study — Disaster recovery engineering

## Problem
Organizations need verifiable backups and rehearsed recovery, not an untested backup status indicator.

## Solution
A local-first interactive workspace with SHA-256 verified file backups, recovery-point availability and explicit restore/failback drill. A Python CLI performs actual SQLite backups and restores; a CI integration tests PostgreSQL and Restic recovery against disposable data.

## Engineering decisions
Non-destructive restoration to a separate destination; explicit local imports and exports, no external writes. Integrity checks are distinct from cryptographic authenticity. Recovery time measures operations only; recovery-point age is not a guaranteed production RPO.

## Verification
Six JavaScript unit tests, five Python recovery tests and Chromium checks across four viewport/theme combinations and eleven navigation languages. Consult CI for actual PostgreSQL/Restic integration and build status.

## Limitations
No live AWS/GCP/Azure connection, MinIO, Velero, continuous replication, external failover or native packages. Browser snapshot content is unencrypted and ephemeral unless downloaded. Domain-specific UI terms remain English.
