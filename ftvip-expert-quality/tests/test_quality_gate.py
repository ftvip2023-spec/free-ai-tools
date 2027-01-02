import sys, pathlib, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from quality_gate import score, verdict, WEIGHTS

class TestGate(unittest.TestCase):
    def test_weights_100(self): self.assertEqual(sum(WEIGHTS.values()), 100)
    def test_perfect(self): self.assertEqual(score({k:100 for k in WEIGHTS}), 100.0)
    def test_zero(self): self.assertEqual(score({}), 0.0)
    def test_expert(self): self.assertEqual(verdict(96), "EXPERT FINAL")
    def test_pass(self): self.assertIn("FINAL", verdict(92))
    def test_redo(self): self.assertIn("REDO", verdict(80))
    def test_bad_range(self):
        with self.assertRaises(ValueError): score({"sach_source": 101})

if __name__ == "__main__": unittest.main()
