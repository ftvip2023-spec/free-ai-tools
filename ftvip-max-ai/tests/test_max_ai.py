import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
import max_ai
class T(unittest.TestCase):
 def test_slots(self): self.assertEqual(max_ai.TOTAL_SLOTS,5000000)
 def test_slot_edges(self):
  self.assertEqual(max_ai.slot(0)["slot_id"],"FTVIP-MAX-0000000")
  self.assertEqual(max_ai.slot(4999999)["slot_id"],"FTVIP-MAX-4999999")
  with self.assertRaises(ValueError): max_ai.slot(5000000)
 def test_gate(self):
  self.assertEqual(max_ai.gate(95),"FINAL"); self.assertTrue(max_ai.gate(94).startswith("REDO"))
  self.assertTrue(max_ai.gate(100,True).startswith("REDO"))
 def test_registry(self):
  self.assertGreaterEqual(len(max_ai.CAP["categories"]),16)
  self.assertGreaterEqual(len(max_ai.CAP["providers"]),30)
  for p in max_ai.CAP["providers"]:
   self.assertTrue(p["paid"] and p["free"] and p["kamzori"] and p["muft_badal"])
 def test_route_video(self):
  r=max_ai.route("video banana hai awaaz ke saath")
  self.assertIn(r["category"],["video","voice"]); self.assertEqual(len(r["squad"]),7)
  self.assertTrue(r["providers_free_first"])
 def test_route_coding(self): self.assertEqual(max_ai.route("code app debug")["category"],"coding")
 def test_no_live_claim(self): self.assertIn("live",max_ai.slot(1)["sach"])
if __name__=="__main__": unittest.main()
