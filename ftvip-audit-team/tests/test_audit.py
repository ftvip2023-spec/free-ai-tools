import sys, pathlib, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from audit import WEIGHTS, score, verdict, scan_text, check_image, audit

FULL = {k: 100 for k in WEIGHTS}

class TestScoreGate(unittest.TestCase):
    def test_weights_100(self): self.assertEqual(sum(WEIGHTS.values()), 100)
    def test_perfect(self): self.assertEqual(score(FULL), 100.0)
    def test_zero(self): self.assertEqual(score({}), 0.0)
    def test_final_95(self): self.assertIn("FINAL", verdict(95))
    def test_90_94_redo_note(self):
        v = verdict(92); self.assertIn("REDO", v); self.assertIn("90-94", v)
    def test_below_90_redo(self): self.assertIn("REDO", verdict(89.9))
    def test_bad_range(self):
        with self.assertRaises(ValueError): score({"media_quality": 101})
    def test_critical_blocks_final(self):
        f = scan_text("munafa guarantee hai")
        self.assertIn("REDO", verdict(100, f))

class TestTextScan(unittest.TestCase):
    def test_munafa_guarantee(self):
        f = scan_text("100% munafa guarantee, jaldi join karo")
        self.assertTrue(any(x["severity"] == "critical" for x in f))
    def test_viral_guarantee(self):
        self.assertTrue(scan_text("ye video viral guarantee hoga"))
    def test_clean_text(self):
        self.assertEqual(scan_text("FTVIP furniture legs, rate WhatsApp par confirm hoga"), [])
    def test_cnic_masked(self):
        f = scan_text("CNIC 00000-0000000-0 likha hai")
        self.assertTrue(f); self.assertNotIn("1234567", str(f))
    def test_phone_masked(self):
        f = scan_text("call 0300-1234567 par")
        self.assertTrue(any(x["label"] == "phone number" for x in f))
        self.assertNotIn("1234567", str(f))
    def test_email_warning(self):
        f = scan_text("mail test@example.com par bhejo")
        self.assertTrue(any(x["label"] == "email address" for x in f))

class TestImage(unittest.TestCase):
    def _img(self, size, noisy):
        from PIL import Image
        import random
        im = Image.new("L", size, 128)
        if noisy:
            px = im.load(); random.seed(1)
            for y in range(size[1]):
                for x in range(size[0]):
                    px[x, y] = random.randint(0, 255)
        tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
        im.convert("RGB").save(tmp.name); tmp.close()
        return tmp.name
    def test_sharp_big_image(self):
        r = check_image(self._img((1080, 1080), True))
        self.assertEqual(r["short_side"], 1080)
        self.assertGreaterEqual(r["media_score_suggestion"], 85)
    def test_blur_small_image(self):
        r = check_image(self._img((320, 240), False))
        self.assertLess(r["media_score_suggestion"], 55)

class TestAuditCombined(unittest.TestCase):
    def test_final_eligible(self):
        r = audit(scores=FULL, text="saaf professional post, rate confirm hoga")
        self.assertTrue(r["final_eligible"])
    def test_92_not_final(self):
        r = audit(scores={k: 92 for k in WEIGHTS}, text="saaf post")
        self.assertFalse(r["final_eligible"]); self.assertIn("REDO", r["verdict"])

class TestLessonLoop(unittest.TestCase):
    def test_lesson_loop(self):
        import audit as audit_mod, tempfile, os, json
        e={"kis_ne":"Janu","kya_kiya":"video banayi","galti_kahan":"quality kam","wajah":"landscape crop","sudhaar":"vertical HQ","rokne_ka_rule":"source ratio pehle check"}
        with tempfile.TemporaryDirectory() as d:
            log=os.path.join(d,"lessons.jsonl")
            rec=audit_mod.lesson_record(e,log)
            self.assertTrue(rec["rokne_ka_rule"])
            self.assertEqual(json.loads(open(log).readline())["kis_ne"],"Janu")
        with self.assertRaises(ValueError):
            audit_mod.lesson_record({"kis_ne":"x"})

if __name__ == "__main__":
    unittest.main()
