import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),".."))
import earning
class T(unittest.TestCase):
 def test_raastay(self):
  self.assertEqual(len(earning.DATA["raastay"]),14)
  for p in earning.DATA["raastay"]:
   for k in ["eligibility","aaj_pehla_qadam","apply_kahan","fees_scam_check","earning_range","result_positive","result_negative_sudhaar","specialist","auditor","meta_auditor"]:
    self.assertTrue(p[k],(p["id"],k))
   self.assertIn("guarantee nahi",p["guarantee"])
 def test_gate(self):
  self.assertEqual(earning.gate(95),"FINAL"); self.assertTrue(earning.gate(94).startswith("REDO"))
  self.assertTrue(earning.gate(100,True).startswith("REDO"))
 def test_scam(self):
  self.assertTrue(earning.scam_check("apply fees bhejo guaranteed income")["scam_nishan"])
  self.assertFalse(earning.scam_check("interview kal 11 baje office mein")["scam_nishan"])
 def test_route(self):
  self.assertEqual(earning.route("quran teaching online")["id"],"quran-teaching")
  self.assertEqual(earning.route("furniture wooden legs")["id"],"furniture-b2b")
 def test_duplicate_note(self):
  self.assertEqual(earning.DATA["mojooda_kaam"]["jobs_apply_ho_chuki"],7)
  self.assertEqual(earning.DATA["mojooda_kaam"]["shortlist_manzoori_baqi"],6)
if __name__=="__main__": unittest.main()
