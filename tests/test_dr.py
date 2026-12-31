import sys
import tempfile
import unittest
from pathlib import Path
import sqlite3
from contextlib import closing
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"app"))
from dr import backup,verify,restore,drill,sha

class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        self.source=self.root/"source.sqlite"
        with closing(sqlite3.connect(self.source)) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("CREATE TABLE data (value TEXT)")
            conn.execute("INSERT INTO data VALUES ('real')");conn.commit()
        self.snapshot=self.root/"snap.sqlite"
    def tearDown(self):self.temp.cleanup()
    def test_roundtrip(self):
        meta=backup(self.source,self.snapshot);self.assertEqual(meta,verify(self.snapshot))
        dest=self.root/"recovered.sqlite";restore(self.snapshot,dest)
        self.assertEqual(sha(dest),sha(self.snapshot))
        with closing(sqlite3.connect(dest)) as c:self.assertEqual(c.execute("SELECT value FROM data").fetchall(),[("real",)])
    def test_no_overwrite(self):
        backup(self.source,self.snapshot)
        with self.assertRaises(FileExistsError):restore(self.snapshot,self.source)
        with self.assertRaises(FileExistsError):backup(self.source,self.snapshot)
    def test_corruption(self):
        backup(self.source,self.snapshot)
        with self.snapshot.open("ab") as f:f.write(b"corrupt")
        with self.assertRaises(ValueError):restore(self.snapshot,self.root/"dest")
        self.assertFalse((self.root/"dest").exists())
    def test_full_drill(self):
        r=drill(self.root/"isolated");self.assertEqual(r["recovered_rows"],2);self.assertEqual(r["missing_latest_rows"],1);self.assertGreaterEqual(r["rto_ms"],0)
    def test_existing_drill_dir(self):
        with self.assertRaises(FileExistsError):drill(self.root)
if __name__=="__main__":unittest.main()
