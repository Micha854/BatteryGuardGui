import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from log_views import event_rows,technical_rows

class TestLogs(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.p=Path(self.temp.name)/"log"

    def test_event_history(self):
        self.p.write_text(json.dumps({"schema":1,"events":[
            {"id":1,"time":"2026-12-19T10:00:00+00:00","level":"INFO","title":"started","message":"example"},
            {"id":2,"time":"2026-12-19T11:00:00+00:00","level":"INFO","title":"release","message":"done"}]}))
        rows=event_rows(self.p)
        keys=sorted(k for k in rows if k.endswith("/Title"))
        self.assertEqual(rows[keys[0]],"release")
        self.assertEqual(rows[keys[1]],"started")
    def test_tail_maximum_and_tai_time(self):
        self.p.write_text("\n".join(f"@{0x400000000000000a+1700000000+i:016x}00000000 INFO line {i}" for i in range(120))+"\n")
        rows=technical_rows(self.p)
        keys=sorted(k for k in rows if k.endswith("/Message"))
        self.assertEqual(len(keys),100)
        self.assertEqual(rows[keys[0]],"INFO line 119")
        self.assertEqual(rows[keys[-1]],"INFO line 20")
        self.assertNotIn("@",rows[keys[0].replace("/Message","/Time")])
    def test_missing_files(self):
        self.assertIn("nicht",technical_rows(self.p)["/TechnicalLogState"])
        self.assertIn("Noch kein",event_rows(self.p)["/EventLogState"])
if __name__=="__main__": unittest.main()
