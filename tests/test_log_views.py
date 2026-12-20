import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from log_views import event_rows,technical_rows,resolve_zone,local_date,cached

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
    def test_venus_berlin_timezone_includes_dst(self):
        zone,label=resolve_zone("Europe/Berlin")
        self.assertEqual(label,"Europe/Berlin")
        self.assertEqual(local_date("2026-12-20T21:21:53+00:00",zone),"20.12.2026 22:21:53 CET")
        self.assertEqual(local_date("2026-07-20T21:21:53+00:00",zone),"20.07.2026 23:21:53 CEST")
        self.p.write_text("@400000006b2846fb2009f144 INFO example\n")
        rows=technical_rows(self.p,zone)
        stamp=next(v for k,v in rows.items() if k.endswith("/Time"))
        self.assertEqual(stamp,"20.12.2026 22:21:53 CET")

    def test_timezone_cache_invalidates_without_new_log_lines(self):
        berlin,_=resolve_zone("Europe/Berlin")
        utc,_=resolve_zone("UTC")
        self.p.write_text("@400000006b2846fb2009f144 INFO example\n")
        a=cached(technical_rows,self.p,utc)
        b=cached(technical_rows,self.p,berlin)
        key=next(k for k in a if k.endswith("/Time"))
        self.assertNotEqual(a[key],b[key])

    def test_unavailable_timezone_explicit_utc(self):
        zone,label=resolve_zone("not/a/timezone")
        self.assertIn("nicht verfügbar",label)
        self.assertEqual(local_date("2026-12-20T21:21:53+00:00",zone),"20.12.2026 21:21:53 UTC")

    def test_missing_files(self):
        self.assertIn("nicht",technical_rows(self.p)["/TechnicalLogState"])
        self.assertIn("Noch kein",event_rows(self.p)["/EventLogState"])
if __name__=="__main__": unittest.main()
