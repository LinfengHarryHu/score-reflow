"""Behavior tests for cleanup: notation-like marks, unchanged input, and routing."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

import fitz
import numpy as np
from PIL import Image, ImageDraw

SCRIPT = Path(__file__).resolve().parents[1] / "skills/score-reflow/scripts/clean_scan.py"
spec = importlib.util.spec_from_file_location("clean_scan", SCRIPT)
cleanup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cleanup)


class ScanCleanupTests(unittest.TestCase):
    def fixture(self):
        # Uneven paper, five thin staves, detached dots, a slur, a faint pencil line.
        a = np.tile(np.linspace(210, 245, 480).astype(np.uint8), (240, 1))
        im = Image.fromarray(a)
        d = ImageDraw.Draw(im)
        for y in range(80, 121, 10):
            d.line((20, y, 460, y), fill=85, width=1)
        d.ellipse((190, 101, 200, 107), fill=50)
        d.line((200, 104, 200, 50), fill=70, width=1)
        d.point((210, 104), fill=90)
        d.point((225, 72), fill=150)
        d.arc((160, 25, 280, 90), 185, 345, fill=100, width=1)
        d.line((300, 155, 390, 165), fill=195, width=1)
        return im

    def test_detached_dots_stems_slur_and_staves_preserved(self):
        im = self.fixture(); a = np.asarray(im)
        out, mask, report = cleanup.clean_image(im)
        b = np.asarray(out)
        self.assertEqual(out.size, im.size)
        np.testing.assert_array_equal(a[a <= 180], b[a <= 180])
        np.testing.assert_array_equal(a <= 180, b <= 180)
        self.assertEqual(int(b[72, 225]), 150)
        self.assertEqual(int(b[104, 210]), 90)
        self.assertEqual(report["protected_pixels_changed"], 0)

    def test_uneven_paper_lift_and_faint_line_contrast(self):
        im = self.fixture(); a = np.asarray(im)
        b = np.asarray(cleanup.clean_image(im)[0])
        # Empty top strip should become brighter and less uneven.
        self.assertGreater(float(b[:20].mean()) - float(a[:20].mean()), 15)
        self.assertLess(float(b[:20].std()), float(a[:20].std()))
        # A gray stroke above the protection threshold must still be visible.
        self.assertGreater(int(b[145, 300]) - int(b[155, 300]), 20)

    def test_identity_and_parameters(self):
        im = self.fixture()
        np.testing.assert_array_equal(np.asarray(im), np.asarray(cleanup.clean_image(im, strength=0)[0]))
        for v in [-1, 1.1, float("nan")]:
            with self.assertRaises(ValueError): cleanup.clean_image(im, strength=v)
        for color in [0, 255]:
            original = Image.new("L", (25, 31), color)
            np.testing.assert_array_equal(np.asarray(original), np.asarray(cleanup.clean_image(original)[0]))

    def test_white_padding_is_not_mistaken_for_paper(self):
        a = np.full((128, 128), 255, np.uint8)
        a[:90] = 220
        a[25, 15:115] = 70
        valid = np.zeros_like(a, dtype=bool); valid[:90] = True
        b = np.asarray(cleanup.clean_image(Image.fromarray(a), valid=valid)[0])
        self.assertGreaterEqual(int(b[85, 64]), 250)
        np.testing.assert_array_equal(b[~valid], a[~valid])
        self.assertEqual(int(b[25, 64]), 70)

    def test_plan_outputs_rebuild_and_source_is_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            doc = fitz.open(); doc.new_page(); doc.save(root / "source.pdf"); doc.close()
            self.fixture().save(root / "crop.png")
            plan = {"version": 1, "source_pdf": "source.pdf", "expected_system_count": 1,
                    "systems": [{"id": 1, "kind": "image", "source_page": 1,
                                 "source_system": 1, "image_path": "crop.png", "staff_height_native": 40}]}
            (root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
            before = {p: cleanup.fingerprint(p) for p in root.iterdir()}
            report = cleanup.clean_plan(root / "plan.json", root / "out")
            self.assertTrue(report["inputs_unchanged"])
            self.assertEqual(before, {p: cleanup.fingerprint(p) for p in before})
            for filename in ["original-plan.json", "cleaned-plan.json"]:
                p = json.loads((root / "out" / filename).read_text(encoding="utf-8"))
                self.assertEqual(p["systems"][0]["id"], 1)
                self.assertTrue((root / "out" / p["source_pdf"]).is_file())
                self.assertTrue((root / "out" / p["systems"][0]["image_path"]).is_file())
            with self.assertRaises(ValueError): cleanup.clean_plan(root / "plan.json", root / "out")
            plan["systems"][0]["kind"] = "pdf"
            (root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
            with self.assertRaises(ValueError): cleanup.clean_plan(root / "plan.json", root / "rejected")
            self.assertFalse((root / "rejected").exists())


if __name__ == "__main__":
    unittest.main()
