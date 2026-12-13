import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from skp_preflight import inspect_glb

ROOT = Path(__file__).resolve().parents[1]

class PreflightTest(unittest.TestCase):
    def invoke(self, *args):
        return subprocess.run([sys.executable, *map(str, args)],
                              cwd=ROOT, capture_output=True, text=True)

    def test_demo_cli_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "demo"
            r = self.invoke(ROOT / "demo.py", "--out", out)
            self.assertEqual(r.returncode, 0, r.stderr)
            result = json.loads((out / "demo-summary.json").read_text())
            for variant, gap in (("before", 152.4), ("after", 0)):
                entry = result[variant]
                self.assertEqual(entry["skp_parse"], "passed")
                self.assertEqual(entry["geometry_export"], "passed")
                self.assertTrue(entry["input_unchanged"])
                self.assertEqual(entry["design_gap_mm"], gap)
                self.assertGreater(inspect_glb(out / variant / "review.glb")["position_primitives"], 0)
                report = json.loads((out / variant / "check.json").read_text())
                self.assertEqual(report["checks"]["local_connections"], "not_checked")
            backup = (out / "before.skp").read_bytes()
            self.assertNotEqual(self.invoke(ROOT / "demo.py", "--out", out).returncode, 0)
            self.assertEqual((out / "before.skp").read_bytes(), backup)

    def test_bad_input_leaves_no_report(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            bad = p / "broken.skp"
            bad.write_bytes(b"invalid model")
            out = p / "out"
            r = self.invoke(ROOT / "skp_preflight.py", bad, "--out", out)
            self.assertNotEqual(r.returncode, 0)
            self.assertFalse(out.exists())
            self.assertEqual(bad.read_bytes(), b"invalid model")

if __name__ == "__main__":
    unittest.main()
