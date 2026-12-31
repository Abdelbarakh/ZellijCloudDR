#!/usr/bin/env bash
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
# Entirely ephemeral CI-owned PostgreSQL container and databases.
docker run -d --rm --name zellij-dr-ci -e POSTGRES_PASSWORD=ci-only postgres:16-alpine >/dev/null
trap 'docker rm -f zellij-dr-ci >/dev/null 2>&1 || true; rm -rf "$tmp"' EXIT
for i in $(seq 1 60); do if docker exec zellij-dr-ci pg_isready -h 127.0.0.1 -U postgres >/dev/null 2>&1; then break; fi; sleep 1; done
docker exec zellij-dr-ci psql -v ON_ERROR_STOP=1 -U postgres -c 'CREATE DATABASE primary_lab'
docker exec zellij-dr-ci psql -v ON_ERROR_STOP=1 -U postgres -d primary_lab -c "CREATE TABLE inventory (id integer primary key, label text); INSERT INTO inventory VALUES (1,'synthetic-a'),(2,'synthetic-b');"
docker exec zellij-dr-ci pg_dump -U postgres -Fc primary_lab > "$tmp/primary.dump"
mkdir "$tmp/backup" "$tmp/recovered"
export RESTIC_REPOSITORY="$tmp/repository" RESTIC_PASSWORD=ephemeral-ci-only
cp "$tmp/primary.dump" "$tmp/backup/primary.dump"
restic init
restic backup "$tmp/backup"
restic check --read-data
restic restore latest --target "$tmp/recovered"
recovered="$tmp/recovered/$tmp/backup/primary.dump"
cmp "$tmp/primary.dump" "$recovered"
docker exec zellij-dr-ci psql -v ON_ERROR_STOP=1 -U postgres -d primary_lab -c "INSERT INTO inventory VALUES (3,'after-backup')"
docker exec zellij-dr-ci psql -v ON_ERROR_STOP=1 -U postgres -c 'CREATE DATABASE secondary_lab'
start=$(date +%s%N)
docker exec -i zellij-dr-ci pg_restore --exit-on-error -U postgres -d secondary_lab < "$recovered"
end=$(date +%s%N)
actual=$(docker exec zellij-dr-ci psql -At -U postgres -d secondary_lab -c 'select count(*) from inventory')
primary=$(docker exec zellij-dr-ci psql -At -U postgres -d primary_lab -c 'select count(*) from inventory')
test "$actual" = 2 && test "$primary" = 3
echo "PostgreSQL recovery verified: recovered=$actual source=$primary pg_restore_ms=$(( (end-start)/1000000 ))"
