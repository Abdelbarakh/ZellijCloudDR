"""Non-destructive SQLite backup, verification and isolated recovery drill."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import time
from contextlib import closing

def sha(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""): digest.update(chunk)
    return digest.hexdigest()

def readonly(path):
    path=Path(path).resolve(strict=True)
    if not path.is_file(): raise ValueError("Source must be a regular file")
    return sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)

def integrity(path):
    with closing(readonly(path)) as conn:
        return conn.execute("PRAGMA integrity_check").fetchall()==[("ok",)]

def reserve(path):
    path=Path(path)
    fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    return path

def backup(source,destination):
    source=Path(source).resolve(strict=True)
    dest=Path(destination)
    meta=Path(str(dest)+".manifest.json")
    if meta.exists() or meta.is_symlink(): raise FileExistsError(meta)
    dest=reserve(dest)
    owned_meta=False
    try:
        # SQLite online backup handles committed data including WAL.
        with closing(readonly(source)) as src, closing(sqlite3.connect(dest)) as dst:
            src.backup(dst)
        if not integrity(dest): raise ValueError("SQLite integrity check failed")
        result={"schema":"zellij-sqlite/v1","created_ms":time.time_ns()//1_000_000,"bytes":dest.stat().st_size,"sha256":sha(dest)}
        reserve(meta);owned_meta=True
        meta.write_text(json.dumps(result,indent=2),encoding="utf-8")
        return result
    except Exception:
        dest.unlink(missing_ok=True)
        if owned_meta: meta.unlink(missing_ok=True)
        raise

def verify(snapshot):
    snap=Path(snapshot);meta=json.loads(Path(str(snap)+".manifest.json").read_text(encoding="utf-8"))
    if meta.get("schema")!="zellij-sqlite/v1" or type(meta.get("created_ms")) is not int or meta["created_ms"]<0 or meta["created_ms"]>time.time_ns()//1_000_000+60000: raise ValueError("Invalid manifest")
    if snap.stat().st_size!=meta.get("bytes") or sha(snap)!=meta.get("sha256") or not integrity(snap): raise ValueError("Snapshot verification failed")
    return meta

def restore(snapshot,destination):
    start=time.perf_counter_ns()
    meta=verify(snapshot)
    dest=reserve(destination)
    try:
        shutil.copyfile(snapshot,dest)
        if sha(dest)!=meta["sha256"] or not integrity(dest): raise ValueError("Restored database verification failed")
        return {"sha256":meta["sha256"],"restore_ms":(time.perf_counter_ns()-start)/1_000_000,"bytes":meta["bytes"]}
    except Exception:
        dest.unlink(missing_ok=True);raise

def drill(directory):
    root=Path(directory);root.mkdir(mode=0o700,parents=False,exist_ok=False)
    primary=root/"primary.sqlite";snapshot=root/"snapshot.sqlite";secondary=root/"secondary.sqlite"
    with closing(sqlite3.connect(primary)) as conn:
        conn.execute("CREATE TABLE inventory (id INTEGER PRIMARY KEY, label TEXT NOT NULL)")
        conn.executemany("INSERT INTO inventory VALUES (?,?)",[(1,"synthetic-a"),(2,"synthetic-b")]);conn.commit()
    manifest=backup(primary,snapshot)
    with closing(sqlite3.connect(primary)) as conn:
        conn.execute("INSERT INTO inventory VALUES (3,'after-backup')");conn.commit()
    failure=time.time_ns()//1_000_000
    result=restore(snapshot,secondary)
    with closing(readonly(secondary)) as conn: observed=conn.execute("SELECT id,label FROM inventory ORDER BY id").fetchall()
    with closing(readonly(primary)) as conn: current=conn.execute("SELECT id FROM inventory ORDER BY id").fetchall()
    if observed!=[(1,"synthetic-a"),(2,"synthetic-b")]: raise ValueError("Unexpected recovered rows")
    report={"scope":"isolated SQLite recovery drill; primary preserved","rto_ms":result["restore_ms"],"rpo_ms":max(0,failure-manifest["created_ms"]),"recovered_rows":len(observed),"missing_latest_rows":len(current)-len(observed),"sha256":result["sha256"],"integrity":"verified","backup_bytes":manifest["bytes"]}
    (root/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    return report

def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest="command",required=True)
    for cmd in ("backup","restore"):
        p=sub.add_parser(cmd);p.add_argument("source");p.add_argument("destination")
    p=sub.add_parser("verify");p.add_argument("snapshot")
    p=sub.add_parser("drill");p.add_argument("directory")
    a=parser.parse_args()
    try:
        if a.command=="backup": result=backup(a.source,a.destination)
        elif a.command=="verify": result=verify(a.snapshot)
        elif a.command=="restore": result=restore(a.source,a.destination)
        else: result=drill(a.directory)
        print(json.dumps(result,indent=2))
    except (OSError,ValueError,sqlite3.Error,TypeError) as e:
        parser.exit(1,f"Recovery operation rejected: {e}\n")
if __name__=="__main__": main()
