# Recovery runbook

## Browser file recovery

1. Import authorized files, or use explicit fictional sample.
2. Create and download a backup. Keep a separate durable copy.
3. Import the backup in a new session to verify its digest.
4. Select the verified recovery point and run recovery drill.
5. Download individual recovered files. No user file is overwritten automatically.
6. Review recovery-point age, measured restoration time and changed/missing files. Export report.
7. Fail back to original source in the browser. Closing the page clears session contents.

Auto backup runs only while the browser is open and source is active. Snapshot files are not encrypted; use protected storage.

## SQLite

```sh
python app/dr.py backup source.sqlite backup.sqlite
python app/dr.py verify backup.sqlite
python app/dr.py restore backup.sqlite recovered.sqlite
python app/dr.py drill new-isolated-folder
```

Do not overwrite a production database. Use a newly created destination; obtain operator approval and application consistency checks for actual production recovery. Manifest must remain next to backup file. Use external encryption and trusted immutable copies.

## PostgreSQL + Restic lab

On a disposable CI runner or isolated Docker host with Restic installed: run bash tests/postgres_restic.sh. The script starts a named disposable container and never attaches to an existing production DB. Do not execute on a host with a container named zellij-dr-ci. Verify the artifact and retain only synthetic test reports. This does not configure continuous replication or real failover.
