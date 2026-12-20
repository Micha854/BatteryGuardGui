import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from status_service import interpret

class TestStatus(unittest.TestCase):
    def setUp(self):
        self.data = {"schema":1,"pid":123,"monotonic":100.0,"interval":5,
                     "version":"v0.30","status":"DEBUG: NORMAL",
                     "guard_active":False,"simulated":False,
                     "socs":{"a":88,"b":99.1},
                     "batteries":[{"id":"b"+"a"*24,"name":"Pylon","eligible":True,"enabled":True,"soc":88,"state":"available","legacy":"Pylontech"},
                                  {"id":"b"+"b"*24,"name":"DIY","eligible":True,"enabled":True,"soc":99.1,"state":"available","legacy":"Daly"}]}
    def test_normal(self):
        s=interpret(self.data,104,lambda pid:True)
        self.assertEqual(s["/Connected"],1)
        self.assertAlmostEqual(s["/SocDifference"],11.1)
        self.assertIn("Debug",s["/Status"])
    def test_dead_process(self):
        s=interpret(self.data,104,lambda pid:False)
        self.assertEqual(s["/Connected"],0)
        self.assertIsNone(s["/Pylontech/Soc"])
    def test_expired(self):
        s=interpret(self.data,130,lambda pid:True)
        self.assertEqual(s["/Connected"],0)
        self.assertIsNone(s["/GuardActive"])
    def test_active(self):
        self.data.update(guard_active=True,status="PROTECTION ACTIVE: recovery 15/60s")
        self.assertEqual(interpret(self.data,104,lambda pid:True)["/Status"],"Wiederfreigabe 15/60s")
    def test_error_not_shown_as_confirmed_protection(self):
        self.data.update(guard_active=True,status="ERROR: protection could not be confirmed")
        self.assertIn("Fehler",interpret(self.data,104,lambda pid:True)["/Status"])
    def test_invalid_soc(self):
        self.data["batteries"][1]["soc"]=123
        self.assertIsNone(interpret(self.data,104,lambda pid:True)["/Daly/Soc"])

    def test_dynamic_paths_and_third_disabled(self):
        self.data["batteries"].append({"id":"b"+"c"*24,"name":"Third","eligible":True,"enabled":False,"soc":5,"state":"available"})
        s=interpret(self.data,104,lambda pid:True)
        self.assertEqual(s["/BatteryCount"],3)
        self.assertEqual(s["/MonitoredCount"],2)
        self.assertAlmostEqual(s["/SocDifference"],11.1)
        self.assertEqual(s["/Batteries/b"+"c"*24+"/Soc"],5)
    def test_legacy_core_requires_update(self):
        self.data.pop("batteries")
        self.data["socs"]={"Pylontech":88,"Daly":99.1}
        s=interpret(self.data,104,lambda pid:True)
        self.assertEqual(s["/Status"],"Core-Update erforderlich")
        self.assertFalse(any(k.startswith("/Batteries/") for k in s))
    def test_manual_release_status(self):
        self.data.update(guard_active=True,manual_ready=True,previous_limit=-1,
                         manual_result="Bereit")
        s=interpret(self.data,104,lambda pid:True)
        self.assertEqual(s["/ManualReleaseReady"],1)
        self.assertEqual(s["/PreviousLimit"],-1)
        self.data.update(guard_active=False,status="MANUAL RELEASED")
        s=interpret(self.data,104,lambda pid:True)
        self.assertEqual(s["/Status"],"Manuell freigegeben")
        self.assertEqual(s["/ManualReleaseReady"],0)
        self.assertIsNone(s["/PreviousLimit"])
    def test_duplicate_rows_invalid(self):
        self.data["batteries"].append(dict(self.data["batteries"][0]))
        self.assertEqual(interpret(self.data,104,lambda pid:True)["/Connected"],0)

if __name__=="__main__":
    unittest.main()
