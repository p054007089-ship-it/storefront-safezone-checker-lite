#!/usr/bin/env python3
"""Automated verification suite for Storefront Safe-Zone Checker Lite (MIT) - Python 3.9+ stdlib only."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import cover_verify as ver  # noqa: E402
import png_io  # noqa: E402

SAMPLE = ROOT / "samples" / "clean_tile_630x500.png"


class TestLite(unittest.TestCase):
    def test_shipped_sample_passes(self):
        res = ver.audit_cover_file(str(SAMPLE), 630, 500, 90, 48)
        self.assertTrue(res["ok"])
        self.assertEqual(res["badge_zone"]["status"], "PASS")

    def test_wcag_ratio(self):
        self.assertEqual(ver.contrast_ratio(ver.parse_hex_rgb("#fff"), ver.parse_hex_rgb("#000")), 21.0)
        self.assertEqual(ver.wcag_grade(4.5), "AA")
        self.assertEqual(ver.wcag_grade(2.9), "FAIL")

    def test_cli_check_and_contrast(self):
        r = subprocess.run([sys.executable, "-B", str(ROOT / "cover_lite.py"), "check-safezone", str(SAMPLE)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertTrue(json.loads(r.stdout)["ok"])
        with tempfile.TemporaryDirectory() as td:
            bad = Path(td) / "small.png"
            png_io.write_png(str(bad), 200, 100, [bytearray(800) for _ in range(100)])
            r = subprocess.run([sys.executable, "-B", str(ROOT / "cover_lite.py"), "check-safezone", str(bad)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 1)
        r = subprocess.run([sys.executable, "-B", str(ROOT / "cover_lite.py"), "contrast", "#F8FAFC", "#0B1220"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("AAA", r.stdout)

    def test_lite_stays_lite(self):
        txt = "".join(p.read_text(encoding="utf-8") for p in ROOT.glob("*.py"))
        for leak in ("export_batch_zip", "make_contact_sheet", "resize_bilinear", "PRESETS", "THEMES"):
            self.assertNotIn(leak, txt, leak)


if __name__ == "__main__":
    unittest.main(verbosity=2)
