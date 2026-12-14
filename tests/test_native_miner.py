import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"telemetry"))
from native_miner import normalize,collect
class Native(unittest.TestCase):
    def test_counts(self):
        d=normalize({"results":{"shares_good":8,"shares_total":10},"hashrate":{"total":[10,None,20]},"connection":{"algo":"rx/0"}})
        self.assertEqual(d["rejected"],2)
        self.assertEqual(d["hashrate_hs"],[10,None,20])
        self.assertIsNone(d["power_w"])
        self.assertFalse(d["activation_authorized"])
    def test_missing(self):
        self.assertIsNone(normalize({})["accepted"])
        self.assertIsNone(normalize({"results":{"shares_good":10,"shares_total":2}})["rejected"])
    def test_auth_required(self):
        with self.assertRaises(ValueError): collect(1234,"")
if __name__=="__main__": unittest.main()
