import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from status_service import vrm_values

class TestVrmStatus(unittest.TestCase):
    def test_stale_not_connected(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"vrm.json"
            path.write_text(json.dumps({"schema":1,"pid":123,"monotonic":100,
                           "registered":True,"state":1,"detail":"confirmed"}))
            self.assertEqual(vrm_values(path,104,lambda pid:True)["/Vrm/State"],1)
            self.assertIsNone(vrm_values(path,121,lambda pid:True)["/Vrm/State"])
            self.assertIsNone(vrm_values(path,104,lambda pid:False)["/Vrm/State"])
    def test_disabled(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"vrm.json"
            path.write_text(json.dumps({"schema":1,"pid":123,"monotonic":100,
                            "registered":False,"state":0,"detail":"disabled"}))
            x=vrm_values(path,104,lambda pid:True)
            self.assertIsNone(x["/Vrm/State"])
            self.assertEqual(x["/Vrm/Registered"],0)
if __name__=="__main__": unittest.main()
