import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import fees
class T(unittest.TestCase):
    def test_kharcha_target(self):
        self.assertEqual(fees.base_kharcha(), 240000)
        self.assertEqual(fees.mahina_target(), 369231)
        self.assertGreater(fees.ghanta_rate(), 0)
    def test_tankhwah_registry(self):
        self.assertEqual(sum(r["registry_count"] for r in fees.DATA["tankhwah_registry"]), 5200)
        for r in fees.DATA["tankhwah_registry"]:
            self.assertGreater(r["mahina_pkr"], 0)
        self.assertIn("asal live mulazim nahi", fees.DATA["tankhwah_note"])
    def test_services(self):
        self.assertEqual(len(fees.DATA["services"]), 9)
        for s in fees.DATA["services"]:
            for k in ["fees_range", "muft_sample_limit", "advance_milestone", "refund"]:
                self.assertTrue(s[k], (s["id"], k))
    def test_formula_gate_scam(self):
        self.assertEqual(fees.fees_formula(10, 5000, 30), 37271)
        self.assertEqual(fees.gate(95), "FINAL")
        self.assertTrue(fees.gate(94).startswith("REDO"))
        self.assertTrue(fees.gate(100, True).startswith("REDO"))
        self.assertTrue(fees.scam_check("naukri fees bhejo")["scam_nishan"])
        self.assertFalse(fees.scam_check("service fees invoice ke saath")["scam_nishan"])
    def test_service_route(self):
        self.assertEqual(fees.service("quran teaching fees")["id"], "quran-teaching")
        self.assertEqual(fees.service("ugc video fees")["id"], "ugc")
if __name__ == "__main__":
    unittest.main()
