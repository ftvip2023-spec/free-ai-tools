import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import company_audit as ca

class TestCompanyAudit(unittest.TestCase):
    def test_26_departments_5200(self):
        self.assertEqual(len(ca.DEPARTMENTS), 26)
        self.assertEqual(ca.PER_DEPARTMENT * 26, 5200)
        self.assertEqual(sum(ca.ALLOCATION.values()), 200)
    def test_hr_alag_meta_audit(self):
        self.assertIn("HR", ca.DEPARTMENTS)
        self.assertIn("Internal Audit & Meta-Audit", ca.DEPARTMENTS)
        for d in ["Operations","Sales","Marketing","Finance","Legal/Compliance",
                  "IT/AI","Customer Service","Quality Assurance","Procurement",
                  "Logistics","Production/Furniture","Content/Social",
                  "Jobs/Career","Quran Teaching","Property","Security",
                  "Research","Training","Admin"]:
            self.assertIn(d, ca.DEPARTMENTS)
    def test_hierarchy(self):
        self.assertEqual(ca.HIERARCHY[0], "Worker")
        self.assertIn("Owner", ca.HIERARCHY[-1])
        self.assertEqual(len(ca.AUDIT_CHAIN), 5)
    def test_gate(self):
        self.assertEqual(ca.gate(96), "FINAL")
        self.assertTrue(ca.gate(92).startswith("REDO"))
        self.assertEqual(ca.gate(80), "REDO")
        self.assertTrue(ca.gate(99, critical=True).startswith("REDO"))
    def test_auditor_action(self):
        self.assertIn("nigraani", ca.auditor_action(0))
        self.assertIn("position change", ca.auditor_action(2))
        self.assertIn("replace", ca.auditor_action(2, 1))
    def test_surplus(self):
        s = ca.surplus(100); self.assertEqual(s["pool_kul"], 500)
        self.assertEqual(ca.surplus(10)["pool_kul"], 50)
    def test_lesson(self):
        full = {f: "x" for f in ca.LESSON_FIELDS}
        self.assertTrue(ca.check_lesson(full)["theek"])
        self.assertFalse(ca.check_lesson({})["theek"])
    def test_limit_due(self):
        from datetime import datetime, timezone, timedelta
        now = datetime.now(timezone.utc)
        lims = [{"provider": "A", "reset_at": (now - timedelta(hours=1)).isoformat()},
                {"provider": "B", "reset_at": (now + timedelta(hours=1)).isoformat()}]
        out = ca.limit_due(lims, now)
        self.assertEqual(len(out["due_dobara_chalao"]), 1)
        self.assertEqual(len(out["intezaar_tab_tak_doosra"]), 1)
    def test_department_lookup(self):
        self.assertEqual(ca.department_of("HR")["division"], "People & Admin")
        with self.assertRaises(ValueError):
            ca.department_of("Nahi Hai")
    def test_summary_counts(self):
        s = ca.summary()
        self.assertEqual(s["kul_managers"], 260)
        self.assertEqual(s["kul_team_auditors"], 260)
        self.assertEqual(s["kul_department_auditors"], 26)

if __name__ == "__main__":
    unittest.main()
