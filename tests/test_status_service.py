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
                     "socs":{"Pylontech":88,"Daly":99.1}}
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
        self.data["socs"]["Daly"]=123
        self.assertIsNone(interpret(self.data,104,lambda pid:True)["/Daly/Soc"])

if __name__=="__main__":
    unittest.main()
